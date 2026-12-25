# BriefScout DEV 帖草稿终检（批1191路4，2026-12-24）

> 范围：`DEV-POST-DRAFT-FULL-20261224.md`（主检，英文 Part 1 + 中文对照
> Part 2 + 占位清单）对 `DEV-POST-DRAFT.md`（骨架版）、`README.md`、
> `evidence/real-trace-20261224.md`、`evidence/real-model-channel-20261224.md`、
> `evidence/real-run-prep-batch1181.md`、`REGISTRATION-PREP.md` 第四/五节、
> 及代码 `briefscout/agent.py` / `tools.py` / `llm.py` / `tracing.py` 逐节对账。
> 赛：DEV Sentry Agent Tracing Challenge，$3,000.00 USD（3×$1,000.00 USD），
> 官方截 2026-12-28 15:59 CST，内部死线 2026-12-26。
> 本轮只终检落盘：**未发布、未花钱、未改草稿正文**。整件完美 0、gate 未过、
> 令牌 0、禁交不变；唯一外部卡点仍是免费模型 key（`.env` 仅 `SENTRY_DSN`
> 一键，本轮只查键名未读值）。

## 结论先行

草稿骨架与诚实标注大方向合格：可发布英文部分**零 mock 数字**、占位全标
「待真跑」、中英逐段对应。但终检抓到 **4 处与代码/跑批协议矛盾的叙事宣称**
（缓存、v2 独占修法、隐私、identical inputs），真跑填数前必须先改口径，
否则填上真数字也仍是假叙事；另有占位清单与截图清单对不齐、仓内版本落后
本地、DEV frontmatter 缺位等缺口。缺口清单见 §4，按 P0/P1/P2 排。

## 1. 数字与占位核查

### 1.1 可发布英文部分（Part 1）现存数字：全部有据或属通用事实

| 数字 | 位置 | 核实 |
|---|---|---|
| 403（×2） | What I Built / Traces 1 | 通用 HTTP 状态举例，非实测计数；但 Traces 1 语境易被读成「实测撞过 403」，真跑后须与占位 5 的实测失败构成对齐，没撞过就改举例 |
| 429 | How I Traced It | 代码实有：`llm.py` 429 按 `Retry-After` 退避、≤3 次、单次封顶 120s、无 `Retry-After` 不盲重试。草稿「a 429 is waited out via Retry-After」略去了「无头不重试/有上限」，可接受但建议补 bounded 一词与代码一致 |
| $0.00 USD（×2） | Architecture / Traces 4 | **预写结论**：真跑未发生，靠免费档预期。真跑后须按实跑服务商复核（若切备路仍免费则成立）；发布前是断言不是证据，占位 8 只管 token 总量、没管这句的复核，销账时须一并勾 |
| sentry-sdk 3.x | How I Traced It | 与实装 3.1.0（evidence/real-trace）一致；成稿建议写实装版本 3.1.0 更可核 |
| 仓库链接 | What I Built | `github.com/PandiChang/briefscout` 实链；但远端 HEAD `dc6e3fa` 落后本地（见 §4 P1-3），链接本身没问题、指向内容过期 |

**mock 数字零泄漏确认**：mock usage 13/30/43、trace
`874d7c2a8ab34ea194a7ec9d20d6c2d2`、conversation id 只出现在草稿头部
「内部状态（发布前删）」与骨架版内部段，Part 1/Part 2 正文零引用；
`briefscout.mock_llm=true` 标注在头部明示。✅

### 1.2 占位清点：12 个占位块 = 清单 10 项，英中镜像齐

Part 1 共 12 处 `[待真跑填/后写：…]`（demo、模型名、截图×3、题集规模、
v1 失败、token 表、时长、成本 token、v2 截图+对照表、Next 正文），
与文末占位清单 10 项对应（截图×3 合并为第 3 项）；Part 2 中文同位置
12 处镜像，无漏译占位。✅ 但：

- **占位是中文**，混在可发布英文里——防误发是好事，但成稿搬运 DEV 时
  若漏删一处即中英混排发布；建议成稿阶段换英文 `TODO(real-run):` 并
  发布前 grep `待真跑|TODO` 双清零。
- **占位清单与截图清单编号对不齐**：草稿实际需要图 5 张（trace 全景、
  chat 详情、Conversations、v1 失败、v2 对照），批1181 准备件 S1–S5
  与之对应；但 `REGISTRATION-PREP.md` 第五节是 S1–S10（含 Agents 列表、
  v1/v2 聚合、简报成品、cache hit、demo 封面），骨架版中文要点引
  「S1–S3、S6」。三套编号并存，真跑截图时易漏拍/错位。须在真跑前
  定一套为准（建议批1181 S1–S5 为帖内必需，REGISTRATION 的 S8 简报
  成品图值得补进帖、S9 cache 图见 P0-1 不成立）。
