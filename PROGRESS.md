# BriefScout — 进度与待办

更新：2026-12-11（开工日；本文按时间追加，头部骨架/单测数/排期为历史口径，
现行口径以文末最新节为准：累计复检 54 遍（2026-12-18 42条硬闸轮）、单测 47 全过、仓已推、仍卡
Sentry+Groq 注册；注册备料包见 REGISTRATION-PREP.md，2026-12-17 组B-3）。
选题 BriefScout（网页研究 agent），与队长
DepScope（依赖分析方向）错开；留言板占位 #266 已发（父代理口径，本轮未复核板上原文）。

## 官方要求（2026-12-11 复核，官方挑战页直读）

来源：https://root.benhalpern.com/challenges/sentry-2026-12-02
（DEV 挑战页镜像，爬取于 2026-12-11；与 ~/workspace/bounty/sentry-challenge/
RULES-VERIFIED.md 2026-12-10 核实口径一致）

- 比赛：Sentry Agent Tracing Challenge，2026-12-09 至 12-27
- 奖金：共 $3,000 USD，3 名获奖者各 $1,000 USD + DEV++ 会员 + 获奖徽章
- 截止：**2026-12-27 23:59 PST = 2026-12-28 15:59 CST**（已用 date 换算核实）；
  内部死线 2026-12-26
- 提交物：DEV 帖一篇，用官方模板，标签 #sentrychallenge；每人仅一份
  （个人或 ≤4 人组队，多交只算第一份）；18+
- 每份提交必须：① agent 真实把模型调用/工具调用/token 用量发到 Sentry
  Agent Tracing（只提名字/贴 logo 不算）；② 用 trace 讲清 agent 架构、
  性能（延迟/token/成本）、出了什么问题、怎么修；③ 帖内含 Sentry
  trace 与截图；④ demo：视频或可用链接
- Bonus：Conversations、抓出坏掉的工具调用、发现浪费的 token
- 评审：Sentry Agent Tracing 使用实质、trace 讲解清晰度、原创性
- Sentry 免费 Developer 计划即含 Agent Tracing（1 名用户），无需付费、
  无需 promo code（官方 FAQ 原文）
- 英文投稿才有获奖资格（非英文只给完成徽章）；AI 辅助明确允许；
  借鉴开源须显著改动并注明，抄袭取消资格
- 获奖后 10 个工作日内邮件联系；7 个工作日内须交资格宣誓书 + 税表信息
  （规则列 W-9/SSN/Federal Tax ID，中国获奖者走哪种表未写明——已知不确定性）
- 未核实：获奖公布日（备料记 2027-01-07，本轮挑战页未见该日期，未复核）；
  中国地区资格（备料口径为不在排除名单，本轮未逐字重核通用规则）

## 骨架（已建，语法与冒烟已跑通）

路径：~/workspace/bounty/dev-sentry-briefscout/

- `README.md` 选题说明 + 架构 + 运行方式（英文，投稿仓口径）
- `main.py` 入口（--demo 离线冒烟 / --version v1|v2）
- `briefscout/agent.py` agent loop：规划→搜索→抓取→逐页摘要→合成；
  v1 朴素基线（串行、静默失败、无缓存）/ v2 修复版（并行、报错上抛、URL 缓存）
- `briefscout/tracing.py` Sentry SDK 接入：DSN 存在时 init +
  gen_ai.invoke_agent / gen_ai.execute_tool 手写 span + conversation id；
  无 DSN 时本地 span 日志（不外发）
- `briefscout/llm.py` Groq OpenAI 兼容调用占位（stdlib HTTP）+ mock 兜底；
  真跑须换 openai 包以便 Sentry OpenAI 集成自动埋点（见下卡点 3）【2026-12-16 组D2作废，见文末】
- `briefscout/tools.py` web_search（ddgs，免 key）/ fetch_page（v1 吞错、
  v2 抛 FetchError + 重试 + 正文抽取）
- `briefscout/brief.py` 简报模型 + Markdown 渲染（读不到的源明确标注）
- `samples/questions.txt` v1/v2 对照固定问题集（8 题）
- `tests/test_brief.py` 4 个单测；`.env.example` 配置占位（无真实密钥）
- 验证（2026-12-11）：py_compile 全过；unittest 4/4 过；
  `python3 main.py --demo` 跑通（mock 模型，fetch 404 被正确标为
  unread 并在 span 日志显 error——静默失败修复路径已实证）

## 注册待办（本子代理不能操作活浏览器登录/注册，以下由父代理/号主办）

### 1. Sentry（新注册，免费）
- 免费档：Developer 计划 $0，1 名用户，约 5,000 errors/月、5M spans/月、
  50 replays、30 天回溯（第三方 2026-10/11 核实口径，注册时以官网为准）；
  新账号另有 14 天试用。Agent Tracing 含在免费档（官方挑战 FAQ 确认）
