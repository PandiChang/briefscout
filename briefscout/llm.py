"""Model client: Groq (OpenAI-compatible) with a deterministic mock fallback.

The mock exists so the pipeline and tests run with no keys. It is NOT a
substitute for real runs: the challenge requires real model calls with
real token usage landing in Sentry. Usage is read from the provider
response and written onto the manual gen_ai.chat span by the agent (see
tracing.py for why manual instrumentation, not the OpenAI integration);
the first real run must still verify the usage block is present.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass


TEMPERATURE = 0.2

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
        self.api_key = os.environ.get("GROQ_API_KEY", "").strip()
        self.base_url = (os.environ.get("BRIEFSCOUT_BASE_URL", "").strip()
                         or "https://api.groq.com/openai/v1").rstrip("/")
        # Free-tier catalog changes over time; confirm in the Groq console.
        self.model = (os.environ.get("BRIEFSCOUT_MODEL", "").strip()
                      or "openai/gpt-oss-20b")

    @property
    def live(self) -> bool:
        return bool(self.api_key)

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
        return "groq" if host == "api.groq.com" else "openai-compatible"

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
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=payload,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )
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
        try:
            with _OPENER.open(req, timeout=60) as resp:
                raw = resp.read(2_000_000)
            data = json.loads(raw.decode())
        except urllib.error.HTTPError as exc:
            # Surface the status (429 vs 401 matters for pacing) without
            # echoing the response body, which may reflect request data.
            raise RuntimeError(f"model endpoint returned HTTP {exc.code}") from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            # DNS/TLS/timeout/reset: one clear error type for callers
            # and spans; never echo the URL or key.
            raise RuntimeError(
                f"model endpoint unreachable: {type(exc).__name__}") from exc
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
        return ModelReply(
            text=_clean(content),
            model=_clean(model) if isinstance(model, str) and model else self.model,
            input_tokens=_tok(usage.get("prompt_tokens")),
            output_tokens=_tok(usage.get("completion_tokens")),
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