- **demo 占位无落点计划**：占位 1 只写「链接/视频」，官方要求 demo
  视频或可用链接（REGISTRATION 第四节），仓库链接是否够格未核；
  录屏（实跑+Sentry 走 trace）只在批1181 §5 一句带过，无时长/工具/
  旁白口径（号主只录中文旁白、英文帖配英文字幕的既有口径未写进本件）。

## 2. 诚实标注核查（抓到 4 处宣称与实现/协议矛盾）

### P0-1 缓存叙事在现行跑批协议下不成立

草稿 Traces 2「re-fetched duplicate URLs across runs」、Fixes「URL cache
— cache hits are spans too, so the hit rate is visible」。代码实情：
缓存是**进程内 dict**（`agent.py` `_cache`，上限 64），且单跑内搜索
结果已按 `_url_key` 去重（`seen` 集）后才抓取；批1181 协议又是
**每跑新进程清缓存**。三者叠加 = 计划中的 16 跑里 cache hit 必然为 0，
v2 跨跑同样重抓，缓存对 token/时长对照贡献为零。照现稿发布，
「hit rate visible」会被自己的 trace 证伪（全是 miss）。
修法二选一：①改叙事——缓存降为「同进程多题时生效、本次对照未触发」
如实写，token 差只归因正文抽取；②加一跑同进程二问演示专门拍
cache hit（REGISTRATION S9 原意），并在帖内明示该图非 16 跑对照内。
推荐①为主、②有余力再加。

### P0-2 Fixes 两条不是 v2 独占，v1 同样具备

Fixes 清单后两条「summary notes carried forward instead of raw pages」
「no source read → synthesis skipped」：`agent.py` 两版共用同一合成路径
（逐页摘要→notes→合成、无已读源跳过合成），v1 亦然（RECHECK 2026-12-12
已记此口径问题，草稿仍未改）。列为 v2 修法属误导对照。修法：移入
What I Built 作设计原则，或明示「both versions share…; v2 changes are
the first three」。同理 Traces 2 的 token 差只能来自抽取噪音
（且两版单页都封顶 `MAX_CHARS_PER_PAGE=12000`，差幅可能远小于叙事
预期，真跑后按实数写、不预设「wasted」量级）。

### P0-3 隐私宣称与投稿跑配置矛盾

草稿 How I Traced It「queries and full source URLs stay local — Sentry
gets host and lengths」。代码实情：`tracing.py` `_PRIVATE_KEYS` 仅在
`BRIEFSCOUT_RECORD_MESSAGES` 未开时扣留 `query`/`source.url`/tool
arguments；批1181 协议投稿跑**开** `RECORD_MESSAGES=1`（换
Conversations 回放），届时查询词、完整 URL、消息内容都进 Sentry。
现稿这句在投稿跑配置下为假。修法：改成默认关、投稿跑为回放显式开、
内容仅自有测试题+公开 URL 的如实口径（中英同步）。

### P0-4 「identical inputs」过强

Traces 开头「before/after on identical inputs」。实情：同题集、同模型
（计划），但搜索结果、被抓页面、站点响应、限流等待都随时间变，且
v1/v2 分两天跑（Groq 100 RPD 排期）、每题每版仅 1 跑无重复。
「identical」会被评委挑。修法：改「same fixed question set, one run
each」并在方法句里披露跑批日期、顺序（v1 先/v2 后）、活网方差与
单跑无统计显著性；token/时长表加注 429 等待含在时长内（草稿已有
限流叙事，表注须呼应）、模型并发上限 Semaphore(2) 影响 v2 墙钟
亦应一句披露，否则延迟对照口径不全。

### 其余诚实面（合格/小修）

- 「source was simply missing, with no way to say why」（Traces 1）
  略过强：v1 失败源在简报 Sources 里标 `empty / no text extracted`
  （`agent.py` 空文本分支、brief 渲染「could not be read」），缺的是
  **失败原因区分**（403/超时/空页同貌）与 trace 可见性，不是整源消失。
  建议改「listed as empty with no reason」与实现对齐，叙事不减分。
- 「never cited」是 prompt 指令+来源清单分离，**无机械后检**：合成
  notes 含 `[UNREAD: …]` 行与 URL，模型理论上可违令引用。草稿
  What I Built「never cited」建议弱化为「flagged unread and excluded
  from the source list」或真跑后逐份简报人工核引用再保留强宣称。
- 「all free tiers」列 Groq/Gemini/OpenRouter 三家：证据文件核过免费
  口径，但帖内只应写实跑那家；备路罗列易显拼凑，成稿按实跑删减。
- 全稿过去时（「ran both」「What the Traces Showed」）是成稿时态，
  头部已标草稿状态；真跑若缩题（4 题）/换服务商/无 fetch 失败样本，
  Traces 1/4 与题集句须整段改写，不能只填占位数字——销账时逐句
  复核时态与事实，批1181 §4 已有对应回退口径，执行时对表。
