"""Agent tools: web_search and fetch_page.

v1 vs v2 is the heart of the tracing story:
  - v1 fetch_page swallows every error and returns "" (silent failure),
    and strips tags with a naive regex (nav/footer noise stays in).
  - v2 fetch_page raises FetchError so the tool span shows the failure,
    retries once with backoff, and extracts main text only.
"""

from __future__ import annotations

import gzip
import io
import html as html_lib
import ipaddress
import os
import re
import time
import urllib.parse
import urllib.error
import urllib.request

USER_AGENT = "BriefScout/0.1 (research agent; contact via repo)"


class FetchError(RuntimeError):
    def __init__(self, url: str, reason: str) -> None:
        super().__init__(f"fetch failed for {url}: {reason}")
        self.url = url
        self.reason = reason


def web_search(query: str, max_results: int = 5) -> list[dict]:
    """DuckDuckGo search via ddgs (no key). Returns [{title, url, snippet}]."""
    query = (query or "").strip()
    if not query:
        raise ValueError("search query must be non-empty")
    max_results = max(1, min(int(max_results), 20))
    if os.environ.get("BRIEFSCOUT_OFFLINE") == "1":
        return _mock_search(query, max_results)
    try:
        from ddgs import DDGS
    except ImportError as exc:
        # Never silently fake search results in a real run: mock hits
        # would be summarized and cited as if they were real sources.
        raise RuntimeError(
            "ddgs is not installed; install requirements.txt or set "
            "BRIEFSCOUT_OFFLINE=1 for the offline demo"
        ) from exc
    results = []
    with DDGS() as ddgs:
        for hit in ddgs.text(query, max_results=max_results):
            if not isinstance(hit, dict):
                continue
            results.append(
                {
                    "title": hit.get("title", ""),
                    "url": hit.get("href", ""),
                    "snippet": hit.get("body", ""),
                }
            )
    return results


def _mock_search(query: str, max_results: int) -> list[dict]:
    return [
        {
            "title": f"Mock result {i + 1} for {query}",
            "url": f"https://example.org/mock/{i + 1}",
            "snippet": "Offline placeholder; install ddgs for real search.",
        }
        for i in range(min(3, max_results))
    ]


