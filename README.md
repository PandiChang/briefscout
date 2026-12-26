# BriefScout

A small web-research agent, traced end to end with Sentry Agent Tracing.
Built for the DEV **Sentry Agent Tracing Challenge** (Dec 9-27, 2026;
submissions close Dec 28, 2026, 15:59 CST / UTC+8;
$3,000 USD across three winners of $1,000 USD each).

Give it a research question. BriefScout plans search queries, searches the
web, fetches pages, summarizes each source, and synthesizes a short brief
with a source list; claims are only as good as the pages actually read
(unread sources are listed separately as unread, never cited).

## Results first (16/16 real runs, 2026-12-25)

Free model `upstage/solar-mini-4-5-free` (Kilo anonymous free tier, no
account, no API key); self-paid **$0.00 USD**. Same 8 questions, v1 then v2:

| Version | Tokens | Wall s | Model calls | Fetch failed/empty |
|---|---:|---:|---:|---:|
| v1 naive | 165,963 | 452.0 | 71 | 5/60, no reason on span |
| v2 fixed | 156,610 | 312.1 | 74 | 5/63, reason on span (403x4, 429x1) |

v2: about 31% faster, about 6% fewer tokens (single-run live-web variance
applies; Q1/Q2/Q6 v2 used more tokens). Recompute from raw per-run JSON:

```bash
python3 -c "import json; d=json.load(open('evidence/real-runs/summary.json'))['runs']; [print(v, sum(x['total_tokens'] for k,x in d.items() if k.startswith(v+'-')), round(sum(x['wall_seconds'] for k,x in d.items() if k.startswith(v+'-')),1)) for v in ('v1','v2')]"
# v1 165963 452.0
# v2 156610 312.1
```

