# DEV 帖定版（结构定版、真数字待填，2026-12-24 外部实活4）

> **定版口径**：英文正文+中文对照结构已定版，只剩真数字/截图占位
> （编号 #1–#10，见文末销账清单）。填数唯一来源：`run_real.py` 一键
> 真跑产出的 `evidence/real-runs/SUMMARY.md` +
> `evidence/real-runs/DEV-PLACEHOLDERS.md` + Sentry UI 截图 S1–S5；
> 占位未清零（发布前 grep「待真跑」须为 0）禁发。key 到位后一条命令：
> `.venv/bin/python run_real.py`（验收 1 跑→v1×8→v2×8，断点续跑；
> 亲测 `--dry-run` 通过，证据 evidence/one-command-real-run-20261224.md）。
> 本版取代 DEV-POST-DRAFT-FULL-20261224.md / DEV-POST-DRAFT.md 报批。

> **内部状态（发布前删，勿进帖）**：DEV Sentry Agent Tracing Challenge，
> $3,000.00 USD（3 名 × $1,000.00 USD），官方截 2026-12-28 15:59 CST，
> 内部死线 2026-12-26。已证：sentry-sdk 3.1.0，两发事件送达真 Sentry 项目，
> 第二发 ingest HTTP 200（trace 874d7c2a8ab34ea194a7ec9d20d6c2d2），
> span 形状 invoke_agent > gen_ai.chat 通（evidence/real-trace-20261224.md）。
> **诚实标注：那两发用的是本地 mock 模型**（span 带
> `briefscout.mock_llm=true`，usage 为字符估算），只证送达与形状，
> **不证真模型 usage，帖内不得引用其任何数字**。
> **真模型待补**：尚无模型 key（Groq 主路/Gemini/OpenRouter 备路已接好，
> evidence/real-model-channel-20261224.md）；key 到位后 1 题验收
> （真 usage 落 span + Sentry UI 回读截图）→ 8 题 × v1/v2 共 16 跑 →
> 把下文所有 `[待真跑填：…]` 占位换成真数字/截图 → 英文成稿+中文对照
> 报号主批准 → 过 gate/盲审/放行令牌才许发。未提交、未花钱。
> 标签 #sentrychallenge（官方模板标签发布时逐项对齐）。

---

# Part 1 — English draft (publishable text; placeholders must be filled from real runs)

## Title

BriefScout: the research agent that used to cite pages it never read — and the traces that caught it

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
excluded from the source list (both versions share this, and the
summary-notes design below). If no source could be read, synthesis is
skipped entirely rather than letting the model write a brief from nothing.

Repo: https://github.com/PandiChang/briefscout
[Demo link/video: none yet — no demo link is available at draft time; the repo and the Sentry screenshots below are the evidence. / demo链接/视频：暂无，如实标注，不编造。]

## Architecture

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
the probe call. Self-paid amount: $0.00 USD.

## How I Traced It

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

[S1 — Sentry trace waterfall, invoke_agent briefscout-research root span (trace 34a04f8f0d43…), archived at evidence/screenshots/S1-sentry-ui.pdf; upload as image on publish]
[S2 — gen_ai.chat span detail (upstage/solar-mini-4-5-free, real provider usage), evidence/screenshots/S2-sentry-ui.pdf]
[S3 — AI spans / conversation view, evidence/screenshots/S3-sentry-ui.pdf; S4 — same conversation view scrolled, evidence/screenshots/S4-sentry-ui.pdf (note: S4 is not a separate v1-failure capture; v1 failure counts are in the table above)]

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
once. [S5 — expanded trace view, evidence/screenshots/S5-sentry-ui.pdf]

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

## Fixes in v2

Three changes are v2-only; the shared design principles (summary notes
carried forward instead of raw pages, and skipping synthesis when no
source could be read) are in both versions and are not part of the
before/after claim.

- Fetch errors surface on the tool span with their reason, with bounded
  retry and backoff; a source that still fails is marked unread *with its
  reason* in the brief and excluded from the source list.
- Main-text extraction instead of tag-stripping. v2 also has an
  in-process URL cache (cache hits are spans too), but it only helps
  repeated questions inside one process: each comparison run below was a
  fresh process, so the cache contributed nothing to the token or
  latency numbers in this post — I am not claiming a hit rate here.
- Bounded-concurrency parallel fetch instead of serial fetching.

[S5 expanded trace (evidence/screenshots/S5-sentry-ui.pdf); before/after numbers in the table above — v1 165,963 tokens/452.0s vs v2 156,610 tokens/312.1s]

## What I'd Do Next

Three things the traces argue for next. First, a per-source token
budget on summarize: input tokens dominate (about 83% of the
total), and a few long pages drive most of it, so truncating by
relevance instead of a flat 12,000-character cap is the biggest
lever left. Second, search quality: 10 of 48 search calls errored
across the two versions, and the fallback path deserves its own
span-level alert instead of being visible only in hindsight. Third,
repeat runs per question — single-run token differences of ±30%
between versions on the same question are mostly live-web variance,
and I would rather average three runs than argue from one.

---

# Part 2 — 中文对照（报批用，不发布；与英文逐段对应）

## 标题

《BriefScout：那个曾经引用没读过的网页的研究 agent——以及抓到它的 traces》

## 建了什么（What I Built）

BriefScout 是一个小型网络研究 agent。给它一个问题，它规划搜索查询、
搜网、抓取页面、逐源摘要，最后合成一份带来源列表的简短简报。

