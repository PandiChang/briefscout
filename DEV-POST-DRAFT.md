# DEV post draft — BriefScout (Sentry Agent Tracing Challenge)

Status: skeleton only. Every number/screenshot below is a placeholder to be
filled from real Sentry traces after registration; mock numbers never enter
the post. Deadline 2026-12-27 23:59 PST; internal deadline 2026-12-26.
Tags: #sentrychallenge (+ official template tags at publish time).

## Title (working)

BriefScout: the research agent that used to cite pages it never read —
and the traces that caught it

## What I Built

BriefScout is a small web-research agent: plan queries → search → fetch →
summarize each source → synthesize a brief with citations. Hand-written loop,
no framework, so every span is deliberate. [Demo video/link placeholder]

## How I Traced It

Manual Sentry SDK 3.x instrumentation: `invoke_agent briefscout-research`
parenting `chat {model}` spans (gen_ai.chat, step-tagged
plan/summarize/synthesize, token usage, finish reason) and
`execute_tool {tool}` spans, plus `gen_ai.conversation.id` for the
Conversations view. Message content recorded only for my own test questions.
[Trace screenshot placeholders]

## What the Traces Showed

1. Silent tool failure: v1 fetch swallowed HTTP errors; the span looked
   "ok" and the brief couldn't say why a source was missing.
   [v1 trace + numbers placeholder]
2. Wasted tokens: boilerplate-heavy page text in every summarize call,
   duplicate fetches across runs. [token table placeholder]
3. Serial fetch latency. [latency table placeholder]

## Fixes (v2)

Errors surface on the tool span with retry/backoff; unread sources are
flagged with reasons and never cited; main-text extraction + URL cache
(cache hits are spans); bounded-concurrency parallel fetch; synthesis is
skipped entirely when no source could be read.
[v2 trace + before/after table placeholder]

## What I'd Do Next

[placeholder after real runs]
