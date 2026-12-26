"""Model client: OpenAI-compatible endpoint with a deterministic mock fallback.

The mock exists so the pipeline and tests run with no keys. It is NOT a
substitute for real runs: the challenge requires real model calls with
real token usage landing in Sentry. Usage is read from the provider
response and written onto the manual gen_ai.chat span by the agent (see
tracing.py for why manual instrumentation, not the OpenAI integration);
the first real run must still verify the usage block is present.

Free no-card channels verified 2026-12-24 (see
evidence/real-model-channel-20261224.md): BRIEFSCOUT_PROVIDER picks a
preset -- groq (default), gemini, openrouter, kilo (keyless free tier,
verified 2026-12-25) -- and BRIEFSCOUT_BASE_URL / BRIEFSCOUT_MODEL
override it. The key comes from BRIEFSCOUT_API_KEY, falling back to
the legacy GROQ_API_KEY name; kilo sends no key.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass


TEMPERATURE = 0.2

# provider -> (base_url, default model, gen_ai.provider.name)
# Model ids are free-tier defaults at verification time; the free
# catalogs rotate, so confirm the id in the provider console before a
# real run and override with BRIEFSCOUT_MODEL if it moved.
PROVIDER_PRESETS = {
    "groq": ("https://api.groq.com/openai/v1",
             "openai/gpt-oss-20b", "groq"),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai",
               "gemini-3.8-flash", "google"),
    "openrouter": ("https://openrouter.ai/api/v1",
                   "openrouter/free", "openrouter"),
    # Kilo AI Gateway free models answer anonymously (no account, no
    # key; verified live 2026-12-25, usage returned, cost 0). The
    # gateway rejects free requests that carry any Authorization
    # header, so keyless presets must send none. Fixed model (not
    # kilo-auto/free) keeps v1/v2 runs comparable.
    "kilo": ("https://ai-gateway.kilo.ai/api/v1",
             "upstage/solar-mini-4-5-free", "kilo"),
}
KEYLESS_PROVIDERS = {"kilo"}
_HOST_PROVIDERS = {
    "api.groq.com": "groq",
    "generativelanguage.googleapis.com": "google",
    "openrouter.ai": "openrouter",
    "ai-gateway.kilo.ai": "kilo",
}
# Free tiers are rate-limited (Groq free: 10 RPM / 8K TPM at
# verification time). A 429 is pacing information, not a failure:
# wait out Retry-After (capped) and retry a bounded number of times
# instead of marking the source unread. The wait stays inside the
# gen_ai.chat span, so the trace shows the rate limit honestly.
MAX_429_RETRIES = 3
MAX_RETRY_WAIT_SECONDS = 120.0

class _StripAuthRedirect(urllib.request.HTTPRedirectHandler):
    """urllib copies headers across redirects; the API key must not
    follow a redirect to a different host."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None and urllib.parse.urlparse(newurl).hostname != \
                urllib.parse.urlparse(req.full_url).hostname:
            new.remove_header("Authorization")
        return new


_OPENER = urllib.request.build_opener(_StripAuthRedirect())


def _retry_after_seconds(exc: urllib.error.HTTPError) -> float | None:
    """Retry-After as seconds; None when absent/unparseable (a 429
    with no pacing hint is not retried blind). HTTP-date form is not
    emitted by the verified free providers, so it stays unhandled."""
    raw = exc.headers.get("Retry-After") if exc.headers else None
    try:
        wait = float(raw)
    except (TypeError, ValueError):
        return None
    return wait if wait >= 0 else None



@dataclass
class ModelReply:
    text: str
    model: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    finish_reason: str = ""
    response_id: str = ""