选研究场景是故意的。在开放网络上工作的 agent，会在邮箱类、依赖类
agent 永远碰不到的地方失败：来源返回 403、超时，或者页面大半是导航
和样板文字。大部分成本——和大部分故障——都发生在模型调用*之间*，
而这正是 tracing（链路追踪）的用武之地。

整个设计挂在一条规矩上：一条结论只配得上真正读过的页面。未读来源
会标明原因、排除在来源清单外（两版共用此设计与下文摘要笔记设计）。
如果没有任何来源读成功，就整段跳过合成，不让模型凭空写简报。

仓库：https://github.com/PandiChang/briefscout
[Demo link/video: none yet — no demo link is available at draft time; the repo and the Sentry screenshots below are the evidence. / demo链接/视频：暂无，如实标注，不编造。]

## 架构（Architecture）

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

## 怎么埋点（How I Traced It）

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

[S1 — Sentry trace waterfall, invoke_agent briefscout-research root span (trace 34a04f8f0d43…), archived at evidence/screenshots/S1-sentry-ui.pdf; upload as image on publish]
[S2 — gen_ai.chat span detail (upstage/solar-mini-4-5-free, real provider usage), evidence/screenshots/S2-sentry-ui.pdf]
[S3 — AI spans / conversation view, evidence/screenshots/S3-sentry-ui.pdf; S4 — same conversation view scrolled, evidence/screenshots/S4-sentry-ui.pdf (note: S4 is not a separate v1-failure capture; v1 failure counts are in the table above)]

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

## v2 的修法（Fixes in v2）

三条是 v2 独占；共用设计原则（向前传递摘要笔记而非原始页面、
无源读成功时跳过合成）两版都有，不算前后对照宣称。

- 抓取错误带原因上工具 span，有界重试+退避；仍失败的来源在简报里
  标「未读+原因」、排除在来源清单外。
- 正文抽取代替去标签。v2 另有进程内 URL 缓存（命中也是 span），
  但只帮同一进程内重复提问：下文每跑都是新进程，缓存对本文
  token/时长数字贡献为零——本文不宣称命中率。
- 有界并发并行抓取代替串行。

[S5 expanded trace (evidence/screenshots/S5-sentry-ui.pdf); before/after numbers in the table above — v1 165,963 tokens/452.0s vs v2 156,610 tokens/312.1s]

## 下一步（What I'd Do Next）

trace 指向三件事。其一，给摘要设单源 token 预算：输入 token
占总量约 83%，少数长页面占大头，按相关性截断比 12,000 字一刀
切杠杆更大。其二，搜索质量：两版 48 次搜索调用里 10 次报错，
兜底路径值得 span 级告警，而不是事后才看见。其三，每题重复
跑：同题两版单跑 token 差 ±30% 多半是活网方差，宁可三跑取
平均，也不拿一跑论证。

---

## 真数字缺口清单（成稿前逐项销账，缺一禁发；批1192更新）

唯一外部卡点：免费模型 key 到位 → 验收 1 跑（真 usage 落 span +
Sentry UI 回读）→ 8 题 × v1/v2 共 16 跑（缩题则如实改题数）。
无 key 以下全空转，内部死线 2026-12-26、官方截 2026-12-28 15:59 CST。

1. demo 链接/视频（形式/时长/中文旁白+英文字幕/存放处未定版）
2. 实跑服务商+模型名+免费档口径（按实跑；$0.00 USD 断言复核后保留）
3. Sentry 截图（帖内必需 5 图统一编号：S1 trace 全景 / S2 chat span
   真 usage / S3 Conversations / S4 v1 失败 / S5 v2 对照；批1181
   S1–S5 为准，REGISTRATION-PREP S1–S10 旧编号作废，简报成品图
   可选补 S6；逐张查 DSN/key/邮箱/组织 slug 不入镜）
4. 题集规模+跑批日期/顺序（v1 先 v2 后；活网方差/单跑披露已入正文）
5. v1 fetch 失败次数/占比/实测构成+截图（403 只写实测；无失败样本
   则 Traces 1 整段改写，不造图）
6. v1/v2 token 对照表（只引服务商 usage；差幅按实数，缓存贡献为零
   已如实写、不宣称命中率）
7. v1/v2 时长对照（注明含 429 退避、v2 模型并发上限 2）
8. 每题 token 总量（+付费折算口径，如写，附定价依据与日期）
9. v2 trace 截图+before/after 表（失败可见性/token/时长）
10. What I'd Do Next 正文（基于真 trace，不照抄占位示例方向）
11. 成稿层：DEV frontmatter（title/tags 含 #sentrychallenge/cover）
    对官方模板逐项搬运+核 AI 披露栏目（模板原文未直读，发布前核）；
    占位换英文 TODO(real-run) 后发布前 grep「待真跑|TODO」双清零；
    推仓同步 README 状态（远端落后本地，评委对账面）；骨架版
    DEV-POST-DRAFT.md 已被本 FULL 取代，勿拿错版报批。

复检状态：批1192路1已修批1191 P0 四处口径（缓存/v2 独占/隐私/
identical inputs）+附带项（never cited 弱化、空源表述、429 bounded、
sdk 3.1.0、备路与 $0.00 USD 预写删除、「一條」改「一条」），中英
同步；数字占位 10 项全标「待真跑」、mock 数字零引用。整件未完美：
真数字/截图/demo 全缺，盲审未跑（无真数字不评）、gate 未过、
令牌 0，禁发帖禁提交；真跑填数后走复检轮+盲审（M 底线≥75）+
gate exit0+放行令牌+号主批准才许发。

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
