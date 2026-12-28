---
title: "BriefScout: 120 sources read, 10 unread, 0 faked — tracing a research agent across 17 real runs"
published: false
tags: devchallenge, sentrychallenge
---

*This is a submission for the [Sentry Agent Tracing Challenge](https://dev.to/challenges/sentry-2026-12-02)*

## What I Built

BriefScout is a small web-research agent. Give it a question and it plans
search queries, searches the web, fetches pages, summarizes each source,
and synthesizes a short brief with a source list.

I picked research on purpose. An agent that works on the open web fails in
places an inbox or dependency agent never sees: sources return 403, time
out, or serve pages that are mostly navigation and boilerplate. Most of
the cost — and most of the failure modes — live *between* model calls,
which is exactly what tracing is for.

The rule the whole design hangs on: a claim is only as good as a page that
was actually read. Unread sources are flagged with their reason and
never cited as sources — they are listed separately as unread,
with the reason (both versions share this, and the
summary-notes design below). If no source could be read, synthesis is
skipped entirely rather than letting the model write a brief from nothing.

### One real brief (excerpt)

From the v2 run of "What is new in SQLite 3.47?" (7/7 sources read;
full text in the per-run JSON linked under Code):

> SQLite 3.47.0 was released on **2024-10-21**
> (https://sqlite.org/releaselog/3_47_0.html). It included:
>
> - **SQL language / core changes**
>   - Arbitrary expressions allowed in the second argument to `RAISE`.
>   - Right-to-left array access with the `->>` operator when the
>     right-hand side is negative. [...]
> - **Performance optimizations**
>   - Subquery reuse for `IN` operators.
>   - Bloom filters for `IN` subqueries. [...]

Citation integrity across all 17 real runs is checked mechanically by
`audit_briefs.py` in the repo (report:
[evidence/brief-citation-audit.md](https://github.com/PandiChang/briefscout/blob/main/evidence/brief-citation-audit.md)):
17/17 briefs produced, 120 sources read and 10 unread; no unread
source is cited as if read, and all 10 unread sources appear in the
final Sources list annotated "could not be read" with their reason.
One run shows the audit's blind spot honestly: in v2-q7 the brief
cites no source inline in its body — all seven read sources appear
only in its final Sources list (plus the one unread source, annotated
with its HTTP 403), so the body-only counter scores it 0 cited. The
sources were read and listed; inline citation placement is model
variance the audit cannot grade. That is a citation check, not a
quality grade: brief quality was not human-graded and claim-level
accuracy against page text was not measured.


## Demo

[36-second mock-search/fetch demo recording (silent, on-screen text)](https://github.com/PandiChang/briefscout/blob/main/evidence/demo/briefscout-demo.mp4) — disclosure: search and fetch in this recording are mocked (`example.org/mock/*` pages); the model calls in its log were live free-tier kilo calls (it predates `--demo` forcing a fully offline mock model), so the brief it produces cannot answer the question and lists those mock pages as sources; it shows only the pipeline and span shape, not real-web research. The real-web evidence is the 16 comparison runs and the acceptance run below. Local demo log: [evidence/demo/demo-run-20261225.txt](https://github.com/PandiChang/briefscout/blob/main/evidence/demo/demo-run-20261225.txt). No login is needed to watch it or to run the offline smoke test (`python3 main.py --demo`).

## Code

https://github.com/PandiChang/briefscout (MIT). Per-run raw JSON with provider usage: [evidence/real-runs/](https://github.com/PandiChang/briefscout/tree/main/evidence/real-runs).

### Architecture

Hand-written agent loop, no agent framework, so every span is deliberate:

```
question
  -> plan_queries        (model call)
  -> web_search          (tool)
  -> fetch_page  x N     (tool; v1 serial, v2 bounded-parallel)
  -> summarize_page x N  (model call per source)
  -> synthesize          (model call -> brief with citations)
```

The model client speaks the OpenAI-compatible chat API over plain HTTP,
so the provider is an environment switch.
The runs below used the Kilo AI Gateway's anonymous free tier
(no account, no API key) with the fixed model
`upstage/solar-mini-4-5-free`; every usage figure is the provider's
own returned `usage` block, and the provider reported `cost: 0` on
the probe call. Self-paid amount: $0.00 USD. On a paid provider the
same spans apply unchanged; expect fewer 429 waits in the chat spans
and a per-question bill dominated by summarize input tokens (the
table below is the budget), not different trace shape.

## How I Traced My Agent with Sentry

Manual instrumentation with sentry-sdk 3.1.0, following Sentry's documented
gen_ai conventions:

- `invoke_agent briefscout-research` (`gen_ai.invoke_agent`) as the parent
  span for one research task;
- `chat {model}` spans (`gen_ai.chat`) for every model call, tagged with
  `briefscout.step` (plan_queries / summarize_page / synthesize), provider,
  requested and response model, token usage read from the provider
  response, and finish reason;
- `execute_tool {tool}` spans (`gen_ai.execute_tool`) for search and fetch;
- a `gen_ai.conversation.id` per task, so a run replays in the
  Conversations view.

I deliberately did not use Sentry's OpenAI auto-integration: the client is
stdlib HTTP, and auto-instrumentation would double-count model spans and
lose the step identity that makes the trace readable.

Two honesty choices in the instrumentation itself. First, message
recording is off by default: queries, full source URLs and tool arguments
stay local (Sentry gets host and lengths). For the submission runs below
I explicitly turned recording on so the runs replay in Conversations —
those runs use only my own test questions and public URLs, and that is
the only content recorded. Second, free-tier rate limiting is not
hidden: a 429 is waited out via a bounded `Retry-After` backoff inside
the chat span (no blind retry without the header), so throttling shows
up in the trace as time spent, instead of silently dropping a source.


## What the Traces Showed

I kept a naive v1 and a fixed v2 behind a flag and ran both over the same
fixed question set, one run per question per version, so every claim
below is a before/after on the same questions — not identical live-web
inputs: search results, fetched pages and rate-limit waits vary over
time, and the two versions ran back to back on the same day, so
single-run differences are indicative, not statistically
significant. Wall-clock figures include any 429 backoff, and v2 caps
model concurrency at 2, which also shapes its latency.
Concretely: 8 fixed questions, one run per question per version
(16 runs), run on 2026-12-25, v1 first then v2, plus one separate
acceptance run. v1 made 71 model calls, v2 made 74.

**1. Silent tool failure.** In v1, `fetch_page` swallowed HTTP errors and
returned empty text. In the trace that looked like a fast, successful tool
span; in the brief, the source was listed as empty with no reason —
a blocked page, a timeout, or a genuinely empty page all looked the
same. In these runs v1 had 5 of 60 fetches come back with no text
extracted (8%), every one recorded only as "no text extracted" —
the trace could not say why. The same failure class in v2 (5 of 63)
carried its reason on the span: HTTP 403 four times and HTTP 429
once. 
**2. Wasted tokens.** v1 fed naive tag-stripped page text — navigation,
footers, boilerplate and all — into every summarize call (both versions
cap a page at 12,000 characters, so the gap is extraction noise, not
unbounded pages). The chat spans made the cost visible per source.
Totals came to 165,963 tokens for v1 (138,323 in / 27,640 out)
versus 156,610 for v2 (129,121 in / 27,489 out) — about 6% fewer,
and not uniformly: v2 used more on Q1, Q2 and Q6, where it read
more sources (58 of 63 versus v1's 55 of 60). Extraction noise is
real but smaller than the variance from which sources happen to
load; the spans are what let me say that honestly instead of
claiming a clean win.

| Question | v1 total tokens | v2 total tokens | v1 wall s | v2 wall s |
|---|---|---|---|---|
| Q1 | 21,086 | 21,506 | 62.7 | 33.6 |
| Q2 | 12,423 | 19,777 | 47.0 | 47.3 |
| Q3 | 28,200 | 23,096 | 57.5 | 31.9 |
| Q4 | 23,260 | 14,698 | 60.3 | 37.8 |
| Q5 | 23,458 | 19,582 | 49.2 | 44.5 |
| Q6 | 13,257 | 20,358 | 50.9 | 45.0 |
| Q7 | 26,446 | 22,284 | 75.7 | 42.2 |
| Q8 | 17,833 | 15,309 | 48.7 | 29.8 |
| **Total** | **165,963** | **156,610** | **452.0** | **312.1** |

**3. Serial fetch latency.** v1 fetched pages one at a time, so wall-clock
time was the sum of every slow source. Total wall time fell from 452.0s (v1) to 312.1s (v2), about 31%
faster, with v2 quicker on seven of eight questions (Q2 was a wash:
47.0s vs 47.3s). Parallel fetch is the main lever; per-question
figures are in the table above.

**4. Cost.** All 17 runs (acceptance + 16 comparison) ran on the
anonymous free tier: 154 model calls, 341,867 tokens in total,
self-paid $0.00 USD. At paid prices the per-question totals in the
table are the budget line that matters — a single question here
burns 12k-28k tokens, most of it summarize calls over fetched
pages.

### How I fixed it

Three changes are v2-only; the shared design principles (summary notes
carried forward instead of raw pages, and skipping synthesis when no
source could be read) are in both versions and are not part of the
before/after claim.

- Fetch errors surface on the tool span with their reason, with bounded
  retry and backoff; a source that still fails is marked unread *with its
  reason* in the brief and never cited as a source.
- Main-text extraction instead of tag-stripping. v2 also has an
  in-process URL cache (cache hits are spans too), but it only helps
  repeated questions inside one process: each comparison run below was a
  fresh process, so the cache contributed nothing to the token or
  latency numbers in this post — I am not claiming a hit rate here.
- Bounded-concurrency parallel fetch instead of serial fetching.


## Traces and Screenshots

Acceptance trace `34a04f8f0d434f5ab9a5c48e17e3516b`: root `invoke_agent briefscout-research`, 43.05s, 39 spans, 0 issues; 9 `gen_ai.chat` calls, 19,294 tokens, 7/7 sources read.

![Sentry trace waterfall: invoke_agent root with gen_ai.chat and gen_ai.execute_tool spans](https://raw.githubusercontent.com/PandiChang/briefscout/main/evidence/screenshots/S1-sentry-ui.png)

![Failed web_search tool span expanded: RuntimeError, 9.62s, query input recorded](https://raw.githubusercontent.com/PandiChang/briefscout/main/evidence/screenshots/S5-sentry-ui.png)

![Agent Activity transcript: 9 LLM calls, web_search and fetch_page tool spans, one error, gen_ai.chat detail with token counts](https://raw.githubusercontent.com/PandiChang/briefscout/main/evidence/screenshots/S3-sentry-ui.png)

The Sentry project is private, so there is no public trace link;
S1-S5 captures (PNG and PDF) are in the repo:
https://github.com/PandiChang/briefscout/tree/main/evidence/screenshots
Two reading notes on the waterfall: a `web_search` span's duration
includes the ddgs-to-DuckDuckGo-Lite fallback wait, so it runs longer
than its `http.client` child, which is only the network leg; and v2's
parallel `fetch_page` spans nest unevenly in the UI because thread-pool
context propagation is imperfect — cosmetic, but visible, and the
per-run JSON span records are the numbers I quote from.

## Bonus

Citation integrity first, because it is the claim the audit can
actually prove: across 17 real runs, 120 sources read, 10 unread,
and 0 unread sources cited as if read. Conversations: every run carries a `gen_ai.conversation.id`, so the acceptance run replays end to end in Sentry's Conversations view. Broken tool calls: the v1 silent-failure class above (5/60 fetches, no reason on the span) versus v2 (5/63, reason on the span: HTTP 403 x4, 429 x1). Wasted tokens: the observed v1-to-v2 token gap was about 6%, within live-web variance (extraction noise is real but smaller than that variance, so this is not a clean causal saving), and input tokens were about 83% of the total — summarize calls over fetched pages are the budget line.

### What I'd do next

Three things the traces argue for next. First, a per-source token
budget on summarize: input tokens dominate (about 83% of the
total), and a few long pages drive most of it, so truncating by
relevance instead of a flat 12,000-character cap is the biggest
lever left. Second, search quality: 10 of 44 search calls errored
across the two versions in the 16 comparison runs (v1 6/22, v2 4/22;
about 23%), the DuckDuckGo Lite fallback kept those runs alive but
nothing checks whether fallback results are as good, and the fallback
path deserves its own span-level alert instead of being visible only
in hindsight. Third,
repeat runs per question — single-run token differences of ±30%
between versions on the same question are mostly live-web variance,
and I would rather average three runs than argue from one.

### Steal this: unread-source marking in four moves

- Record every fetch outcome with its reason on the tool span; an
  empty result with no reason is a silent failure, not a success.
- Carry a per-source read/unread flag (with the failure reason) into
  synthesis, and forbid citing unread sources as evidence.
- List unread sources separately in the output, annotated
  "could not be read" plus the reason, instead of dropping them.
- Audit citations mechanically after the run: count read, unread,
  and unread-cited-as-read; the last number must stay 0.