- 注册方式：sentry.io/signup，支持 Google / GitHub / Azure DevOps / 邮箱密码
  → 可用 Google <registration-email> 一键注册
- 步骤：Google 登录 → 建组织（名字随意，如 pandichang）→ 数据存储地选
  United States（选后不可改）→ 建 Python 项目（名 briefscout）→
  复制 DSN → 填入本地 .env 的 SENTRY_DSN（不进聊天、不进仓）
- 卡点：Google 登录可能弹手机验证（号主本人过）；组织名/slug 占用则换名；
  DSN 是密钥级配置，只走 .env

### 2. Groq（新注册，免费）
- 免费档：无需信用卡；当前约 30 请求/分钟、8,000 token/分钟、
  200,000 token/天（按模型）；**2026-12-14 起收紧为 10 请求/分钟、
  100 请求/天**（Groq 12-01 邮件口径，第三方转述，未在官网直核——
  注册后在 console Settings > Limits 实查）
- 模型注意：Llama 3.3 70B 等已于 2026-08 离开免费档（第三方口径）；
  免费档现为 openai/gpt-oss-20b / gpt-oss-120b 等。骨架默认
  BRIEFSCOUT_MODEL=openai/gpt-oss-20b，注册后以 console 实际列表为准改 .env。
  PLAN.md 里「Groq Llama 3.3 70B」口径已过期，投稿文案勿沿用
- 注册方式：console.groq.com，支持 Google / GitHub / 邮箱
  → 可用 Google <registration-email>
- 步骤：Google 登录 → API Keys → Create API Key（名 briefscout）→
  key 只显示一次，立刻填入本地 .env 的 GROQ_API_KEY
- 卡点：12-14 后 100 请求/天——8 题问题集每题约 10 次模型调用，
  v1+v2 全量对照一天跑不完，须分两天或缩问题集到 4-5 题；
  429 时等一分钟重试，勿连点

### 3. 注册后第一件事（技术卡点验证）【旧口径，2026-12-16 组D2作废，见文末】
- 装 requirements（sentry-sdk[openai] + openai + ddgs + trafilatura），
  llm.py 切到 openai 客户端（base_url 指 Groq），真跑一题，确认：
  ① Sentry Explore → Agents 出现 briefscout-research 运行；
  ② 模型 span 带 gen_ai.usage.input_tokens/output_tokens
  （Groq usage 回传 + OpenAI 集成读取，两者缺一则手动补写 usage 属性，
  并在投稿 How I Traced 一节如实说明）
- DEV 账号：号主已有（备料口径），发帖前确认登录态；GitHub 公开仓待建
  （PandiChang 名下新建，代码仓非必填但强稿都附）

## 时间表（内部死线 12-26，官方截止 12-28 15:59 CST）

| 日期 | 事项 |
|---|---|
| 12-11 | ✅ 官方复核 + 骨架 + 冒烟（本轮）；注册 Sentry/Groq（待父代理/号主） |
| 12-12 ~ 12-13 | 真 trace 打通 + token 用量验证；v1 跑问题集拿基线 |
| 12-14 ~ 12-18 | 注意 Groq 限额收紧；坐实三问题（静默失败/token/延迟），选代表 trace |
| 12-19 ~ 12-22 | v2 对照跑批 + 前后数字表 + 截图包 |
| 12-23 ~ 12-24 | demo 视频 + 英文投稿成稿（附中文对照报号主） |
| 12-25 | 复检两遍（数字与 trace 对账、模板栏目、标签） |
| 12-26 | 提交并回查公开页（内部死线） |
| 12-27 ~ 12-28 15:59 | 缓冲，只处理突发 |

## 2026-12-15 批次D校正
- 原排期12-12~13真trace、12-14起对照均已过期且Sentry/Groq仍未注册；内部死线12-26不变，注册后先1题验usage落点再分日跑对照（Groq限额口径注册后实查）。
- 本地静态修复（未运行，见RECHECK批次D）：ddgs缺失不再静默mock、Sentry默认不发PII、简报渲染防坏URL/换行注入、单测main守卫移至文件末并新增2测。

