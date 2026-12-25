# BriefScout 真跑准备（2026-12-24，批1181路4）

> 状态：**准备件，非真跑证据。** 本文件不含任何真模型数字；所有 token/
> 时长/失败率均为「待真跑填」，mock 数字（trace 874d7c2a…，usage 13/30/43
> 字符估算）只证 Sentry 送达，**禁引用进 DEV 帖**。
> 赛：DEV Sentry Agent Tracing Challenge，$3,000.00 USD（3×$1,000.00 USD），
> 官方截 2026-12-28 15:59 CST，内部死线 2026-12-26。
> 仓 github.com/PandiChang/briefscout。未发帖、未花钱、未绑卡；
> 整件完美 0、gate 未过、令牌 0，禁交不变。

## 0. 现状核实（本批实查，2026-12-24）

- `.env` 仅 `SENTRY_DSN` 一键（600 权限、gitignored，只查键名未读值）；
  **无模型 key**——唯一缺口，登录卡挂起中（父路/号主浏览器活）。
- 三通道已接：`BRIEFSCOUT_PROVIDER=groq|gemini|openrouter` 预设 +
  `BRIEFSCOUT_API_KEY`（兼容旧名 `GROQ_API_KEY`）+ 429 按 `Retry-After`
  退避（≤3 次、单次封顶 120s，等待留在 chat span 内）+ usage 异名字段
  （`prompt/completion_tokens` 与 `input/output_tokens`）与 content 列表
  形态兼容（`briefscout/llm.py`，证据 evidence/real-model-channel-20261224.md）。
- 本批复跑：`python3 -m unittest discover -s tests` → **51/51 OK**。
- `.venv` 在位（sentry-sdk 3.1.0 已装，evidence/real-trace-20261224.md）；
  真跑一律用 `.venv/bin/python`，系统 python 无 SDK 会静默降级本地 span。
- 题集固定 8 题（samples/questions.txt，v1/v2 同集同模型）；
  DEV 草稿 DEV-POST-DRAFT-FULL-20261224.md 真数字占位 10 项全空。

## 1. key 到位后一键跑通（照抄执行，key 不进聊天/留言板/git）

前置：父路在 Groq console 建 key 后**直接填本地 `.env`**，只加两行
（值不经聊天转述；Gemini/OpenRouter 同理只改这两行）：

```
BRIEFSCOUT_PROVIDER=groq
BRIEFSCOUT_API_KEY=<父路直接填，本文不写值>
BRIEFSCOUT_RECORD_MESSAGES=1
```

`RECORD_MESSAGES=1` 只对自有测试题开（Conversations 回放要消息内容）；
跑完 16 跑后删掉该行。填完核对（只看键名与长度，不打印值）：

```bash
cd ~/workspace/bounty/dev-sentry-briefscout
sed 's/=.*/=<set>/' .env          # 应见 SENTRY_DSN/BRIEFSCOUT_PROVIDER/BRIEFSCOUT_API_KEY/RECORD_MESSAGES 四键
.venv/bin/python -m unittest discover -s tests   # 51/51 才继续
```

### 1.1 验收 1 跑（闸：不过不跑批）

用题集第 2 题（与 Sentry 主题相关、且不计入 16 跑对照，避免复用计数）：

```bash
mkdir -p evidence/real-runs
time .venv/bin/python main.py --version v2 --show-spans \
  "How does Sentry Agent Tracing record token usage for LLM calls?" \
  > evidence/real-runs/accept-v2.out 2> evidence/real-runs/accept-v2.err
echo "exit=$?"
```

验收四条件（缺一停跑批，先查因）：

1. stderr **无** `[mock mode…]`、无 `[tracing local only…]` 两行警告；
2. span log 中每个 `gen_ai.chat` span 带非空
   `gen_ai.usage.input_tokens/output_tokens/total_tokens`（服务商回传，
   非 None）、`gen_ai.provider.name` 为真服务商、`gen_ai.response.model`
   为真模型名（不是 mock）、`briefscout.step` 三类齐（plan/summarize/synthesize，
   无已读源时 synthesize 缺席属正常，须在记录里注明）；
3. 父 span `invoke_agent briefscout-research` 带 usage 总量汇总；
4. Sentry UI 回读到该 trace（见 §3 截图清单 S1–S3 先拍验收跑的）。

验收证据落 `evidence/real-runs/accept-v2.{out,err}` + 本文件 §5 销账表
填 trace/conversation id（从 UI 回读，本地 span log 不打印 id——
`summary_lines` 只出 op/name/秒数/status/attrs，attrs 含
`gen_ai.conversation.id`，可从 out 文件 grep）。

