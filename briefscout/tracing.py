"""Sentry Agent Tracing wiring (manual instrumentation, SDK 3.x).

Why manual spans instead of Sentry's OpenAI auto-integration: the model
client is plain stdlib HTTP against an OpenAI-compatible endpoint, and the
submission story needs step identity (plan / summarize / synthesize) on
every model span. Manual `gen_ai.*` spans follow Sentry's documented
attribute conventions (docs.sentry.io/platforms/python/agent-tracing/
manual-instrumentation, SDK 3.x):

  - span name "invoke_agent {agent}" / "chat {model}" /
    "execute_tool {tool}", with `sentry.op` = gen_ai.invoke_agent /
    gen_ai.chat / gen_ai.execute_tool
  - `gen_ai.operation.name` on every span (required; classifies the span)
  - token usage as gen_ai.usage.input_tokens / output_tokens
  - one `gen_ai.conversation.id` per research run, set via
    sentry_sdk.ai.set_conversation_id so Conversations groups the run

Privacy: search queries and full source URLs stay in the local span log
only. Sentry gets the source host and query length instead. Message
content (gen_ai.input/output.messages) is recorded only when
BRIEFSCOUT_RECORD_MESSAGES=1 -- enable it for submission runs with your
own test questions so the Conversations view replays the run; leave it
off for anything private. Note data_collection does not filter manually
set attributes, so this gate is ours to enforce.

Fallback mode (no DSN or no SDK): spans become local timing records so
the pipeline can be smoke-tested offline. Nothing is sent anywhere, and
`disabled_reason` says which of the two it was -- a DSN that silently
produces no traces because the SDK is missing must never look like a
successful traced run.
"""

from __future__ import annotations

import os
import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass, field

try:  # optional dependency
    import sentry_sdk
except ImportError:  # pragma: no cover
    sentry_sdk = None

# Attributes kept local unless message recording is explicitly enabled.
_PRIVATE_KEYS = ("query", "source.url")


@dataclass
class SpanRecord:
    name: str
    op: str
    seconds: float = 0.0
    status: str = "ok"
    attributes: dict = field(default_factory=dict)


class Tracer:
    _initialized_dsn: str | None = None  # SDK init is process-global

    def __init__(self) -> None:
        self.dsn = os.environ.get("SENTRY_DSN", "").strip()
        self.record_messages = (
            os.environ.get("BRIEFSCOUT_RECORD_MESSAGES", "").strip() == "1"
        )
        self.records: list[SpanRecord] = []
        self.conversation_id = uuid.uuid4().hex
        if not self.dsn:
            self.enabled, self.disabled_reason = False, "no SENTRY_DSN set"
        elif sentry_sdk is None:
            self.enabled = False
            self.disabled_reason = (
                "SENTRY_DSN is set but sentry-sdk is not installed "
                "(pip install -r requirements.txt); NO traces will be sent"
            )
        else:
            self.enabled, self.disabled_reason = True, ""
            if Tracer._initialized_dsn != self.dsn:
                sentry_sdk.init(
                    dsn=self.dsn,
                    traces_sample_rate=1.0,  # testing runs only; free-plan quota
                    environment=os.environ.get(
                        "BRIEFSCOUT_ENV", "briefscout-dev"),
                    # Auto-integrations must not record prompts/outputs;
                    # manual attributes are gated by record_messages above.
                    data_collection={
                        "gen_ai": {"inputs": False, "outputs": False}},
                )
                Tracer._initialized_dsn = self.dsn

    def new_conversation(self) -> str:
        """One research task = one conversation id (Conversations view).
        Reusing an agent for a second run must not merge both tasks."""
        self.conversation_id = uuid.uuid4().hex
        self.records = []  # summary must not mix previous runs
        if self.enabled:
            ai = getattr(sentry_sdk, "ai", None)
            setter = getattr(ai, "set_conversation_id", None)
            if setter is not None:
                setter(self.conversation_id)
        return self.conversation_id

    def _sentry_attributes(self, op: str, attributes: dict) -> dict:
        """Attributes safe to send: primitives only, private keys withheld
        unless message recording is on."""
        out = {
            "sentry.op": op,
            "gen_ai.operation.name": op.removeprefix("gen_ai."),
            "gen_ai.conversation.id": self.conversation_id,
        }
        for key, value in attributes.items():
            if value is None:
                continue
            if key in _PRIVATE_KEYS and not self.record_messages:
                continue
            if key.startswith("gen_ai.") and (
                    key.endswith(".messages")
                    or key in ("gen_ai.system_instructions",
                               "gen_ai.tool.call.arguments")) \
                    and not self.record_messages:
                continue
            if isinstance(value, (str, int, float, bool)):
                out[key] = value
        return out

    @contextmanager
    def span(self, op: str, name: str, **attributes):
        """One agent/tool/model span, in Sentry when enabled, timed locally
        always. Initial attributes are set at span start (head-based
        sampling can use them); attributes added to the record during the
        span (e.g. token usage) are synced before it closes."""
        record = SpanRecord(name=name, op=op, attributes=dict(attributes))
        record.attributes["gen_ai.conversation.id"] = self.conversation_id
        start = time.perf_counter()
        sentry_span = None
        exc_info = (None, None, None)
        try:
            if self.enabled:
                sentry_span = sentry_sdk.start_span(
                    name=name,
                    attributes=self._sentry_attributes(op, attributes),
                )
                sentry_span.__enter__()
            yield record
        except Exception as exc:
            record.status = "error"
            record.attributes["error.type"] = type(exc).__name__
            exc_info = (type(exc), exc, exc.__traceback__)
            raise
        finally:
            record.seconds = time.perf_counter() - start
            self.records.append(record)
            if sentry_span is not None:
                for key, value in self._sentry_attributes(
                        op, record.attributes).items():
                    sentry_span.set_attribute(key, value)
                if record.status == "error":
                    sentry_span.status = "error"
                sentry_span.__exit__(*exc_info)

    def flush(self, timeout: float = 5.0) -> None:
        """CLI processes exit fast; without a flush the last spans of a
        run can be dropped before they reach Sentry."""
        if self.enabled:
            sentry_sdk.flush(timeout=timeout)

    def summary_lines(self) -> list[str]:
        lines = []
        for r in self.records:
            attrs = {
                k: (v[:120] + "…" if isinstance(v, str) and len(v) > 120
                    else v)
                for k, v in r.attributes.items()
            }
            lines.append(
                f"[{r.op}] {r.name} {r.seconds:.2f}s status={r.status} "
                f"{attrs}"
            )
        return lines
