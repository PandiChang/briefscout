# DEV post draft — BriefScout (Sentry Agent Tracing Challenge)

Status: skeleton only. Every number/screenshot below is a placeholder to be
filled from real Sentry traces after registration; mock numbers never enter
the post. Deadline 2026-12-27 23:59 PST = 2026-12-28 15:59 CST;
internal deadline 2026-12-26. Prize $3,000 USD (3 winners x $1,000 USD).
Tags: #sentrychallenge (+ official template tags at publish time).
Template alignment + screenshot list: see REGISTRATION-PREP.md sections 4-5.
Chinese对照要点 at the end of this file (for owner approval, not published).

## Title (working)

BriefScout: the research agent that used to cite pages it never read —
and the traces that caught it

## What I Built

BriefScout is a small web-research agent: plan queries → search → fetch →
summarize each source → synthesize a brief with citations. Hand-written loop,
no framework, so every span is deliberate. Unlike inbox/dependency agents,
BriefScout works on the open web, where sources can 403, time out, or return
boilerplate - and the interesting failures happen between model calls.
[Demo video/link placeholder] [Repo link placeholder]

## Architecture

[Span-tree / loop diagram placeholder: invoke_agent briefscout-research ->
plan (chat) -> web_search (tool) -> fetch_page x N (tool, v1 serial /
v2 bounded-parallel) -> summarize_page x N (chat) -> synthesize (chat).
Model: Groq free tier, OpenAI-compatible endpoint, model id as run.]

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
4. Cost: Groq free tier, $0 USD out of pocket for these runs;
   [token totals per question + what they would cost at paid rates,
   placeholder - state the pricing basis explicitly, no invented prices]

## Fixes (v2)

Errors surface on the tool span with retry/backoff; unread sources are
flagged with reasons and never cited; main-text extraction + URL cache
(cache hits are spans); bounded-concurrency parallel fetch; synthesis is
skipped entirely when no source could be read.
[v2 trace + before/after table placeholder]

## What I'd Do Next

[placeholder after real runs]

---

## 中文对照要点（报批用，不进帖；成稿时逐段全文对照）

- 标题：《BriefScout：那个曾经引用没读过的网页的研究 agent——以及抓到它的 traces》
- What I Built（建了什么）：开放网络研究 agent，规划查询→搜索→抓页→逐源摘要→合成带引用简报；手写 loop 无框架；与邮箱/依赖类 agent 的领域差异在首段写明（开放网络源会 403/超时/满是样板文字，故障发生在模型调用之间）。demo 与仓库链接待填。
- Architecture（架构）：span 树图待填；模型 Groq 免费档，模型名按实跑写。
- How I Traced It（怎么埋点）：Sentry SDK 3.x 手工 span（invoke_agent 父 span、gen_ai.chat 带步骤身份与 token 用量、execute_tool 工具 span、conversation id 换 Conversations 回放）；消息内容只记自有测试问题。trace 截图待填（清单 REGISTRATION-PREP.md 第五节 S1–S3、S6）。
- What the Traces Showed（trace 暴露的问题）：①抓取静默失败（v1 吞错、span 假 ok、简报说不清源为何缺失）②token 浪费（样板文字进摘要、重复抓取）③串行抓取延迟 ④成本（免费档 $0 USD，token 总量与付费折算口径待真数字，不编价格）。全部数字待真跑，mock 数字绝不进帖。
- Fixes v2（修法）：错误上工具 span+重试退避；未读源标原因永不引用；正文抽取+URL 缓存（缓存命中也是 span）；有界并行抓取；无已读源跳过合成防编造。前后对照表待填。
- What I'd Do Next（下一步）：真跑后写。
- 报批流程：成稿英文全文 + 逐段中文对照 → 号主批准 → 才发 DEV（标签 #sentrychallenge，官方模板栏目发帖时逐项对齐）。
