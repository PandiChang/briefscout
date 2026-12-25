#!/usr/bin/env python3
"""Local span-shape capture for BriefScout (2026-12-24, batch 1054).

NOT a real Sentry trace and NOT proof of registration: sentry-sdk is not
installed on this machine and no .env exists. This script injects a fake
`sentry_sdk` module + a fake DSN, then drives the REAL code paths
(briefscout.agent.BriefScout._chat -> briefscout.tracing.Tracer.span)
with a stub model reply that carries token usage, and asserts the
attribute shape that would be handed to Sentry SDK 3.x:
gen_ai.chat op, briefscout.step, request/response model, finish reason,
gen_ai.usage.*_tokens, conversation id, and the privacy gate
(messages/system_instructions withheld unless RECORD_MESSAGES=1).

Run from repo root:  python3 evidence/local-trace-capture-20261224.py
Exit 0 = all assertions passed; exit 1 = at least one failed.
Nothing is sent anywhere; the fake SDK only records calls in memory.
"""

from __future__ import annotations

import json
import os
import sys
import types

# Fake DSN (not a real project; never leaves this process).
os.environ["SENTRY_DSN"] = "https://fakepublickey@o0.ingest.sentry.io/0"
os.environ.pop("BRIEFSCOUT_RECORD_MESSAGES", None)  # privacy gate OFF run
os.environ.pop("GROQ_API_KEY", None)

CAPTURED: dict = {"init_kwargs": None, "spans": [], "conversation_ids": [],
                  "flush_timeouts": []}


class FakeSpan:
    def __init__(self, name, attributes):
        self.name = name
        self.start_attributes = dict(attributes or {})
        self.final_attributes: dict = {}
        self.status = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        CAPTURED["spans"].append(self)
        return False

    def set_attribute(self, key, value):
        self.final_attributes[key] = value


def _fake_init(**kwargs):
    CAPTURED["init_kwargs"] = kwargs


def _fake_start_span(name=None, attributes=None, **_kw):
    return FakeSpan(name, attributes)


fake_sdk = types.ModuleType("sentry_sdk")
fake_sdk.init = _fake_init
fake_sdk.start_span = _fake_start_span
fake_sdk.flush = lambda timeout=None: CAPTURED["flush_timeouts"].append(timeout)
fake_sdk.ai = types.SimpleNamespace(
    set_conversation_id=lambda cid: CAPTURED["conversation_ids"].append(cid))
sys.modules["sentry_sdk"] = fake_sdk  # must precede briefscout imports

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from briefscout.agent import BriefScout          # noqa: E402
from briefscout.llm import ModelReply            # noqa: E402


class StubLLM:
    """Stands in for GroqClient; reply mimics a real usage-bearing reply."""
    provider = "groq"
    effective_model = "openai/gpt-oss-20b"

    def chat(self, system, user):
        return ModelReply(text='["q1"]', model="openai/gpt-oss-20b",
                          input_tokens=123, output_tokens=45,
                          finish_reason="stop", response_id="chatcmpl-fake1")


def main() -> int:
    agent = BriefScout(version="v2")
    agent.llm = StubLLM()
    assert agent.tracer.enabled, agent.tracer.disabled_reason
    agent.tracer.new_conversation()
    agent._chat("plan_queries", "sys-prompt-secret", "user question text")
    agent.tracer.flush()

    checks: list[tuple[str, bool]] = []

    def check(label, cond):
        checks.append((label, bool(cond)))

    init = CAPTURED["init_kwargs"] or {}
    check("sdk init called with traces_sample_rate=1.0",
          init.get("traces_sample_rate") == 1.0)
    check("sdk init data_collection gen_ai inputs/outputs False",
          init.get("data_collection") == {"gen_ai": {"inputs": False,
                                                     "outputs": False}})
    check("conversation id pushed via sentry_sdk.ai.set_conversation_id",
          len(CAPTURED["conversation_ids"]) == 1
          and CAPTURED["conversation_ids"][0] == agent.tracer.conversation_id)
    check("flush called", CAPTURED["flush_timeouts"] == [5.0])
    check("exactly one span captured", len(CAPTURED["spans"]) == 1)
    span = CAPTURED["spans"][0]
    a = span.final_attributes
    check("span name 'chat {model}'", span.name == "chat openai/gpt-oss-20b")
    check("sentry.op=gen_ai.chat", a.get("sentry.op") == "gen_ai.chat")
    check("gen_ai.operation.name=chat", a.get("gen_ai.operation.name") == "chat")
    check("briefscout.step=plan_queries", a.get("briefscout.step") == "plan_queries")
    check("briefscout.version=v2", a.get("briefscout.version") == "v2")
    check("gen_ai.agent.name", a.get("gen_ai.agent.name") == "briefscout-research")
    check("gen_ai.provider.name=groq", a.get("gen_ai.provider.name") == "groq")
    check("gen_ai.request.model", a.get("gen_ai.request.model") == "openai/gpt-oss-20b")
    check("gen_ai.response.model", a.get("gen_ai.response.model") == "openai/gpt-oss-20b")
    check("gen_ai.response.id", a.get("gen_ai.response.id") == "chatcmpl-fake1")
    check("gen_ai.response.finish_reasons=[stop] json",
          a.get("gen_ai.response.finish_reasons") == json.dumps(["stop"]))
    check("gen_ai.usage.input_tokens=123", a.get("gen_ai.usage.input_tokens") == 123)
    check("gen_ai.usage.output_tokens=45", a.get("gen_ai.usage.output_tokens") == 45)
    check("gen_ai.usage.total_tokens=168", a.get("gen_ai.usage.total_tokens") == 168)
    check("gen_ai.conversation.id matches tracer",
          a.get("gen_ai.conversation.id") == agent.tracer.conversation_id)
    check("privacy: input.messages withheld (RECORD_MESSAGES off)",
          "gen_ai.input.messages" not in a)
    check("privacy: output.messages withheld", "gen_ai.output.messages" not in a)
    check("privacy: system_instructions withheld",
          "gen_ai.system_instructions" not in a)
    check("start attributes carry step+request model (head sampling)",
          span.start_attributes.get("briefscout.step") == "plan_queries"
          and span.start_attributes.get("gen_ai.request.model")
          == "openai/gpt-oss-20b")
    check("local record kept with status ok",
          len(agent.tracer.records) == 1
          and agent.tracer.records[0].status == "ok")

    failed = [label for label, ok in checks if not ok]
    for label, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {label}")
    print(json.dumps({"span_name": span.name,
                      "final_attributes": a}, indent=2, sort_keys=True))
    print(f"RESULT: {len(checks) - len(failed)}/{len(checks)} passed; "
          f"failed={failed}")
    print("NOTE: fake SDK + fake DSN + stub reply; local shape proof only, "
          "NOT a real Sentry trace.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
