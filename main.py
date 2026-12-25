#!/usr/bin/env python3
"""BriefScout CLI.

  python3 main.py --demo                 offline smoke test (mock model)
  python3 main.py "your question"        real run (API key or keyless kilo preset)
  python3 main.py --version v1 "..."     naive baseline for trace comparison
"""

from __future__ import annotations

import argparse
import os
import sys


def load_dotenv(path: str | None = None) -> None:
    if path is None:
        # cwd first, then beside main.py: running from another
        # directory must not silently lose SENTRY_DSN/GROQ_API_KEY.
        beside = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
        path = ".env" if os.path.exists(".env") else beside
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
                if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                    value = value[1:-1]
                os.environ.setdefault(key.strip(), value)


def main() -> int:
    parser = argparse.ArgumentParser(description="BriefScout research agent")
    parser.add_argument("question", nargs="?", help="research question")
    parser.add_argument("--version", choices=["v1", "v2"], default="v2")
    parser.add_argument("--demo", action="store_true",
                        help="offline smoke test with the mock model")
    parser.add_argument("--show-spans", action="store_true",
                        help="print local span log after the brief")
    args = parser.parse_args()

    load_dotenv()
    if args.demo:
        os.environ.pop("BRIEFSCOUT_API_KEY", None)
        os.environ.pop("GROQ_API_KEY", None)
        os.environ.pop("SENTRY_DSN", None)
        os.environ.pop("BRIEFSCOUT_RECORD_MESSAGES", None)
        os.environ["BRIEFSCOUT_OFFLINE"] = "1"
        question = args.question or "What is Sentry Agent Tracing?"
    elif args.question:
        question = args.question
    else:
        parser.error("give a question or use --demo")

    from briefscout.agent import BriefScout

    agent = BriefScout(version=args.version)
    if not agent.llm.live:
        print("[mock mode: offline or no live model configured, replies are placeholders]",
              file=sys.stderr)
    if not agent.tracer.enabled:
        print(f"[tracing local only: {agent.tracer.disabled_reason}]",
              file=sys.stderr)

    try:
        brief = agent.run(question)
    except Exception as exc:
        print(f"[run failed: {type(exc).__name__}: {exc}]", file=sys.stderr)
        return 1
    finally:
        agent.tracer.flush()
    print(brief.render_markdown())
    if args.show_spans or args.demo:
        print("## Span log (local mirror of Sentry spans)")
        for line in agent.tracer.summary_lines():
            print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
