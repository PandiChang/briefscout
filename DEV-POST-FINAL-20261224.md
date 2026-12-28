# DEV 帖定版（真数字已填，2026-12-25）

> **内部状态（发布前删，勿进帖）**：DEV Sentry Agent Tracing Challenge，
> $3,000.00 USD（3 名 × $1,000.00 USD），官方截 2026-12-28 15:59 CST，
> 内部死线 2026-12-26。真模型 16/16 已完成（Kilo 免费档
> upstage/solar-mini-4-5-free，自付 $0.00 USD）：v1 165,963 tokens/
> 452.0s，v2 156,610 tokens/312.1s（约快31%、token少6%，逐跑usage
> JSON在 evidence/real-runs/ 可复算）。Sentry UI截图S1-S5在
> evidence/screenshots/，demo录屏36秒 evidence/demo/briefscout-demo.mp4。
> 正文占位已清零。未发帖未提交；须盲审M≥75+gate exit0+放行令牌+
> 号主批准才许发。官方模板已直读（2026-12-25）：frontmatter
> title/published/tags: devchallenge, sentrychallenge；节序 What I Built/
> Demo/Code/How I Traced My Agent with Sentry/What the Traces Showed/
> Traces and Screenshots/Bonus，正文已按此重排。盲审67/100差M底线75。
---

# Part 1 — English draft (publishable text; placeholders must be filled from real runs)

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

---

# Part 2 — 中文对照（报批用，不发布；与英文逐段对应）

## 标题

《BriefScout：120 个来源读到、10 个没读到、0 个冒充已读——17 次真跑追踪一个研究 agent》

## 建了什么（What I Built）

BriefScout 是一个小型网络研究 agent。给它一个问题，它规划搜索查询、
搜网、抓取页面、逐源摘要，最后合成一份带来源列表的简短简报。

选研究场景是故意的。在开放网络上工作的 agent，会在邮箱类、依赖类
agent 永远碰不到的地方失败：来源返回 403、超时，或者页面大半是导航
和样板文字。大部分成本——和大部分故障——都发生在模型调用*之间*，
而这正是 tracing（链路追踪）的用武之地。

整个设计挂在一条规矩上：一条结论只配得上真正读过的页面。未读来源
绝不作为引用来源——单独列为未读并标明原因（两版共用此设计与下文摘要笔记设计）。
如果没有任何来源读成功，就整段跳过合成，不让模型凭空写简报。

### 一份真简报（节选，中文对照说明）

英文版内嵌 v2 跑「What is new in SQLite 3.47?」简报节选（7/7 来源
读成功，全文在逐跑 JSON）。17 跑引用完整性由仓内 `audit_briefs.py`
机械核查（报告 evidence/brief-citation-audit.md）：17/17 产出简报，
120 源读成功、10 源未读；无未读源被当已读引用，10 个未读源在
Sources 节全部标注「could not be read」及原因。这是引用核查、不是
质量打分：简报质量未经人工评级，结论级准确性未测。

仓库：https://github.com/PandiChang/briefscout

## Demo（演示）