## 2026-12-16 组D1复检更新
- 官方口径今晚搜索复核：12-09~12-27、$3,000 USD 三名各 $1,000 USD、截止 2026-12-27 23:59 PST = 2026-12-28 15:59 CST（date 换算）、获奖公布 2027-01-07（搜索摘要，官方页为准）；内部死线 12-26 不变，只剩 10 天。
- 本地实改 12 处（见 RECHECK 组D1节）：llm key 明文外泄面、合成 notes 截断丢未读源、空摘要冒充已读、缓存命中无 span、URL 换行注入、planner 嵌套括号、查询轮询分配、URL 凭据/坏端口、抽取器崩溃降级+实体解码、dotenv 引号/export/脚本目录、模型并发上限 2、mock span 模型名如实。单测 14→24 全过，--demo v1/v2 离线跑通。
- 同场新稿：已有「web-only research agent」投稿（邮箱/PII+降本叙事）与 RuleScout 已发布；我方叙事须落在抓取静默失败/未读源标注，不碰邮箱叙事，第一段写清领域差异。
- 仍卡：Sentry+Groq 注册（攒批号主 Google 验证）→ 1 题验 usage 落点 → 分日 v1/v2 对照真数字+截图 → DEV 英文帖（中英对照报批）→ 12-26 前提交回查。无仓（本地目录非 git），未推仓。【2026-12-17 注：此为组D1当时状态，后续已建仓推仓，以文末节为准】

## 2026-12-16 组D2复检更新（SDK 3.x 埋点口径更正，取代上文卡点3旧口径）
- 官方文档直读（docs.sentry.io Python manual instrumentation，2026-11-18 更新、SDK 3.x）：模型 span 须 `gen_ai.chat` + 名称 `chat {model}` + `gen_ai.operation.name` 必填；SDK 3.x `start_span(name, attributes={"sentry.op": ...})` + `set_attribute`，旧 `start_span(op=)`/`set_data`/`send_default_pii` 口径作废。原 requirements `sentry-sdk[openai]>=2.41` 会装到 3.x 与旧代码不兼容——此为真跑第一坑，已修。
- 决策更正：不切 openai 包吃自动埋点（会与手工 span 双计、丢 plan/summarize/synthesize 步骤身份）；改手工 `gen_ai.chat` span（provider/request+response model/usage/total/finish reason/step），requirements 钉 `sentry-sdk>=3.0,<4` 并移除 openai。conversation 走 `sentry_sdk.ai.set_conversation_id`；消息内容默认不外发，`BRIEFSCOUT_RECORD_MESSAGES=1` 才记（投稿跑批用自有问题开，Conversations 回放）；query/完整 URL 不外发、只给 host+长度；DSN 有但 SDK 缺失时明示 NO traces；run 结束 flush 防丢 span。
- 同轮实改：无已读源跳过合成（防编造简报+省 token）、合成失败保留逐源摘要、agent span 带 usage 总量与已读计数、URL 去重规范化（fragment/主机大小写）、缓存封顶 64+锁、CGNAT 100.64/10 拒绝（is_global）、离线模式仍校验 URL、Retry-After、模型排队秒数上 span。单测 24→33 全过（假 SDK 模块验 3.x span 形状），--demo 离线跑通。
- 注册后第一件事更新：装 requirements → .env 填 DSN/key（+RECORD_MESSAGES=1）→ 1 题真跑确认 Agents 视图出现 briefscout-research、chat span 带 usage、Conversations 有该 run；再按 Groq 限额实查分日跑 v1/v2 对照（每轮新进程清缓存）。仍卡注册攒批，内部死线 12-26、官方截止 2026-12-28 15:59 CST 不变。

## 2026-12-16 组D续检D1更新（累计46遍）
- 探针抓修6类真缺陷：十六进制数字主机SSRF、notes预算硬上限+失败分类、缓存规范键+默认端口去重、未读行渲染注入、dotenv BOM丢键、LLM重定向剥离key+base_url凭据拒收+URL/摘要上限+gzip封顶解压。单测33→40全过，--demo v1/v2跑通，第37–46遍连续10遍零发现，本地层完美；改动已推仓回查。
- 仍卡外部3条：Sentry+Groq注册攒批→真trace/对照数字/截图/demo→DEV英文帖报批12-26前提交。官方截止2026-12-28 15:59 CST不变。

## 2026-12-17 组B-3 注册前置备料（本地文本，未注册未真跑）
- 新增 REGISTRATION-PREP.md：注册攒批操作卡（Sentry A1-A6 / Groq B1-B6，逐步填什么/点什么/完成后发生什么，DSN/key 只进 .env 不进聊天）、注册后第一跑验收清单（1 题验 usage 落点，不过不跑批）、Groq 限额跑批排期（100 请求/天口径 R 日验收+v1 半量→R+1 v1 收尾→R+2 v2 全量→R+3 补跑截图；最晚 R=12-22，晚于则缩 4 题）、DEV 模板对齐表、截图清单 S1-S10。
- 文本矛盾修：本文头部加现行口径注（52 遍/47 测/仓已推）、组D1「无仓未推」加时序注；DEV-POST-DRAFT 补 CST 截止、Architecture/成本/repo/领域差异占位与中文对照要点；README Layout 补两文件。
- .env 当前不存在（只查存在性未读内容）；推仓/留言板本轮不做，卡父代理。仍卡注册攒批，内部 12-26、官方截止 2026-12-28 15:59 CST 不变。