### 1.2 16 跑执行清单（8 题 × v1/v2）

排期账（沿用批1167核实）：每跑模型调用 ≤10（plan 1 + summarize ≤8 +
synthesize 1），16 跑 ≤160 次 + 验收 ≤10 ≈ 170 次。
Groq 免费档 100 RPD / 10 RPM / 8K TPM：**分 2 天**——
Day1 验收 + v1 8 跑（≤90，留 429 重试余量），Day2 v2 8 跑（≤80）。
key 12-24 到位→12-24/25 跑完、12-26 成稿；12-25 到位→12-25/26 跑、
帖骨架并行，仍赶官方截。逐跑命令（每跑新进程=清缓存，防 v2 数字虚低；
`time` 记墙钟，stdout 含简报+span log 全量存档）：

| # | 版本 | 题（samples/questions.txt 序） | 输出文件 |
|---|---|---|---|
| 1–8 | v1 | Q1–Q8 逐题 | `evidence/real-runs/v1-q{1..8}.{out,err}` |
| 9–16 | v2 | Q1–Q8 逐题（同题同序） | `evidence/real-runs/v2-q{1..8}.{out,err}` |

```bash
# 单跑模板（Q1 示例，其余换题号/题面，题面逐字抄 samples/questions.txt）
time .venv/bin/python main.py --version v1 --show-spans \
  "What changed in Python 3.13 free-threading support?" \
  > evidence/real-runs/v1-q1.out 2> evidence/real-runs/v1-q1.err; echo "exit=$?"
```

逐跑纪律：

- 跑间不改代码/不改 `.env`（模型、provider 全程一致，v1/v2 同模型可比）；
  中途被迫改动→已跑作废重跑，并在 §5 记录原因。
- 单跑失败（exit≠0 / 全源未读 / 合成跳过）**不删档、不悄悄重跑**：
  原始 out/err 留存，§5 标失败原因；重跑另存 `*-retry1` 后缀，
  对照表用哪一跑须注明，失败跑本身可作帖内诚实素材。
- 429 等待如实留在 span 时长里，不做「扣等待」修正；帖内写明
  免费档限流口径（草稿已预留叙事）。
- 每跑完立刻 grep 自查：`grep -c "gen_ai.chat" *.out`、
  `grep "usage" *.out` 非空、`grep -i mock *.out *.err` 零命中
  （mock 字样出现=key 没生效，整批停）。
- Day1 结束核 Groq console 用量（Requests 当日数）再定 Day2 起跑时刻，
  防撞 100 RPD 后半批全 429 废跑。

## 2. 真模型 usage 采集（数字只从这两处来）

1. **本地 span log**（每跑 out 文件）：逐 chat span 抄
   step / response.model / input / output / total / finish_reasons /
   span 秒数；逐 execute_tool span 抄 tool 名 / status / 秒数 /
   cache hit-miss（v2）/ page_chars；父 span 抄 usage 总量与总秒数。
2. **Sentry UI 回读**（§3）：同一 trace 的数字与本地逐项对账，
   不一致以 UI 为准并查因（采样/flush 丢 span），查不清的跑不进帖。

汇总表（真跑后填，禁预填）：每题一行——v1/v2 各：chat 调用数、
input/output/total token、墙钟秒、fetch 段秒、fetch 失败数/总源数、
cache 命中数（v2）。成本行只写免费档自付 $0.00 USD + 每题 token 总量；
折算付费价须附定价页出处与日期，无出处不写（草稿占位 8 口径）。

## 3. Sentry UI 回读截图清单（父路活浏览器；逐张查个人信息/DSN 不入镜）

| # | 截图 | 取自 | 对应草稿占位 |
|---|---|---|---|
| S1 | trace 全景：invoke_agent 父 span + 子 span 瀑布 | 验收跑或 v2 任一完整跑 | 占位 3a |
| S2 | gen_ai.chat span 详情：真 usage/模型/step 标签 | 同上，summarize 步优先 | 占位 3b |
| S3 | Conversations 视图：该 conversation 回放 | 同上 | 占位 3c |
| S4 | v1 静默失败：fetch 失败在 trace 的样子 | v1 中有 fetch 失败的一跑（无失败则如实改叙事，不造图） | 占位 5 |
| S5 | v2 trace：错误带原因/cache hit span | v2 同题跑 | 占位 9 |

