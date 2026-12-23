#!/usr/bin/env python3
"""Send ONE real Sentry trace for BriefScout (mock LLM call).

Purpose: prove the true-integration layer -- a real event lands in the
Sentry project `briefscout` and is visible under Explore -> Agents /
Traces as agent `briefscout-research` with a `gen_ai.chat` span.

Honesty labels: the model call is a local mock (no Groq key yet), so
token usage is a character-count estimate and every span carries
`briefscout.usage_source=mock-estimate` + `briefscout.mock_llm=true`.
This proves trace delivery/shape only; it is NOT real model usage and
must not be presented as such in the DEV post.

DSN handling: read from local `.env` beside this file (gitignored).
The DSN value is never printed, logged, or sent anywhere except to
Sentry itself by the SDK.

Usage:
  .venv/bin/python send_real_trace.py            # send (needs SENTRY_DSN)
  .venv/bin/python send_real_trace.py --dry-run  # local spans only, no send

Exit codes: 0 sent+flushed (server visibility still needs UI readback),
2 no SENTRY_DSN in .env, 3 tracer disabled (e.g. SDK missing).
"""

from __future__ import annotations

import argparse
import os
import sys

MOCK_MODEL = "mock-llm"
MOCK_PROMPT = "What is Sentry Agent Tracing? (mock connectivity probe)"
MOCK_REPLY = (
    "[mock reply] Sentry Agent Tracing records agent, model and tool "
    "spans with gen_ai.* attributes so a run can be replayed."
)


def load_dotenv_beside_script() -> None:
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8-sig") as fh:
        for line in fh:
            line = line.strip()
            if line.startswith("export "):
                line = line[len("export "):].lstrip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                value = value.strip()
                if len(value) >= 2 and value[0] == value[-1] \
                        and value[0] in "\"'":
                    value = value[1:-1]
                os.environ.setdefault(key.strip(), value)


def mock_usage(text: str) -> int:
    """Rough token estimate for the mock call; labelled mock everywhere."""
    return max(1, len(text) // 4)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true",
                        help="local span shape only; sends nothing")
    args = parser.parse_args()

    load_dotenv_beside_script()
    if args.dry_run:
        os.environ.pop("SENTRY_DSN", None)
    elif not os.environ.get("SENTRY_DSN", "").strip():
        print("[not sent] SENTRY_DSN missing: fill local .env first "
              "(Sentry project Settings -> Client Keys (DSN)); "
              "never paste the DSN into chat/board/memory.",
              file=sys.stderr)
        return 2

    from briefscout.tracing import Tracer

    tracer = Tracer()
    if not args.dry_run and not tracer.enabled:
        print(f"[not sent] tracer disabled: {tracer.disabled_reason}",
              file=sys.stderr)
        return 3

    conversation_id = tracer.new_conversation()
    in_tokens = mock_usage(MOCK_PROMPT)
    out_tokens = mock_usage(MOCK_REPLY)

    with tracer.span(
            "gen_ai.invoke_agent", "invoke_agent briefscout-research",
            **{"gen_ai.agent.name": "briefscout-research",
               "briefscout.mock_llm": True,
               "briefscout.usage_source": "mock-estimate",
               "briefscout.probe": "send_real_trace"}) as agent_record:
        with tracer.span(
                "gen_ai.chat", f"chat {MOCK_MODEL}",
                **{"gen_ai.agent.name": "briefscout-research",
                   "gen_ai.provider.name": "mock",
                   "gen_ai.request.model": MOCK_MODEL,
                   "briefscout.step": "connectivity_probe",
                   "briefscout.mock_llm": True,
                   "briefscout.usage_source": "mock-estimate"}) as record:
            # Local mock "model call": no network, no key, no cost.
            reply = MOCK_REPLY
            record.attributes["gen_ai.response.model"] = MOCK_MODEL
            record.attributes["gen_ai.response.finish_reasons"] = '["stop"]'
            record.attributes["gen_ai.usage.input_tokens"] = in_tokens
            record.attributes["gen_ai.usage.output_tokens"] = out_tokens
            record.attributes["gen_ai.usage.total_tokens"] = \
                in_tokens + out_tokens
        agent_record.attributes["gen_ai.usage.input_tokens"] = in_tokens
        agent_record.attributes["gen_ai.usage.output_tokens"] = out_tokens
        agent_record.attributes["gen_ai.usage.total_tokens"] = \
            in_tokens + out_tokens

    tracer.flush(timeout=10.0)
    for line in tracer.summary_lines():
        print(line)
    print(f"conversation_id={conversation_id}")
    if args.dry_run:
        print("[dry-run] local spans only, NOTHING sent to Sentry.")
    else:
        print("[sent+flushed] now read back in Sentry Explore -> "
              "Agents/Traces: agent briefscout-research, span "
              f"chat {MOCK_MODEL}, conversation_id above. "
              "Flush alone is not server confirmation.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
