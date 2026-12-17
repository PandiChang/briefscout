# BriefScout 注册前置备料包（组B-3，2026-12-17）

状态：本地备料完成，未注册、未真跑、未提交。卡：Sentry+Groq 注册攒批（号主 Google 验证）→ 1 题验 usage → 分日 v1/v2 对照 → DEV 英文帖报批。
奖金 $3,000 USD（3 名各 $1,000 USD）；官方截止 2026-12-28 15:59 CST（2026-12-27 23:59 PST）；内部死线 2026-12-26。
铁律：DSN / API key 只进本地 `.env`，不进聊天、不进留言板、不进仓、不截图入镜。`.env` 当前不存在（2026-12-17 本轮只查存在性，未读内容）。

---

## 一、注册攒批操作卡（给号主，一次攒批做完两站）

> 父代理攒批时：注册邮箱用一键复制卡单独给号主（本文不写邮箱原文，防推仓泄漏）。
> 全程预计号主动手约 10 分钟；管线在旁逐步念，号主只做登录/验证/点确认。
> 任一步页面与下述对不上：停下截图给管线，不猜页面、不连点、不重复注册。

### A. Sentry（免费 Developer 计划，含 Agent Tracing，无需付费、无需 promo code）

| 步 | 点什么/填什么 | 完成后发生什么 |
|---|---|---|
| A1 | 打开 sentry.io/signup，点 Google 登录，选号主注册邮箱账号 | 跳 Google 验证；可能弹手机验证，号主本人过 |
| A2 | 若问组织名：填 `briefscout`（被占用则加数字后缀，如 briefscout-2026） | 建好组织，进入选数据存储地 |
| A3 | 数据存储地选 **United States**（选后不可改，别选错） | 进入建项目/选平台 |
| A4 | 平台选 **Python**，项目名填 `briefscout`，点 Create Project | 显示安装说明页，内含 DSN |
| A5 | 在安装页/项目 Settings → Client Keys (DSN) 找到 DSN，**不要发聊天**；管线当场把它填进本地 `.env` 的 `SENTRY_DSN=` 后面 | DSN 落盘；页面可关。DSN 之后随时能在 Client Keys 页再看，不怕丢 |
| A6 | 若页面推销付费/试用升级：一律跳过/Skip，选免费 Developer | 不产生任何费用；出现填卡页面立刻停下报管线 |

验收 A：能进 Sentry 后台、左侧有 briefscout 项目、`.env` 里 SENTRY_DSN 已填（管线只报「已填」不报值）。

### B. Groq（免费档，无需信用卡）

| 步 | 点什么/填什么 | 完成后发生什么 |
|---|---|---|
| B1 | 打开 console.groq.com，点 Google 登录，选同一注册邮箱 | 可能弹手机验证，号主本人过；进 Groq 控制台 |
| B2 | 左侧/顶部进 **Settings → Limits**，把限额页截图给管线（请求/分钟、请求/天、token/天） | 管线按实查限额定跑批题量（见第三节）；此步决定 8 题还是缩题 |
| B3 | 进 **API Keys → Create API Key**，名字填 `briefscout`，点创建 | key **只显示一次** |
| B4 | key 显示后立刻由管线填进本地 `.env` 的 `GROQ_API_KEY=` 后面，**不发聊天、不截图** | 关掉弹窗后 key 不可再看；丢了只能删掉重建一把（免费，无损失） |
| B5 | 在控制台模型列表确认免费模型 id（骨架默认 `openai/gpt-oss-20b`；列表里没有就把实际免费模型名报管线改 `.env` 的 `BRIEFSCOUT_MODEL=`） | 模型名与账号实际可用一致，避免第一跑 404 |
| B6 | 若页面要求绑卡/付费：立刻停下报管线，不填卡 | 免费档不应要卡；要卡说明走错入口 |

验收 B：控制台能登录、Limits 截图已给管线、`.env` 里 GROQ_API_KEY 已填（只报「已填」）、模型 id 已实查。

### C. 注册后管线当场做（号主不用管）

1. `cp .env.example .env` 后填入 DSN/key/实查模型名，并设 `BRIEFSCOUT_RECORD_MESSAGES=1`（仅投稿跑批、自有问题，换 Conversations 回放；跑完投稿批后改回空）。
2. 装依赖 `pip install -r requirements.txt`（sentry-sdk>=3.0,<4，勿装 2.x、勿加 openai 包——手工 gen_ai.chat span 口径，见 PROGRESS 组D2 节）。
3. 按第二节清单跑 1 题验收；验收不过不进跑批，先修埋点。

---

## 二、注册后第一跑验收清单（1 题验 usage，不过不跑批）

选题：`samples/questions.txt` 第 2 题（Sentry token usage 主题，与投稿叙事贴合）或第 1 题；只跑 v2 一题，约 10 次模型调用内。

