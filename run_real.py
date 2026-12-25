#!/usr/bin/env python3
"""BriefScout real-run one-command driver (DEV Sentry challenge).

One command once SENTRY_DSN is in .env and either a free provider key
is set or BRIEFSCOUT_PROVIDER=kilo (keyless free tier):

    .venv/bin/python run_real.py            # accept(1) + v1 x8 + v2 x8, resumable
    .venv/bin/python run_real.py --dry-run  # offline mock proof, no key, no network
    .venv/bin/python run_real.py --summarize-only

Design rules (honesty gates, do not relax):
- Real mode REFUSES to start without SENTRY_DSN and either
  BRIEFSCOUT_API_KEY/GROQ_API_KEY or BRIEFSCOUT_PROVIDER=kilo (keyless
  free tier, no API key) in .env (or environment). It never falls back
  to mock and never prints key/DSN values (presence booleans only).
- Acceptance run first (v2, question 2, not counted in the 16): every
  successful gen_ai.chat span must carry provider-returned usage, the
  provider/model must not be "mock", and Sentry tracing must be enabled.
  If acceptance fails, the batch does not start (no quota burned).
- Each run is a fresh subprocess (clears the v2 URL cache, so v1/v2 stay
  comparable) and writes evidence/real-runs/<id>.json with span-level
  records. Completed real runs are skipped on re-invocation, so the same
  one command resumes next day when the Groq free tier (100 RPD at
  verification time) cuts the batch short. --max-runs caps a day's runs.
- Numbers in SUMMARY.md / summary.json / DEV-PLACEHOLDERS.md come ONLY
  from those JSON files (provider usage on chat spans). Missing runs are
  marked PENDING; nothing is estimated or interpolated.
- Dry-run runs ONE offline mock run through the exact same child/JSON/
  aggregation path into evidence/dry-run/, banner-labelled NOT REAL.
  Mock usage is None by construction, so a dry-run can never leak a
  fabricated token number into the real summary (separate directory).
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.abspath(__file__))
QUESTIONS_FILE = os.path.join(ROOT, "samples", "questions.txt")
REAL_DIR = os.path.join(ROOT, "evidence", "real-runs")
DRY_DIR = os.path.join(ROOT, "evidence", "dry-run")
ACCEPT_Q_INDEX = 1  # Q2 (Sentry question); acceptance only, not in the 16
CHILD_TIMEOUT_SECONDS = 900

# Span attributes kept in run JSON. Message bodies, queries, full URLs and
# tool arguments stay out of the evidence files (they live in Sentry only
# when BRIEFSCOUT_RECORD_MESSAGES=1, and in the brief's source list).
_KEEP_ATTRS = (
    "gen_ai.conversation.id", "gen_ai.provider.name", "gen_ai.request.model",
    "gen_ai.response.model", "gen_ai.response.finish_reasons",
    "gen_ai.usage.input_tokens", "gen_ai.usage.output_tokens",
    "gen_ai.usage.total_tokens", "gen_ai.tool.name", "briefscout.step",
    "briefscout.version", "briefscout.cache", "briefscout.page_chars",
    "briefscout.model_queue_seconds", "briefscout.sources_read",
    "briefscout.sources_total", "briefscout.query_chars", "source.host",
    "error.type",
)


def load_questions() -> list[str]:
    out = []
    with open(QUESTIONS_FILE, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#"):
                out.append(line)
    return out


def plan(questions: list[str]) -> list[dict]:
    """accept + v1 x N + v2 x N, in run order (v1 day first, per quota)."""
    runs = [{"id": "accept-v2", "version": "v2",
             "q_index": ACCEPT_Q_INDEX, "kind": "accept"}]
    for version in ("v1", "v2"):
        for i, _q in enumerate(questions):
            runs.append({"id": f"{version}-q{i + 1}", "version": version,
                         "q_index": i, "kind": "compare"})
    return runs


def env_presence() -> dict:
    """Key presence only -- values are never read into output."""
    sys.path.insert(0, ROOT)
    from main import load_dotenv
    load_dotenv(os.path.join(ROOT, ".env"))
    return {
        "SENTRY_DSN": bool(os.environ.get("SENTRY_DSN", "").strip()),
        "BRIEFSCOUT_API_KEY": bool(
            os.environ.get("BRIEFSCOUT_API_KEY", "").strip()),
        "GROQ_API_KEY": bool(os.environ.get("GROQ_API_KEY", "").strip()),
        "BRIEFSCOUT_PROVIDER": os.environ.get(
            "BRIEFSCOUT_PROVIDER", "").strip() or "(default groq)",
        "BRIEFSCOUT_MODEL": os.environ.get(
            "BRIEFSCOUT_MODEL", "").strip() or "(preset default)",
    }


# ---------------------------------------------------------------- child run
def child_main(args) -> int:
    """One run in a fresh process; writes one JSON file. Exit 0 = ran."""
    sys.path.insert(0, ROOT)
    from main import load_dotenv
    if not args.dry:
        load_dotenv(os.path.join(ROOT, ".env"))
        # Submission runs use only our own test questions + public URLs;
        # recording lets the run replay in Sentry Conversations.
        os.environ["BRIEFSCOUT_RECORD_MESSAGES"] = "1"
    from briefscout.agent import BriefScout

    agent = BriefScout(version=args.version)
    started = datetime.now(timezone.utc)
    t0 = time.perf_counter()
    error = ""
    brief_md, sources = "", []
    try:
        brief = agent.run(args.question)
        brief_md = brief.render_markdown()
        sources = [{"url": s.url, "status": s.status, "error": s.error}
                   for s in brief.sources]
    except Exception as exc:  # recorded, not hidden; parent decides
        error = f"{type(exc).__name__}: {exc}"
    finally:
        agent.tracer.flush()
    wall = time.perf_counter() - t0

    spans = [{
        "op": r.op, "name": r.name, "seconds": round(r.seconds, 3),
        "status": r.status,
        "attrs": {k: r.attributes[k] for k in _KEEP_ATTRS
                  if k in r.attributes},
    } for r in agent.tracer.records]

    payload = {
        "id": args.run_id, "version": args.version, "question": args.question,
        "kind": args.kind, "real": not args.dry,
        "mock": not agent.llm.live,
        "provider": agent.llm.provider, "model": agent.llm.effective_model,
        "tracing_enabled": agent.tracer.enabled,
        "tracing_disabled_reason": agent.tracer.disabled_reason,
        "conversation_id": agent.tracer.conversation_id,
        "started_utc": started.isoformat(),
        "wall_seconds": round(wall, 3), "error": error,
        "sources": sources, "spans": spans, "brief_markdown": brief_md,
    }
    payload["stats"] = run_stats(payload)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)
    print(f"{args.run_id}: wall={wall:.1f}s error={error or '-'} "
          f"chat={payload['stats']['chat_calls']} "
          f"tokens={payload['stats']['total_tokens']}")
    return 0 if not error else 1


def run_stats(payload: dict) -> dict:
    """All numbers derived from span records only; None stays None."""
    chats = [s for s in payload["spans"] if s["op"] == "gen_ai.chat"]
    fetches = [s for s in payload["spans"]
               if s["attrs"].get("gen_ai.tool.name") == "fetch_page"]
    searches = [s for s in payload["spans"]
                if s["attrs"].get("gen_ai.tool.name") == "web_search"]
    def tok(key):
        vals = [s["attrs"].get(key) for s in chats]
        return (sum(v for v in vals if isinstance(v, int)),
                sum(1 for v in vals if not isinstance(v, int)))
    in_tok, in_missing = tok("gen_ai.usage.input_tokens")
    out_tok, out_missing = tok("gen_ai.usage.output_tokens")
    parent = next((s for s in payload["spans"]
                   if s["op"] == "gen_ai.invoke_agent"), None)
    fetch_bad = [s for s in fetches if s["status"] == "error"
                 or s["attrs"].get("briefscout.page_chars") == 0]
    return {
        "chat_calls": len(chats),
        "chat_errors": sum(1 for s in chats if s["status"] == "error"),
        "steps": sorted({s["attrs"].get("briefscout.step", "?")
                         for s in chats}),
        "input_tokens": in_tok if chats and not in_missing else None,
        "output_tokens": out_tok if chats and not out_missing else None,
        "total_tokens": (in_tok + out_tok
                         if chats and not in_missing and not out_missing
                         else None),
        "usage_missing_spans": max(in_missing, out_missing),
        "response_models": sorted({s["attrs"].get("gen_ai.response.model")
                                   for s in chats} - {None}),
        "search_calls": len(searches),
        "search_errors": sum(1 for s in searches if s["status"] == "error"),
        "fetch_calls": len(fetches),
        "fetch_failed_or_empty": len(fetch_bad),
        "cache_hits": sum(1 for s in fetches
                          if s["attrs"].get("briefscout.cache") == "hit"),
        "fetch_span_seconds_sum": round(sum(s["seconds"] for s in fetches), 3),
        "sources_read": (parent or {}).get("attrs", {}).get(
            "briefscout.sources_read"),
        "sources_total": (parent or {}).get("attrs", {}).get(
            "briefscout.sources_total"),
        "wall_seconds": payload["wall_seconds"],
    }


def acceptance_problems(payload: dict) -> list[str]:
    """Gate before the 16: real model, real usage, real tracing."""
    p, st = [], payload["stats"]
    if payload["error"]:
        p.append(f"run error: {payload['error']}")
    if payload["mock"] or payload["provider"] == "mock" \
            or payload["model"] == "mock":
        p.append("mock model -- API key did not take effect")
    if not payload["tracing_enabled"]:
        p.append(f"Sentry tracing off: {payload['tracing_disabled_reason']}")
    if st["chat_calls"] == 0:
        p.append("no gen_ai.chat spans")
    if st["usage_missing_spans"]:
        p.append(f"{st['usage_missing_spans']} chat span(s) missing "
                 "provider usage -- do not estimate, switch provider")
    if not st["response_models"] or st["response_models"] == ["mock"]:
        p.append("no real response model on chat spans")
    return p


# ------------------------------------------------------------------- parent
def spawn(run: dict, question: str, out_path: str, dry: bool) -> dict | None:
    env = dict(os.environ)
    if dry:
        for k in ("BRIEFSCOUT_API_KEY", "GROQ_API_KEY", "SENTRY_DSN",
                  "BRIEFSCOUT_RECORD_MESSAGES"):
            env.pop(k, None)
        env["BRIEFSCOUT_OFFLINE"] = "1"
    cmd = [sys.executable, os.path.abspath(__file__), "--one",
           "--run-id", run["id"], "--version", run["version"],
           "--kind", run["kind"], "--question", question,
           "--out", out_path] + (["--dry"] if dry else [])
    try:
        proc = subprocess.run(cmd, cwd=ROOT, env=env,
                              timeout=CHILD_TIMEOUT_SECONDS,
                              capture_output=True, text=True)
        print(" ", proc.stdout.strip() or proc.stderr.strip()[-300:])
    except subprocess.TimeoutExpired:
        print(f"  {run['id']}: TIMEOUT after {CHILD_TIMEOUT_SECONDS}s "
              "(no JSON written; rerun resumes here)")
        return None
    if not os.path.exists(out_path):
        print(f"  {run['id']}: child wrote no JSON "
              f"(exit {proc.returncode}): {proc.stderr.strip()[-300:]}")
        return None
    with open(out_path, encoding="utf-8") as fh:
        return json.load(fh)


def load_run(directory: str, run_id: str) -> dict | None:
    path = os.path.join(directory, f"{run_id}.json")
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (ValueError, OSError):
        return None


def is_complete(payload: dict | None) -> bool:
    return bool(payload and payload.get("real") and not payload.get("mock")
                and not payload.get("error"))


def summarize(directory: str, questions: list[str], banner: str) -> dict:
    runs = plan(questions)
    by_id = {r["id"]: load_run(directory, r["id"]) for r in runs}
    summary = {"banner": banner,
               "generated_utc": datetime.now(timezone.utc).isoformat(),
               "runs": {rid: (p["stats"] if p else None)
                        for rid, p in by_id.items()},
               "complete_compare_runs": sum(
                   1 for r in runs if r["kind"] == "compare"
                   and is_complete(by_id[r["id"]])),
               "expected_compare_runs": 2 * len(questions)}
    os.makedirs(directory, exist_ok=True)
    with open(os.path.join(directory, "summary.json"), "w",
              encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=1)

    def cell(rid, key):
        p = by_id.get(rid)
        if not p:
            return "PENDING"
        v = p["stats"].get(key)
        return "—" if v is None else str(v)

    lines = [f"# BriefScout run summary — {banner}", "",
             f"Generated {summary['generated_utc']}. Numbers come only from "
             "provider usage / span records in the per-run JSON files in "
             "this directory. PENDING = not run yet; nothing estimated.",
             "", "| Q | v1 tokens | v2 tokens | v1 wall s | v2 wall s | "
             "v1 fetch fail/total | v2 fetch fail/total | "
             "v1 sources read/total | v2 sources read/total |",
             "|---|---|---|---|---|---|---|---|---|"]
    for i, q in enumerate(questions):
        v1, v2 = f"v1-q{i + 1}", f"v2-q{i + 1}"
        lines.append(
            f"| Q{i + 1} | {cell(v1, 'total_tokens')} | "
            f"{cell(v2, 'total_tokens')} | {cell(v1, 'wall_seconds')} | "
            f"{cell(v2, 'wall_seconds')} | "
            f"{cell(v1, 'fetch_failed_or_empty')}/{cell(v1, 'fetch_calls')} | "
            f"{cell(v2, 'fetch_failed_or_empty')}/{cell(v2, 'fetch_calls')} | "
            f"{cell(v1, 'sources_read')}/{cell(v1, 'sources_total')} | "
            f"{cell(v2, 'sources_read')}/{cell(v2, 'sources_total')} |")
    done = summary["complete_compare_runs"]
    lines += ["", f"Compare runs complete: {done}/"
              f"{summary['expected_compare_runs']}.",
              "Fetch span-seconds sums and per-step detail: summary.json. "
              "Note v2 fetch is parallel, so its span-seconds sum is not a "
              "wall-clock segment; wall s is the comparable latency number.",
              ""]
    with open(os.path.join(directory, "SUMMARY.md"), "w",
              encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    write_placeholders(directory, by_id, questions, banner)
    return summary


def write_placeholders(directory, by_id, questions, banner):
    """Map DEV-post placeholders to real values, or leave them pending."""
    accept = by_id.get("accept-v2")
    compare = [by_id.get(f"{v}-q{i + 1}") for v in ("v1", "v2")
               for i in range(len(questions))]
    all_done = all(is_complete(p) for p in compare)
    def pend(what):
        return f"PENDING （待真跑）: {what}"
    provider = (accept or {}).get("provider")
    models = sorted({m for p in compare if p
                     for m in p["stats"]["response_models"]})
    lines = [f"# DEV post placeholder values — {banner}", "",
             "Fill DEV-POST-FINAL-20261224.md placeholders ONLY from here / "
             "SUMMARY.md / Sentry UI screenshots. PENDING = do not publish.",
             "",
             f"1. demo link/video: {pend('record after real runs')}",
             f"2. provider+model: {provider} / {', '.join(models)}"
             if provider and models and all_done else
             f"2. provider+model: {pend('acceptance + 16 runs')}",
             f"3. screenshots S1-S3: {pend('Sentry UI, acceptance/v2 run; conversation_id in run JSON')}",
             f"4. question set: {len(questions)} questions x v1/v2"
             + ("" if all_done else f" -- {pend('runs incomplete')}"),
             f"5. v1 fetch failures: see SUMMARY.md column"
             + ("" if all_done else f" -- {pend('v1 runs incomplete')}"),
             f"6. token table: SUMMARY.md"
             + ("" if all_done else f" -- {pend('16 runs incomplete')}"),
             f"7. latency table: SUMMARY.md wall s (incl. any 429 backoff)"
             + ("" if all_done else f" -- {pend('16 runs incomplete')}"),
             "8. cost: free tier, self-paid amount to re-verify against the "
             "provider console after runs (do not pre-write $0.00 USD)",
             f"9. v2 screenshot S5 + before/after: {pend('Sentry UI + SUMMARY.md')}",
             f"10. What I'd Do Next: {pend('write from real traces')}", ""]
    with open(os.path.join(directory, "DEV-PLACEHOLDERS.md"), "w",
              encoding="utf-8") as fh:
        fh.write("\n".join(lines))


def dry_run(questions: list[str]) -> int:
    presence = env_presence()
    runs = plan(questions)
    print("DRY-RUN (offline mock, NOT REAL numbers, no network, no key use)")
    print(f"questions={len(questions)} planned runs={len(runs)} "
          f"(1 accept + {len(runs) - 1} compare)")
    for r in runs:
        print(f"  {r['id']:10s} {r['version']} Q{r['q_index'] + 1}: "
              f"{questions[r['q_index']]}")
    print("env presence (values never printed): "
          + ", ".join(f"{k}={v}" for k, v in presence.items()))
    missing = [k for k in ("SENTRY_DSN",) if not presence[k]] + (
        [] if presence["BRIEFSCOUT_API_KEY"] or presence["GROQ_API_KEY"]
        or presence["BRIEFSCOUT_PROVIDER"] == "kilo"
        else ["BRIEFSCOUT_API_KEY/GROQ_API_KEY"])
    print("real mode would " + ("start now" if not missing else
          f"REFUSE, missing: {', '.join(missing)}"))
    # One offline mock run through the identical child->JSON->summary path.
    run = {"id": "accept-v2", "version": "v2",
           "q_index": ACCEPT_Q_INDEX, "kind": "accept"}
    payload = spawn(run, questions[ACCEPT_Q_INDEX],
                    os.path.join(DRY_DIR, "accept-v2.json"), dry=True)
    if payload is None:
        print("DRY-RUN FAILED: mock child produced no JSON")
        return 1
    problems = acceptance_problems(payload)
    print(f"mock acceptance gate correctly blocks batch: {problems}")
    summary = summarize(DRY_DIR, questions,
                        "DRY-RUN MOCK -- NOT REAL, DO NOT CITE")
    print(f"dry summary written: {DRY_DIR}/SUMMARY.md "
          f"(complete compare {summary['complete_compare_runs']}/"
          f"{summary['expected_compare_runs']}, tokens must be PENDING/—)")
    ok = payload["mock"] and payload["stats"]["total_tokens"] is None \
        and bool(problems)
    print("DRY-RUN " + ("OK" if ok else "FAILED honesty checks"))
    return 0 if ok else 1


def real_run(questions: list[str], max_runs: int, force: bool) -> int:
    presence = env_presence()
    print("env presence (values never printed): "
          + ", ".join(f"{k}={v}" for k, v in presence.items()))
    if not (presence["BRIEFSCOUT_API_KEY"] or presence["GROQ_API_KEY"]
            or presence["BRIEFSCOUT_PROVIDER"] == "kilo"):
        print("REFUSE: no BRIEFSCOUT_API_KEY/GROQ_API_KEY and "
              "BRIEFSCOUT_PROVIDER is not kilo in .env. Add a free "
              "provider key (never via chat) or set "
              "BRIEFSCOUT_PROVIDER=kilo (keyless), rerun the same "
              "command. Mock numbers are never substituted.")
        return 2
    if not presence["SENTRY_DSN"]:
        print("REFUSE: no SENTRY_DSN in .env -- traces would stay local.")
        return 2
    try:
        import sentry_sdk  # noqa: F401
    except ImportError:
        print("REFUSE: sentry-sdk not importable -- run with "
              ".venv/bin/python (pip install -r requirements.txt).")
        return 2

    runs = plan(questions)
    done_this_invocation = 0
    for run in runs:
        out = os.path.join(REAL_DIR, f"{run['id']}.json")
        existing = None if force else load_run(REAL_DIR, run["id"])
        if is_complete(existing):
            print(f"{run['id']}: already complete, skip (resume)")
            if run["kind"] == "accept":
                problems = acceptance_problems(existing)
                if problems:
                    print(f"acceptance gate FAILED on stored run: {problems}")
                    return 1
            continue
        if max_runs and done_this_invocation >= max_runs:
            print(f"--max-runs {max_runs} reached; rerun same command to "
                  "resume (quota pacing).")
            break
        print(f"{run['id']}: running ({run['version']}, "
              f"Q{run['q_index'] + 1}) ...")
        payload = spawn(run, questions[run["q_index"]], out, dry=False)
        done_this_invocation += 1
        if payload is None:
            summarize(REAL_DIR, questions, "REAL RUNS (partial)")
            return 1
        if run["kind"] == "accept":
            problems = acceptance_problems(payload)
            if problems:
                print(f"acceptance gate FAILED, batch not started: {problems}")
                print("Fix the cause, delete evidence/real-runs/"
                      "accept-v2.json, rerun. See "
                      "evidence/real-run-prep-batch1181.md §4.")
                summarize(REAL_DIR, questions, "REAL RUNS (acceptance failed)")
                return 1
            print("acceptance gate PASSED: real usage on chat spans, "
                  "Sentry tracing on. Screenshot S1-S3 from Sentry UI "
                  f"(conversation_id={payload['conversation_id']}).")
    summary = summarize(REAL_DIR, questions, "REAL RUNS")
    print(f"summary: {REAL_DIR}/SUMMARY.md -- compare complete "
          f"{summary['complete_compare_runs']}/"
          f"{summary['expected_compare_runs']}")
    if summary["complete_compare_runs"] < summary["expected_compare_runs"]:
        print("Batch incomplete (quota/failure): rerun the same command "
              "to resume; completed runs are skipped.")
        return 3
    print("All 16 compare runs complete. Next: Sentry UI screenshots "
          "S1-S5, fill DEV placeholders from DEV-PLACEHOLDERS.md, "
          "remove BRIEFSCOUT_RECORD_MESSAGES if you added it to .env.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true",
                    help="offline mock proof; no key, no network")
    ap.add_argument("--summarize-only", action="store_true",
                    help="rebuild SUMMARY from existing real-run JSONs")
    ap.add_argument("--max-runs", type=int, default=0,
                    help="cap runs this invocation (free-tier daily quota)")
    ap.add_argument("--force", action="store_true",
                    help="rerun even completed runs (burns quota)")
    ap.add_argument("--one", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--run-id"), ap.add_argument("--version")
    ap.add_argument("--kind"), ap.add_argument("--question")
    ap.add_argument("--out"), ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()
    questions = load_questions()
    if len(questions) != 8:
        print(f"expected 8 questions in samples/questions.txt, "
              f"found {len(questions)}")
        return 2
    if args.one:
        return child_main(args)
    if args.dry_run:
        return dry_run(questions)
    if args.summarize_only:
        s = summarize(REAL_DIR, questions, "REAL RUNS")
        print(f"compare complete {s['complete_compare_runs']}/"
              f"{s['expected_compare_runs']} -> {REAL_DIR}/SUMMARY.md")
        return 0
    return real_run(questions, args.max_runs, args.force)


if __name__ == "__main__":
    raise SystemExit(main())