def _check_url(url: str) -> None:
    """Only public http(s): search results are untrusted input, and urllib
    happily reads file:///etc/... or hits localhost/metadata endpoints,
    whose contents would then be summarized into the brief (and sent to
    the model). Literal-IP/localhost check only; DNS rebinding is out of
    scope for this skeleton and noted in RECHECK."""
    parts = urllib.parse.urlparse(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError(f"refusing non-http(s) URL: {url!r}")
    if parts.username or parts.password:
        raise ValueError("refusing URL with embedded credentials")
    try:
        _ = parts.port  # raises on out-of-range / non-numeric port
    except ValueError as exc:
        raise ValueError(f"refusing URL with bad port: {url!r}") from exc
    host = parts.hostname.lower().rstrip(".")
    if host == "localhost" or host.endswith(".local") or host.endswith(".localhost"):
        raise ValueError(f"refusing local host: {host}")
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        # Reject numeric-looking hosts (0177.0.0.1, 2130706433): some
        # resolvers parse them as IPs even though ipaddress does not.
        if re.fullmatch(r"[0-9.]+", host) or re.fullmatch(
                r"0x[0-9a-f]+(\.[0-9a-fx]+)*", host):
            raise ValueError(f"refusing numeric host: {host}")
        return  # DNS name
    # is_global is the strict test: it also rejects CGNAT 100.64/10,
    # which is_private alone lets through.
    if not ip.is_global:
        raise ValueError(f"refusing non-public IP host: {host}")


class _CheckedRedirect(urllib.request.HTTPRedirectHandler):
    """Re-validate every redirect hop: a public URL must not bounce the
    fetcher into localhost / metadata endpoints (SSRF via 302)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        _check_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_OPENER = urllib.request.build_opener(_CheckedRedirect())


def _download(url: str, timeout: float = 15.0) -> str:
    _check_url(url)
    req = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT,
        # urllib does not decompress; ask for identity so a gzipped
        # body is never decoded as replacement-char garbage.
        "Accept-Encoding": "identity",
        "Accept": "text/html,application/xhtml+xml,text/plain;q=0.9,*/*;q=0.5",
    })
    with _OPENER.open(req, timeout=timeout) as resp:
        ctype = (resp.headers.get_content_type() or "").lower()
        if ctype and not (ctype.startswith("text/") or ctype in
                          ("application/xhtml+xml", "application/json")):
            raise ValueError(f"refusing non-text content-type: {ctype}")
        charset = resp.headers.get_content_charset() or "utf-8"
        raw = resp.read(2_000_000)  # cap: huge/binary must not blow tokens
        encoding = (resp.headers.get("Content-Encoding") or "").strip().lower()
        if encoding == "gzip":
            # Server gzipped despite identity request: decompress
            # (capped) instead of summarizing replacement-char garbage.
            raw = gzip.GzipFile(fileobj=io.BytesIO(raw)).read(2_000_000)
        elif encoding not in ("", "identity"):
            # br/deflate/... we cannot decode: refuse deterministically
            # (source marked unread) rather than cite garbled text.
            raise ValueError(f"refusing unsupported content-encoding: {encoding}")
        try:
            return raw.decode(charset, errors="replace")
        except LookupError:  # bogus charset label from the server
            return raw.decode("utf-8", errors="replace")


def naive_text(html: str) -> str:
    """v1 extraction: strip tags, keep everything else (noise included)."""
    text = re.sub(r"(?s)<!--.*?-->", " ", html)
    text = re.sub(r"(?is)<(script|style).*?>.*?</\1>", " ", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", html_lib.unescape(text)).strip()


def main_text(html: str) -> str:
    """v2 extraction: trafilatura if present, else drop chrome-ish blocks."""
    try:
        import trafilatura

        extracted = trafilatura.extract(html)
        if extracted and extracted.strip():
            return extracted.strip()
    except Exception:
        pass  # extractor failure must degrade to fallback, not kill fetch
    text = re.sub(r"(?s)<!--.*?-->", " ", html)
    text = re.sub(
        r"(?is)<(script|style|nav|header|footer|aside).*?>.*?</\1>", " ", text
    )
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", html_lib.unescape(text)).strip()


def fetch_page(url: str, version: str = "v2") -> str:
    if version not in ("v1", "v2"):
        raise ValueError("version must be v1 or v2")
    if os.environ.get("BRIEFSCOUT_OFFLINE") == "1":
        # --demo must be truly offline: no real search, no real fetch.
        # URL validation still applies: file:///mock/x is not a demo page.
        try:
            _check_url(url)
        except ValueError as exc:
            if version == "v1":
                return ""  # v1 swallows every failure, offline too
            raise FetchError(url, str(exc)) from exc
        if "/mock/" in url:
            return f"Offline mock page text for {url}. " * 8
        if version == "v1":
            return ""
        raise FetchError(url, "offline demo mode")
    if version == "v1":
        # Deliberately naive baseline: any failure looks like an empty page.
        try:
            return naive_text(_download(url))
        except Exception:
            return ""
    try:
        _check_url(url)  # invalid/local URL: fail fast, retrying cannot help
    except ValueError as exc:
        raise FetchError(url, str(exc)) from exc
    last_reason = "unknown"
    delay = 1.0
    for attempt in range(2):
        try:
            return main_text(_download(url))
        except urllib.error.HTTPError as exc:
            last_reason = f"HTTP {exc.code}"
            if exc.code in (400, 401, 403, 404, 410):
                break  # retrying will not help
            retry_after = exc.headers.get("Retry-After") if exc.headers else None
            if retry_after and retry_after.isdigit():
                delay = min(float(retry_after), 5.0)
        except ValueError as exc:
            # SSRF redirect hop / non-text content-type: deterministic,
            # a retry would only repeat the refusal (and the sleep).
            last_reason = str(exc)
            break
        except Exception as exc:  # timeout, DNS, TLS, ...
            last_reason = f"{type(exc).__name__}: {exc}"
        if attempt == 0:
            time.sleep(delay)
    raise FetchError(url, last_reason)