- [ ] `.env` 四项齐：SENTRY_DSN / GROQ_API_KEY / BRIEFSCOUT_MODEL（实查值）/ BRIEFSCOUT_RECORD_MESSAGES=1；`.env` 在 .gitignore 内（已核在位）
- [ ] 依赖版本记录：sentry-sdk 实际版本（须 3.x）、ddgs、trafilatura 版本记进 PROGRESS（投稿如实写）
- [ ] 命令：`python3 main.py --version v2 "<问题>"` 退出码 0，简报有已读源引用、未读源标注原因
- [ ] CLI 未打印「NO traces / SDK 缺失」类明示（打印即 DSN 或 SDK 没生效，停下修）
- [ ] Sentry → Explore → Agents 出现 `briefscout-research` 运行（等 1–2 分钟刷新；没有则查 DSN 项目对不对、flush 是否执行）
- [ ] 点开 trace：1 个 `invoke_agent briefscout-research` 父 span，下挂 `chat {model}`（gen_ai.chat）与 `execute_tool {tool}` 子 span
- [ ] chat span 带 `gen_ai.usage.input_tokens` / `output_tokens`（**本清单核心**；缺失=Groq usage 未回传或属性名不认，须手动补写 usage 并在投稿 How I Traced 如实说明，修好重跑 1 题再验）
- [ ] chat span 带 step 身份（plan_queries / summarize_page / synthesize）、provider、请求/响应模型、finish reason
- [ ] agent span 带 usage 总量与已读源计数；总量与子 span 求和对得上
- [ ] Conversations 视图有该 run 可回放（RECORD_MESSAGES=1 生效证据；没有则查 conversation id）
- [ ] 隐私抽查：span 里无完整 query、无完整源 URL（只 host+长度）、无 DSN/key、无个人信息
- [ ] 工具 span：fetch 失败的源 span 标 error 且带原因（403/超时等），不是假 ok
- [ ] 429 处理：若撞 Groq 限额，等 1 分钟再试，不连点；记录实际限额回填第三节排期
- [ ] 验收结论记 PROGRESS：日期、模型、usage 落点截图编号、是否放行跑批

---

## 三、Groq 限额下跑批排期表

估算口径（PROGRESS 既有）：每题约 10 次模型调用（plan 1 + 逐源 summarize ≤8 + synthesize 1；无已读源时跳过合成更少）。
全量对照 = 8 题 × v1/v2 = 约 160 次调用，另加验收 1 题约 10 次、失败重试预留约 20 次，总预算约 190 次。
限额口径未实查：旧口径约 30 请求/分钟、200,000 token/天；2026-12-14 起收紧为 10 请求/分钟、100 请求/天（第三方转述，注册后 Limits 页实查为准）。

### 情形 1：实查为 100 请求/天（按收紧口径排，推荐默认）

| 天 | 跑什么 | 调用估算 | 备注 |
|---|---|---|---|
| R 日（注册日） | 验收 1 题 v2（第二节清单） | ~10 | 过了才排后面；同日可顺跑 v1 前 4 题（~40），当日总量 ~50，留重试余量 |
| R+1 | v1 余 4 题（或 v1 全 8 题） | ~40–80 | v1 基线数字定稿：token/延迟/未读源数 |
| R+2 | v2 全 8 题 | ~80 | 每轮新进程清缓存；v2 与 v1 同题同模型 |
| R+3 | 补跑失败题 + 选代表 trace + 截图包 | ≤30 | 只补不重跑全量 |

以 R=2026-12-18 计：12-18 验收+v1 半量 → 12-19 v1 收尾 → 12-20 v2 全量 → 12-21 补跑截图 → 12-22~24 demo+英文帖成稿（中英对照报批）→ 12-25 复检 → 12-26 提交回查。余量充足。
最晚 R=12-22：12-22 验收+v1 半量 → 12-23 v1 收尾+v2 半量（注意当日 ≤100）→ 12-24 v2 收尾+截图 → 12-25 成稿复检 → 12-26 提交。无余量，R 晚于 12-22 必须缩题（见下）。

### 情形 2：实查限额宽松（≥200 请求/天或只卡每分钟）

R 日验收 1 题 → 同日或次日 v1 8 题 + v2 8 题分两批（批间歇几分钟防每分钟限额），1–2 天跑完，提前进成稿。

### 缩题预案（R 晚于 12-22 或 token/天先撞顶）

- 缩到 4 题（保留：1 题 docs-heavy、1 题易 403 的 niche 题、2 题常规），v1+v2 约 80 次，一天跑完；投稿如实写 4 题问题集，不冒充 8 题。
- token 先撞顶时优先保 v1/v2 同题对照完整性，砍题不砍版本。
- 每日跑批前先看 Limits 余量；429 当日停跑、次日续，不换 key 不多开号（反女巫/一人一号）。

---

## 四、DEV 帖草稿与模板栏目对齐核对