class GroqClient:
    """Minimal OpenAI-compatible chat client over stdlib HTTP.

    Deliberately not the `openai` package: Sentry's OpenAI integration
    would add its own gen_ai.chat span inside our manual one (double
    counting) and lose the plan/summarize/synthesize step identity.
    """

    def __init__(self) -> None:
        self.api_key = (os.environ.get("BRIEFSCOUT_API_KEY", "").strip()
                        or os.environ.get("GROQ_API_KEY", "").strip())
        self.preset_name = os.environ.get(
            "BRIEFSCOUT_PROVIDER", "").strip().lower()
        if self.preset_name not in PROVIDER_PRESETS:
            self.preset_name = "groq"
        preset = PROVIDER_PRESETS[self.preset_name]
        self.base_url = (os.environ.get("BRIEFSCOUT_BASE_URL", "").strip()
                         or preset[0]).rstrip("/")
        # Free-tier catalog changes over time; confirm in the console.
        self.model = (os.environ.get("BRIEFSCOUT_MODEL", "").strip()
                      or preset[1])

    @property
    def live(self) -> bool:
        # BRIEFSCOUT_OFFLINE=1 (--demo / dry-run) must be truly offline:
        # a keyless preset (kilo) or a leftover key in .env must not turn
        # the offline smoke test into real network model calls.
        if os.environ.get("BRIEFSCOUT_OFFLINE", "").strip() == "1":
            return False
        return bool(self.api_key) or self.preset_name in KEYLESS_PROVIDERS

    @property
    def effective_model(self) -> str:
        """Model that will actually answer; mock runs must not put the
        target model's name on spans/screenshots."""
        return self.model if self.live else "mock"

    @property
    def provider(self) -> str:
        if not self.live:
            return "mock"
        host = urllib.parse.urlparse(self.base_url).hostname or ""
        return _HOST_PROVIDERS.get(host, "openai-compatible")

    def chat(self, system: str, user: str) -> ModelReply:
        if not self.live:
            return self._mock(system, user)
        payload = json.dumps(
            {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                "temperature": TEMPERATURE,
            }
        ).encode()
        parts = urllib.parse.urlparse(self.base_url)
        if not parts.hostname or any(
                ch.isspace() or ord(ch) < 0x20 for ch in self.base_url):
            raise RuntimeError("refusing malformed base URL (no host)")
        # Exact-host check only: a substring test lets
        # http://localhost.evil.example/ (or any path containing
        # "localhost") receive the API key over plain HTTP.
        if parts.scheme != "https" and parts.hostname not in (
                "localhost", "127.0.0.1", "::1"):
            raise RuntimeError("refusing to send API key over non-HTTPS base URL")
        if parts.username or parts.password or parts.query or parts.fragment:
            raise RuntimeError(
                "refusing base URL with credentials/query/fragment")
        raw = b""
        for attempt in range(MAX_429_RETRIES + 1):
            headers = {"Content-Type": "application/json"}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            req = urllib.request.Request(
                f"{self.base_url}/chat/completions",
                data=payload,
                headers=headers,
            )
            try:
                with _OPENER.open(req, timeout=60) as resp:
                    raw = resp.read(2_000_000)
                break
            except urllib.error.HTTPError as exc:
                if exc.code == 429 and attempt < MAX_429_RETRIES:
                    wait = _retry_after_seconds(exc)
                    if wait is not None:
                        time.sleep(min(wait, MAX_RETRY_WAIT_SECONDS))
                        continue
                # Surface the status (429 vs 401 matters for pacing)
                # without echoing the response body, which may
                # reflect request data.
                raise RuntimeError(
                    f"model endpoint returned HTTP {exc.code}") from exc
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                # DNS/TLS/timeout/reset: one clear error type for
                # callers and spans; never echo the URL or key.
                raise RuntimeError(
                    f"model endpoint unreachable: {type(exc).__name__}"
                ) from exc
        try:
            data = json.loads(raw.decode())
        except (ValueError, UnicodeDecodeError) as exc:
            # Truncated (>2MB cap) or non-JSON body: name it, don't leak it.
            raise RuntimeError("model returned invalid JSON") from exc
        if not isinstance(data, dict):
            raise RuntimeError(f"model returned non-object JSON: {str(data)[:200]}")
        usage = data.get("usage") if isinstance(data.get("usage"), dict) else {}
        choices = data.get("choices") or []
        first = choices[0] if choices and isinstance(choices[0], dict) else {}
        message = first.get("message") if isinstance(first.get("message"), dict) else {}
        content = message.get("content")
        if isinstance(content, list):
            # Some OpenAI-compatible providers return content parts
            # instead of a plain string; keep the text parts only.
            content = "".join(
                part.get("text", "") for part in content
                if isinstance(part, dict)
                and isinstance(part.get("text"), str))
        if not isinstance(content, str) or not content.strip():
            raise RuntimeError(f"model returned no text content: {str(data)[:200]}")
        def _tok(v):
            return v if isinstance(v, int) and not isinstance(v, bool) and v >= 0 else None

        def _clean(v: str) -> str:
            # Lone surrogates in provider JSON crash UTF-8 printing
            # and span export downstream; replace at the boundary.
            return v.encode("utf-8", "replace").decode("utf-8")

        model = data.get("model")
        finish = first.get("finish_reason")
        resp_id = data.get("id")
        # Chat-completions naming first, Responses-style naming as
        # fallback; either way the numbers are the provider's own,
        # never estimated here.
        in_tok = _tok(usage.get("prompt_tokens"))
        if in_tok is None:
            in_tok = _tok(usage.get("input_tokens"))
        out_tok = _tok(usage.get("completion_tokens"))
        if out_tok is None:
            out_tok = _tok(usage.get("output_tokens"))
        return ModelReply(
            text=_clean(content),
            model=_clean(model) if isinstance(model, str) and model else self.model,
            input_tokens=in_tok,
            output_tokens=out_tok,
            finish_reason=_clean(finish) if isinstance(finish, str) else "",
            response_id=_clean(resp_id) if isinstance(resp_id, str) else "",
        )

    def _mock(self, system: str, user: str) -> ModelReply:
        # Deterministic, content-aware enough for pipeline smoke tests.
        if "search queries" in system:
            text = json.dumps([user.strip()[:80], user.strip()[:80] + " overview"])
        elif "Summarize" in system:
            text = "Mock summary of source text (%d chars)." % len(user)
        else:
            text = "Mock brief synthesized from %d chars of notes." % len(user)
        return ModelReply(text=text, model="mock", input_tokens=None,
                          output_tokens=None)