- AI 使用披露：草稿无一句；官方模板是否要求未在本轮核（无活浏览器），
  发帖时对模板逐项核，缺则补（见 P1-1）。

## 3. 中英对照核查

- 结构：标题、What I Built、Architecture、How I Traced It、Traces
  1–4、Fixes、Next 七节逐段对应，段数与占位位置一致；中文标题带
  英文节名括注，报批可读。✅
- 术语：span/trace/token/Conversations 保留英文+首现中文括注，
  口径统一；`briefscout.step` 三值中文译「规划/摘要/合成」与英文
  plan_queries/summarize_page/synthesize 对应。✅
- 小瑕疵：中文「一條规矩」繁体字混入（应「一条」）；Architecture
  图中文加了英文图没有的括注（规划查询/搜网/抓页）属有益增补、
  非不一致；Traces 1 中文「一个来源就这么不见了」与英文同过强，
  按 P0 附带项中英同改。
- 骨架版 `DEV-POST-DRAFT.md` 中文只有「对照要点」、非逐段，且口径
  落后 FULL（Architecture/成本仍写死 Groq、截图引 S1–S3/S6）：
  两稿并存易拿错版报批。建议真跑填数只动 FULL，骨架版头部加
  「已被 FULL 取代」注或归档（本轮未改，列缺口）。

## 4. 缺口清单（发布前销账，缺一禁发）

**P0（叙事/事实层，填数前先改口径）**
1. 缓存叙事二选一改写（§2 P0-1）；REGISTRATION S9 与之联动。
2. Fixes 后两条移出 v2 独占（P0-2）；Traces 2 token 差归因收窄至抽取。
3. 隐私句按 `RECORD_MESSAGES=1` 投稿配置改写（P0-3），中英同步。
4. 「identical inputs」降格+方法披露句（日期/顺序/单跑/活网方差/
   429 与模型并发对墙钟的影响）（P0-4）。
5. 10 项占位全填真数字/截图（既有清单）：demo、实跑服务商+模型、
   截图、题集规模、v1 失败构成、token 表、时长表、成本 token、
   v2 对照、Next 正文；填时连带复核 $0.00 USD 断言与 403 举例。
6. 唯一外部卡点：免费模型 key 到位→验收 1 跑（真 usage+UI 回读）
   →16 跑（批1181 协议），无 key 以上全空转；内部死线 12-26。

**P1（成稿/发布层）**
1. DEV frontmatter 缺位：FULL 可发布部分无 title/tags/cover 字段块，
   `#sentrychallenge` 只在内部头部；发帖时对官方模板逐项搬运+
   核 AI 披露/栏目名，模板原文未直读复核（REGISTRATION 第四节同注）。
2. 截图编号三套合一（草稿 5 图 / 批1181 S1–S5 / REGISTRATION
   S1–S10），定版后回填占位清单；简报成品图（旧 S8）建议补入。
3. 仓内版本落后：本地 `llm.py`/`README.md`/`DEV-POST-DRAFT.md`/
   `tests/` 等已改未推，FULL 草稿与多份 evidence 未入仓；README
   Status 仍写 47 测（实 51/51）与「Real Sentry traces…still require
   registered Sentry and Groq」（Sentry 已注册且 mock 事件 HTTP 200
   送达）。帖内仓链接指向旧版，评委对账会露；发布前推仓+README
   状态同步（推仓不在本轮授权内，只列缺口）。
4. demo 落点：视频/链接形式、录制口径（中文旁白+英文字幕）、
   时长与存放处定版，占位 1 才可销。
5. 骨架版标注被 FULL 取代，防双稿混用。
6. 发布前 grep 清零：`待真跑`、内部头部整段、trace/conversation id、
   DSN/key/邮箱/组织 slug（截图逐张查，批1181 §3 已列）。

**P2（ polish）**
1. 「一條」改「一条」；429 句补 bounded；sentry-sdk 写 3.1.0 实装版。
2. 「never cited」弱化或真跑后逐份核引用保留强宣称。
3. 备路服务商罗列按实跑删减；Next 占位里的示例方向真跑后勿照抄成结论。

## 复检（批1191本路）

- 第 1 遍（逐节对账）：FULL 英文七节逐段对代码/证据/协议核数字、
  占位、宣称；占位 12 块=10 项、mock 数字零泄漏确认；抓 P0-1~4。
- 第 2 遍（换角度：中英对照+双稿+仓面）：Part 2 逐段镜像核、骨架版
  与 FULL/README/截图编号三方对账；抓编号三套、仓落后、frontmatter
  缺位。两遍发现全列 §4，未改草稿正文（改口径属成稿动作，待真跑/
  父路派单）。
- 结论：草稿层「骨架合格、叙事四处须先改口径」；整件未完美，
  卡 key→真跑→填占位→改口径→中英成稿报批→gate/盲审/令牌。
  未发布、未花钱、未绑卡；key/DSN 值未进本文。