核对基准：PROGRESS 官方要求（2026-12-11 挑战页直读）——官方模板、标签 #sentrychallenge、真 trace 发到 Agent Tracing、用 trace 讲架构/性能（延迟/token/成本）/问题/修法、帖内含 trace 与截图、demo 视频或可用链接、英文投稿、每人一份。
注：官方模板逐字栏目本轮未直读复核（无活浏览器），下表按上述要求对齐；发帖时以 DEV 模板实际栏目为准逐项搬运，缺栏目宁可多写小节不删内容。

| 官方要求 | DEV-POST-DRAFT.md 现状 | 判定 |
|---|---|---|
| What I Built（建了什么） | 有，含 demo 占位 | ✅ 占位待填 |
| 架构讲解 | What I Built 一句带过，无架构图/span 树 | ⚠️ 本轮已补 Architecture 小节占位 |
| How I Traced It（埋点实质） | 有，SDK 3.x 手工 span 口径与 README/PROGRESS 一致 | ✅ 截图占位待填 |
| trace 截图进帖 | 三处占位 | ✅ 待真跑截图（清单见第五节） |
| 性能：延迟/token | What the Traces Showed 第 2/3 条占位表 | ✅ 待真数字 |
| 性能：成本 | 草稿未提 | ⚠️ 本轮已补成本行占位（免费档 $0 USD 也要如实写+token 折算口径） |
| 出了什么问题/怎么修 | 三问题 + Fixes v2 齐 | ✅ 待真 trace 证据 |
| Bonus：Conversations/坏工具调用/浪费 token | Conversations 在 How I Traced 提及；坏工具调用=静默失败条；浪费 token=第 2 条 | ✅ 三项全覆盖 |
| demo 视频或可用链接 | What I Built 占位 | ✅ 待填（视频或仓链接） |
| 仓库链接 | 草稿未提 | ⚠️ 本轮已补 repo 占位（强稿都附，非必填） |
| 标签 #sentrychallenge | 头部注明，模板标签发帖时补 | ✅ |
| 英文投稿 | 正文英文 | ✅ 中文对照要点本轮已补（草稿文末，不进帖） |
| 与同场差异（避邮箱叙事） | 标题主打「引用没读过的页」，首段未明说领域差异 | ⚠️ 本轮已在 What I Built 补差异句占位 |
| mock 数字不进帖 | 头部明示 skeleton/占位 | ✅ |

---

## 五、截图清单（真跑后逐张拍，拍前查无 DSN/key/邮箱/个人信息入镜）

| # | 截图 | 用途（帖内位置） | 要点 |
|---|---|---|---|
| S1 | Sentry Agents 列表出现 briefscout-research 运行 | How I Traced It | 证明真 trace 进 Agent Tracing |
| S2 | v2 完整 trace 瀑布图（invoke 父 span + chat/tool 子 span） | How I Traced It | 架构/span 树证据 |
| S3 | chat span 详情：usage input/output tokens + step + 模型 | How I Traced It | token 用量落点证据（核心） |
| S4 | v1 trace：fetch 失败却显 ok 的工具 span | What the Traces Showed 1 | 静默失败证据 |
| S5 | v2 同类失败：工具 span 标 error 带原因 | Fixes | 修复前后对照 |
| S6 | Conversations 回放该 run | How I Traced It / Bonus | Bonus 项证据 |
| S7 | v1 vs v2 token/延迟对比（Sentry 聚合视图或自制表截图） | What the Traces Showed 2/3 | 数字须与 trace 对账 |
| S8 | 简报成品：已读源引用 + 未读源标注原因 | What I Built | 产品面证据 |
| S9 | cache hit span（v2 二跑同题） | Fixes | 缓存叙事量化 |
| S10 | demo 视频封面/链接页（若用视频） | What I Built | demo 入口 |

拍法：浏览器窗口只留 Sentry/简报内容，关掉含邮箱的标签页与通知；截图后逐张放大查一遍再进帖。

---

## 六、本轮文本一致性核对结论（2026-12-17，只读文本，未运行代码）

- README 47 测 / PROGRESS 文末 47 测 / RECHECK 累计 52 遍一致；PROGRESS 头部「更新 2026-12-11、4 个单测」为开工日历史，已加注作废口径（本轮修）。
- PROGRESS 组D1 节「无仓未推仓」与后段「仓已推」时序矛盾，已加注以文末为准（本轮修）。
- .env.example 六项（SENTRY_DSN/GROQ_API_KEY/BRIEFSCOUT_MODEL/BRIEFSCOUT_BASE_URL/BRIEFSCOUT_RECORD_MESSAGES/BRIEFSCOUT_ENV）与 README/PROGRESS 口径一致；模型默认 openai/gpt-oss-20b 三处一致，注册后实查。
- DEV 草稿截止只写 PST，已补 CST；中文对照要点、Architecture/成本/repo/差异句占位本轮补齐。
- 旧口径残留检查：openai 包自动埋点、Llama 3.3 70B 均已在 PROGRESS 标作废，README/草稿/.env.example 无残留。