[36秒 mock 搜索/抓取 demo 录屏（无声字幕）](https://github.com/PandiChang/briefscout/blob/main/evidence/demo/briefscout-demo.mp4)——披露：录屏里的搜索与抓取是 mock（`example.org/mock/*` 页面）；其日志里的模型调用是真免费档 kilo 调用（录制早于 `--demo` 强制全离线 mock 模型），所以它产出的简报答不了问题、来源列的也是这些 mock 页；它只展示管线与 span 形状，不代表真网研究。真网证据是下文 16 跑对照与验收跑。运行日志见仓内 evidence/demo/demo-run-20261225.txt。观看与离线冒烟（`python3 main.py --demo`）均无需登录。

## Code（代码）

https://github.com/PandiChang/briefscout（MIT）。逐跑原始JSON（含服务商usage）：仓内 evidence/real-runs/。

### 架构（Architecture）

手写 agent loop，不用 agent 框架，所以每个 span（追踪片段）都是
有意为之：

```
问题
  -> plan_queries（规划查询，模型调用）
  -> web_search（搜网，工具）
  -> fetch_page × N（抓页，工具；v1 串行，v2 有界并行）
  -> summarize_page × N（逐源摘要，模型调用）
  -> synthesize（合成带引用的简报，模型调用）
```

模型客户端用普通 HTTP 说 OpenAI 兼容的 chat 接口，所以服务商靠
环境变量切换。下文跑次用 Kilo AI Gateway 匿名免费档（无账号、无 API key），
固定模型 `upstage/solar-mini-4-5-free`；所有 usage 数字都是服务商
回传的 `usage` 原值，探针调用服务商报 `cost: 0`。自付 $0.00 USD。

## 怎么用 Sentry 追踪（How I Traced My Agent with Sentry）

用 sentry-sdk 3.1.0 手工埋点，遵循 Sentry 官方 gen_ai 约定：

- `invoke_agent briefscout-research`（`gen_ai.invoke_agent`）作一次
  研究任务的父 span；
- 每次模型调用一个 `chat {model}` span（`gen_ai.chat`），带
  `briefscout.step` 步骤标签（规划/摘要/合成）、服务商、请求与响应
  模型名、从服务商响应里读的 token 用量、结束原因；
- 搜索与抓取各有 `execute_tool {tool}` 工具 span
  （`gen_ai.execute_tool`）；
- 每个任务一个 `gen_ai.conversation.id`，能在 Conversations
  （对话回放）视图里重放整跑。

我故意不用 Sentry 的 OpenAI 自动集成：客户端是标准库 HTTP，
自动埋点会让模型 span 双计，还会丢掉让 trace 可读的步骤身份。

埋点本身有两个诚实选择。其一，消息记录默认关：查询词、完整来源
URL 和工具参数只留在本地（Sentry 只拿到域名和长度）；下文投稿跑
为能在 Conversations 回放而显式打开记录，那些跑次只用我自己的
测试问题和公开 URL，记录的只有这些内容。其二，免费档限流不藏着：
撞 429 就在 chat span 内部按有界的 `Retry-After` 退避等（无此头
不盲重试），限流在 trace 里如实显示为耗时，而不是静默丢掉一个来源。


## trace 暴露的问题（What the Traces Showed）

我把 naive 版 v1 和修复版 v2 放在同一个开关后面，在同一套固定
题集上每题每版各跑一遍，所以下面每条都是同题的前后对照——不是
相同活网输入：搜索结果、被抓页面和限流等待都随时间变，两版同一天背靠背跑，单跑差异只是指示性、无统计显著性。墙钟
时长含 429 退避，v2 模型并发上限 2 也影响其延迟。
具体：8 道固定题、每题每版各 1 跑（共 16 跑），2026-12-25
跑，v1 先 v2 后，另有 1 跑验收。v1 共 71 次模型调用，v2 共 74 次。

**1. 工具静默失败。** v1 的 `fetch_page` 吞掉 HTTP 错误、返回空
文本。在 trace 里那看起来像一个又快又成功的工具 span；在简报里，
该来源只标为空、没有原因——被拦、超时、真空页面长得一模一样。
本批 v1 有 5/60 次抓取无文本抽出（8%），全部只记「no text
extracted」、trace 说不出原因。同类失败在 v2 是 5/63，每次都带
原因上 span：HTTP 403 四次、HTTP 429 一次。[S5展开trace图 evidence/screenshots/S5-sentry-ui.pdf]

**2. token 浪费。** v1 把粗暴去标签的页面文本——导航、页脚、
样板文字全在内——喂进每一次摘要调用（两版单页都封顶 12,000 字，
差幅来自抽取噪音、不是无界页面）。chat span 让每个来源的成本
变得可见。总量 v1 165,963 token（入 138,323/出 27,640），v2 156,610
（入 129,121/出 27,489），约少 6%，且不均匀：Q1/Q2/Q6 v2 反而
更多，因为它读到的来源更多（58/63 对 v1 的 55/60）。抽取噪音
真实存在，但小于「哪些来源恰好加载成功」的方差；是 span 让我
能诚实说这句，而不是宣称干净获胜。每题对照表见英文版。

**3. 串行抓取延迟。** v1 一页一页抓，总时长是每个慢来源的
叠加。总墙钟 v1 452.0 秒降到 v2 312.1 秒，约快 31%，八题里七题 v2
更快（Q2 打平：47.0 对 47.3 秒）。并行抓取是主要杠杆；每题
数字见英文版表格。

**4. 成本。**全部 17 跑（验收+16 对照）都在匿名免费档：154 次
模型调用、共 341,867 token，自付 $0.00 USD。按付费价算，每题
总量就是预算线——这里单题烧 12k-28k token，大头是抓页后的
摘要调用。

### 怎么修的（How I fixed it）

三条是 v2 独占；共用设计原则（向前传递摘要笔记而非原始页面、
无源读成功时跳过合成）两版都有，不算前后对照宣称。

- 抓取错误带原因上工具 span，有界重试+退避；仍失败的来源在简报里
  标「未读+原因」、绝不作为引用来源。
- 正文抽取代替去标签。v2 另有进程内 URL 缓存（命中也是 span），
  但只帮同一进程内重复提问：下文每跑都是新进程，缓存对本文
  token/时长数字贡献为零——本文不宣称命中率。
- 有界并发并行抓取代替串行。


## Traces 与截图（Traces and Screenshots）

验收trace 34a04f8f0d43…：根span invoke_agent、43.05秒、39 spans、0 issues；9次chat、19,294 token、来源读7/7。S1瀑布图、S5展开图与S3 Agent Activity 记录见英文版内嵌图。Sentry 项目为私有、无公开 trace 链接，S1-S5 全套 PNG+PDF 在仓内 evidence/screenshots/。读图两注：web_search span 时长含 ddgs→DuckDuckGo Lite 兜底等待、长于只算网络段的 http.client 子 span；v2 并行 fetch_page span 在 UI 里嵌套不齐是线程池 context 传播不完美，外观问题，引用数字以逐跑 JSON span 记录为准。

## Bonus（加分项）

引用完整性打头（审计能实证的主张：17 跑真跑、120 读、10 未读、0 未读冒充已读）；Conversations回放、坏工具调用（v1静默失败5/60无原因 vs v2 5/63带原因）、浪费token（观测到的 v1→v2 token 差约6%、在活网方差内，非干净因果节省；输入占约83%），详见英文版。

### 下一步（What I'd do next）

trace 指向三件事。其一，给摘要设单源 token 预算：输入 token
占总量约 83%，少数长页面占大头，按相关性截断比 12,000 字一刀
切杠杆更大。其二，搜索质量：两版 16 跑对照共 44 次搜索调用里 10 次报错（v1 6/22、v2 4/22，约 23%），
DuckDuckGo Lite 兜底让这些跑活了下来、但没人核兜底结果质量是否一样好，
兜底路径值得 span 级告警，而不是事后才看见。其三，每题重复
跑：同题两版单跑 token 差 ±30% 多半是活网方差，宁可三跑取
平均，也不拿一跑论证。

---

## 真数字缺口清单（成稿前逐项销账，缺一禁发；批1192更新）

唯一外部卡点：免费模型 key 到位 → 验收 1 跑（真 usage 落 span +
Sentry UI 回读）→ 8 题 × v1/v2 共 16 跑（缩题则如实改题数）。
无 key 以下全空转，内部死线 2026-12-26、官方截 2026-12-28 15:59 CST。

销账（2026-12-25）：1 demo录屏已入仓 evidence/demo/；2 服务商/模型已填；3 截图S1-S5已归档；4-10 真数字已填；11 frontmatter/官方模板/AI披露发布前核（未发帖）。

复检状态：盲审67/100差M底线75（2026-12-25换人盲审，今日一轮已用）；P0/P1修复中，gate未过、令牌0，禁发帖禁提交。

## 占位编号→填数来源（2026-12-24 定版补，发布前随内部状态一并删）

| # | 占位 | 唯一填数来源 |
|---|---|---|
| 1 | demo 链接/视频 | 真跑后录屏存放处 |
| 2 | 服务商+模型+免费档 | evidence/real-runs/DEV-PLACEHOLDERS.md #2 |
| 3 | 截图 S1–S3 | Sentry UI（conversation_id 在 accept/v2 run JSON） |
| 4 | 题集/日期/顺序 | run JSON started_utc + SUMMARY.md |
| 5 | v1 fetch 失败+S4 | SUMMARY.md fetch 列 + Sentry UI |
| 6 | token 对照表 | SUMMARY.md tokens 列（服务商 usage） |
| 7 | 时长对照 | SUMMARY.md wall s 列（含 429 退避口径） |
| 8 | 每题 token/成本 | SUMMARY.md + 服务商控制台复核自付额 |
| 9 | S5+before/after | Sentry UI + SUMMARY.md |
| 10 | What I'd Do Next | 真 trace 后撰写（中英同步） |