Demo: [36s mock-search/fetch recording](https://github.com/PandiChang/briefscout/blob/main/evidence/demo/briefscout-demo.mp4) — search and fetch are mocked (`example.org/mock/*` pages); the model calls in the recording log were live free-tier kilo calls (the recording predates `--demo` forcing a fully offline mock model), so it shows only the pipeline/span shape, not real-web research; the real-web evidence is the 16 comparison runs above.
Sentry screenshots S1-S5: `evidence/screenshots/` (PNG and PDF; the
Sentry project is private, so no public trace link).
Citation audit over all 17 real runs (`python3 audit_briefs.py`,
report in `evidence/brief-citation-audit.md`): 17/17 briefs, 120
sources read / 10 unread, 0 unread sources cited as if read, all 10
unread annotated "could not be read" in Sources. Mechanical citation
check only — brief quality was not human-graded.

## Why this agent

A research agent is a good tracing subject because most of its cost and
most of its failure modes live *between* model calls: searches that return
junk, pages that 403, summaries of pages that were never actually read,
and context that grows every round. The submission post is built around
what the traces showed about those gaps, not around the brief itself.

Story confirmed by real traces (16/16 runs, 2026-12-25; see evidence/real-runs/SUMMARY.md):

1. **Silent tool failure** - v1 `fetch_page` swallows HTTP errors and
   returns empty text, so the trace shows a fast "ok" tool span and the
   brief cannot say *why* a source is missing (403? timeout? empty?).
   Fix: surface the error on the tool span, retry with backoff, and mark
   the source as unread with its reason in the brief.
2. **Wasted tokens** - v1 feeds naive tag-stripped page text (nav,
   footers, boilerplate included) into every summarize call.
   Fix: extract main text, cache by URL within a process (the cache is
   in-process only and each comparison run was a fresh process, so it
   contributed nothing to the numbers above), carry summary notes
   instead of raw pages.
3. **Serial fetch latency** - v1 fetches pages one at a time.
   Fix: bounded-concurrency parallel fetch.

## Architecture

Hand-written agent loop, no agent framework, so every span is deliberate:

```
question
  -> plan_queries        (model call)
  -> web_search          (tool: DuckDuckGo via ddgs, no key)
  -> fetch_page  x N     (tool: HTTP fetch; v1 serial, v2 parallel)
  -> summarize_page x N  (model call per source)
  -> synthesize          (model call -> brief with citations)
```

- **Model**: any OpenAI-compatible endpoint. `BRIEFSCOUT_PROVIDER`
  selects a free no-card preset - `kilo` (keyless free tier,
  `upstage/solar-mini-4-5-free`, used for the 16/16 runs), `groq`,
  `gemini`, or `openrouter` -
  and `BRIEFSCOUT_API_KEY` carries the key; `BRIEFSCOUT_BASE_URL` /
  `BRIEFSCOUT_MODEL` override the preset. Free catalogs rotate: confirm
  the model id in the provider console before a real run. Free-tier
  429s are waited out via `Retry-After` (bounded retries) inside the
  chat span.
- **Tracing** (manual instrumentation; real-model runs delivered to a
  real Sentry project 2026-12-25, 16/16 comparison runs plus acceptance): `sentry-sdk` 3.x with hand-written spans following
  Sentry's documented conventions - `invoke_agent briefscout-research`
  (`gen_ai.invoke_agent`) parenting `chat {model}` (`gen_ai.chat`, with
  `briefscout.step` = plan_queries / summarize_page / synthesize,
  provider, requested/response model, token usage, finish reason) and
  `execute_tool {tool}` (`gen_ai.execute_tool`) spans. Manual spans, not
  Sentry's OpenAI auto-integration: the model client is stdlib HTTP, and
  auto-instrumentation would double-count model spans and lose step
  identity. Each research task gets a `gen_ai.conversation.id`
  (`sentry_sdk.ai.set_conversation_id`) for the Conversations view.
  Queries and full source URLs stay local (Sentry gets host + lengths);
  message content is recorded only with `BRIEFSCOUT_RECORD_MESSAGES=1`
  (submission runs with your own test questions). If no source could be
  read, synthesis is skipped entirely - no brief is hallucinated from
  unread pages.
- **No-key mode**: with no `BRIEFSCOUT_API_KEY`, no keyless `kilo` preset, and
  no `SENTRY_DSN`, the agent runs against a deterministic mock model and
  prints span timings locally (`--demo` forces this fully offline mode).
  This is for smoke-testing the pipeline only - a real submission run
  needs real traces in Sentry.

## Run it

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in SENTRY_DSN; BRIEFSCOUT_API_KEY only if not using the keyless kilo preset

# offline smoke test (mock model, local span log)
python3 main.py --demo

# tests (offline, no keys needed)
python3 -m unittest discover -s tests

# one-command real batch: acceptance run, then v1 x8 + v2 x8 over
# samples/questions.txt, resumable across free-tier daily quota;
# writes evidence/real-runs/{*.json,SUMMARY.md,DEV-PLACEHOLDERS.md}
# (refuses without SENTRY_DSN and either an API key or the keyless kilo preset, BRIEFSCOUT_PROVIDER=kilo; --dry-run proves it offline)
.venv/bin/python run_real.py --dry-run
.venv/bin/python run_real.py

# single real run
python3 main.py "What changed in Python 3.13 free-threading support?"
python3 main.py --version v1 "..."   # naive baseline
python3 main.py --version v2 "..."   # fixed version (default)
```

## Layout

| Path | What |
|---|---|
| `main.py` | CLI entry point |
| `briefscout/agent.py` | agent loop (plan -> search -> fetch -> summarize -> synthesize) |
| `briefscout/tools.py` | `web_search`, `fetch_page` tool implementations |
| `briefscout/llm.py` | OpenAI-compatible model client (free presets: kilo/groq/gemini/openrouter) + mock fallback |
| `briefscout/tracing.py` | Sentry SDK 3.x manual gen_ai spans (local log without DSN) |
| `briefscout/brief.py` | brief data model + Markdown rendering |
| `samples/questions.txt` | fixed question set for v1/v2 comparison runs |
| `tests/` | unit tests: rendering, fetch/SSRF, planner, cache, SDK 3 span shape |
| `audit_briefs.py` | mechanical citation audit over the 17 real runs |
| `PROGRESS.md` | build log, registration checklist, schedule |
| `REGISTRATION-PREP.md` | registration runbook, first-run acceptance, rate-limit schedule, screenshot list |
| `DEV-POST-FINAL-20261224.md` | DEV submission post (English + Chinese对照, real numbers filled) |
| `DEV-POST-PUBLISH-ONLY.md` | publishable English text only, extracted verbatim (no internal notes, no Chinese); `published: false` until the approved submit step flips it in the DEV editor |
| `RECHECK.md` | review record (30-pass rounds, incl. known gaps) |

## Status

53 unit tests pass offline. Real-model comparison complete 2026-12-25:
v1 165,963 tokens / 452.0s wall vs v2 156,610 tokens / 312.1s wall
(about 31% faster, 6% fewer tokens; recomputed from per-run provider
usage in `evidence/real-runs/`). Sentry UI screenshots S1-S5 in
`evidence/screenshots/`, 36s mock-search/fetch demo recording (live free model, mock pages; see Demo note above) in `evidence/demo/`.
Self-paid: $0.00 USD. Requires Python 3.10+.