回读动作：Explore → Agents/Traces 按 conversation id 或时间窗定位 →
逐 span 核 usage 与本地 log 对账 → 截图存 `evidence/real-runs/shots/`，
文件名 `s{1..5}-<版本>-q<题号>.png`；截图前关掉含邮箱/组织 slug 的
侧栏，DSN/key 任何情况下不入镜。UI 查不到 trace（采样/延迟）：
等 5 分钟刷新一次，仍无→查 DSN 项目是否对、flush 是否完成，
不重跑烧配额，先定位再决定。

## 4. 失败回退（按序，停损线写死）

| 故障 | 判定 | 回退 |
|---|---|---|
| key 无效/401/403 | 验收跑 chat span error、stderr 报错 | 父路回 console 核 key/模型 id（免费目录会轮换，`BRIEFSCOUT_MODEL` 覆盖）；只重试验收 1 次 |
| Groq 注册撞地区/手机验证 | 登录卡过不去 | 切 Gemini（改 `.env` 两行，模型 id 在 AI Studio 回读确认）；再撞切 OpenRouter 并**缩题 4 题**（50 RPD，16 跑需 4 天赶不上内部死线；4 题×2+验收≈90 次/2 天，帖内如实写 4 题集） |
| 429 持续（TPM/RPD 撞顶） | 退避 3 次仍 429、源标 unread 增多 | 当日停跑，次日续；不换模型混跑（可比性）；内部死线挤压时先保 v1 全量+v2 同题子集，帖内写明子集口径 |
| usage 为 None | 验收条件 2 不过 | 查 provider 响应字段名（代码已兼容两套命名）；仍 None=该 provider 不回 usage，换备路，**禁估算填数** |
| 搜索/抓取大面积失败 | 全源未读、合成跳过 | 该跑留档作失败素材；查 ddgs/网络，恢复后 retry 后缀重跑；不改题集凑成功 |
| Sentry UI 无 trace | 本地有 span、UI 查不到 | §3 回读动作；定位前不跑批（防 16 跑全丢 trace） |
| key 12-26 仍未到位 | 内部死线到 | 报号主降格/结案裁定：无真数字禁发帖，不拿 mock 顶替；官方截 12-28 15:59 CST 前 key 到位仍可抢跑（验收+缩题），须号主点头 |

## 5. 销账表（真跑时逐行填，填完才许动草稿占位）

| 跑 | 日期 CST | exit | chat 数 | in/out/total token | 墙钟 s | fetch 失败/源 | trace id（UI 回读） | 备注 |
|---|---|---|---|---|---|---|---|---|
| accept-v2 | 待填 | | | | | | | |
| v1-q1…q8 | 待填 | | | | | | | |
| v2-q1…q8 | 待填 | | | | | | | |

草稿 10 占位销账映射：1 demo 链接/视频（录屏：实跑+Sentry 走 trace，
真跑后录）· 2 服务商+模型名（§5 response.model）· 3 截图 S1–S3 ·
4 题集规模（8×2 或缩题后实数）· 5 v1 fetch 失败数/占比+S4 ·
6 token 对照表（§2 汇总）· 7 时长对照（墙钟+fetch 段）·
8 每题 token 总量（成本 $0.00 USD 免费档）· 9 S5+before/after 表 ·
10 What I'd Do Next（看真 trace 后写）。10 项全销→英文成稿+中文对照
报号主批准→gate/盲审/放行令牌→才许发 DEV 帖。

## 复检（批1181本路）

- 第 1 遍（对账）：命令/参数对 main.py argparse 实核（--version v1|v2、
  --show-spans、位置参数 question）；env 键名对 .env.example 与 llm.py/
  tracing.py 读取实核；题面逐字对 samples/questions.txt；排期算术对
  evidence/real-model-channel-20261224.md（170 次/100 RPD/2 天）；
  51/51 本批复跑 OK。发现并已写入：本地 span log 不打印 trace id
  （靠 attrs 的 conversation id + UI 回读）、系统 python 无 SDK 须用
  .venv、验收题不计入 16 跑防复用计数。
- 第 2 遍（换角度：失败与诚实面）：逐故障给判定信号+回退+停损；
  mock 数字零引用、usage None 禁估算、无 fetch 失败不造 S4、
  失败跑留档不删、缩题须帖内如实写——五处诚实闸齐。
- 结论：准备层改无可改；整件未完美，唯一卡点=免费 key（登录卡挂起），
  key 到位照 §1 一键跑。未发帖未花钱，key/DSN 值未进本文。
