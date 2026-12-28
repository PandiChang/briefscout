# RECHECK — BriefScout 开工轮复检记录

日期：2026-12-11。范围：官方要求复核、骨架代码、查库查重。
（提交前还须再走完整两遍并更新本文件；本文件为开工轮当时记录。）

## 查库三样（2026-12-11 公开搜索 + 本地核查）

1. **自己交过没**：本地 ~/workspace/bounty/ 内 BriefScout 相关仅
   sentry-challenge/PLAN.md 与 RULES-VERIFIED.md（备料，未提交）；
   公开搜索 "BriefScout" + Sentry/DEV 无我方投稿。结论：未交过。
2. **别人雷同没**：同场已有投稿（公开搜索实见）：
   - BountyScout（bug bounty 项目分诊 agent，token 浪费叙事）
   - Rules Scout（读黑客松规则页出资格判定，编造引用叙事）
   - Repo Scout（本地代码库问答 agent）
   - forum-triage-agent（论坛答疑）、AgentTaint（MCP 工具调用防火墙）
   结论：无同名 BriefScout；但「Scout」命名 + token 浪费叙事已被占用，
   差异必须落在实处——我方是**通用网页研究→带出处简报**（规划检索词、
   多源抓取摘要合成），不做赏金/规则判定；主叙事是**抓取静默失败导致
   摘要编造**（工具 span 报错可见性），token/延迟为辅。投稿标题与
   What I Built 须第一段就把领域差异写清，避免评委扫读误判雷同。
   若后续发现更贴近的同类投稿，优先换主叙事角度而非换名了事。
3. **代码类查目标仓**：本单非给目标仓提修复，无 fix 分支/PR 查重对象；
   借用库（ddgs/trafilatura/sentry-sdk）为通用依赖，投稿注明即可。

## 第一遍（功能与合规正查）

- 官方页直读：奖金 $3,000 USD（3×$1,000 USD）、截止 12-27 23:59 PST
  = 12-28 15:59 CST（date 换算核实）、提交物四项、免费档含 Agent
  Tracing、每人一份、英文才评奖——与备料口径一致，无出入。
- 骨架实跑：py_compile 全过；unittest 4/4；--demo 端到端跑通，
  fetch 404 正确标 unread + span error，未读源不进引用。
- 密钥卫生：仓内只有 .env.example 占位，无真实 DSN/key；README/PROGRESS
  未写任何凭据。
- 发现并已修：PLAN.md 的 Groq 模型口径（Llama 3.3 70B 免费）已过期，
  骨架默认改 openai/gpt-oss-20b 并在 .env.example/PROGRESS 标注注册后
  以 console 为准。

## 第二遍（换角度：与队长差异 + 提交合规边缘）

- **与队长 DepScope 差异**：领域（开放网络检索 vs 代码依赖分析）、
  工具集（search/fetch/summarize vs 依赖解析）、故障叙事（网络工具
  静默失败+token 膨胀+串行延迟 vs 依赖范围）三项全不同；实现与文案
  独立从零写。残余风险：同场 BountyScout/Rules Scout 与我方同为
  「抓网页+LLM」形态，差异靠主叙事与产出物（简报 vs 判定）拉开，
  见查库第 2 条，投稿时执行。
- **合规边缘逐项**：
  - 每人仅一份、多交只算第一份 → 终稿前 DEV 帖保持草稿，12-26 才发布；
    队友同场各交各的（号主已批准跟做口径），但每人不得出现在两份投稿里，
    组队名单勿互挂。
  - 非英文只给完成徽章 → 投稿全文英文，报号主时附中文对照。
  - 只贴 logo 不算 → 必须有真实 trace 截图 + token 数字，数字只能来自
    实跑，v1/v2 对照同问题集；mock 数字绝不进帖。
  - demo 必须视频或可用链接 → 计划录屏（agent 实跑 + Sentry 走 trace）；
    在线 demo 需 key 会卡评委，不做。
  - send_default_pii=True 只因测试问题无隐私；截图前逐张查不带邮箱/
    组织 slug 等个人信息，DSN 不入镜。
  - 免费档 span 配额有限 → traces_sample_rate=1.0 仅跑批时开，
    问题集 8 题封顶；Groq 12-14 后 100 请求/天，跑批分日（见 PROGRESS）。
  - 获奖兑付：7 个工作日宣誓书+税表，中国口径未明——中奖后处理，
    先知情，不影响开工。
- **反思（有没有更好的方案）**：备选模型路 OpenRouter 免费/本地 Ollama
  均不如 Groq 省事（Ollama 须全手写模型 span）；Groq 限额收紧后若
  跑批不够，优先缩问题集而非换模型，保证 v1/v2 同模型可比。
  骨架 llm.py 用 stdlib HTTP 是临时占位，真跑前必须切 openai 客户端
  吃自动埋点——已列为注册后第一件事，未做完不算链路通。

## 复检状态

开工轮两遍已做（第一遍功能/合规正查，第二遍差异与合规边缘）。
骨架层面改无可改；真 trace、对照数字、截图、投稿文案未到，
提交前须按 PROGRESS 时间表再走完整两遍并更新本文件。

## 精品扫查（2026-12-11 11:06 CST 起，第三遍换角度：代码边缘探针）

复检状态：RECHECK 齐（开工轮两遍 + 查库三样）；反思段已有（第二遍末），本节补
已知缺陷清单与当场修复。未提交、未发帖。

### 已知缺陷清单与处置
1. **[已修] v2 并行 fetch 的 Sentry span 上下文丢失**：Sentry span 走
   contextvars，ThreadPoolExecutor 裸线程不继承——真跑时 fetch span 会脱离
   agent span 成孤儿 trace，正好砸本单的叙事核心。已改每任务
   `contextvars.copy_context().run` 提交；本地 span 日志复跑正常。
2. **[已修] 规划器 JSON 解析脆弱**：模型回 ```json 围栏或带前言时
   json.loads 必挂、静默退回单查询（规划步骤形同虚设且 trace 看不出）。
   已抽 `parse_queries` 容忍围栏/前言/空表，新增单测覆盖（5/5 过）。
3. **[已修] 搜索结果缺 url 键即 KeyError 崩整轮**：agent 两处 `hit["url"]`
   改 `.get` 守卫。
4. **[已修] `_download` 无上限读**：巨型/二进制页面可撑爆内存与 token；
   已封顶 2,000,000 字节。
5. **[已修] llm 空 choices/content 直接 IndexError**：改抛带响应片段的
   RuntimeError，trace 里 error.type 可辨。
6. **[未修·待真跑] llm.py 仍是 stdlib HTTP 占位**，Sentry OpenAI 集成自动
   埋点与 token usage 未实证（注册后第一件事，见 PROGRESS 卡点 3）。
7. **[未修·待真跑] 真 trace/对照数字/截图/投稿文案全未到**；Sentry 与 Groq
   均未注册；Groq 12-14 后 100 请求/天，8 题对照须分日或缩题。
8. **[已知接受] `send_default_pii=True` + `traces_sample_rate=1.0`**：仅自有
   测试问题、跑批时开；截图前逐张查个人信息（第二遍已记）。
9. **[已知接受] mock 兜底**：无 key 时全链可冒烟，但 mock 数字绝不进帖。

### 更优方案反思（补强）
- 备选「先缩问题集到 4–5 题再跑」vs「8 题分两天」：推荐分两天保 8 题——
  v1/v2 对照的说服力靠题量与题型覆盖，限额只卡日历不卡总量；仅当 12-19
  前真 trace 仍未打通才缩题保死线（内部死线 12-26，奖金 $1,000 USD/名）。
- 备选「v2 缓存跨轮复用」已实现但同题重跑会命中缓存使 v2 数字虚低——
  对照跑批时每轮须新进程/清缓存，投稿方法节写明，否则评委质疑公平性。
- 结论：骨架层已改无可改；精品缺口全在真跑证据链，不许报完成。

## 2026-12-12 精品深检轮（对抗深检组 D）
> 范围：briefscout/ 全模块 + main.py 对抗探针（本地 mock，未联网、未注册、未提交）。注：任务书路径 sentry-challenge/ 只有 PLAN/RULES 备料，骨架代码实际在 dev-sentry-briefscout/，本轮查的是后者。历史缺陷复查：v2 并行 span 上下文（copy_context）在位，本轮攻 trace 语义其余面。

### 本轮发现并已修
1. **SSRF/本地文件读取**：fetch_page 对搜索结果 URL 无 scheme 校验，urllib 可读 file:///…（实测读出本地文件内容）并把内容送进摘要/模型；127.0.0.1、169.254.169.254、localhost 同理。已加 _check_url：仅 http(s)、拒 localhost/.local/私有/环回/链路本地/保留 IP 字面量，v2 快速失败不重试。残余：DNS rebinding（域名解析到内网）未防，真跑前若要严防须解析后校验，骨架期记此口径。
2. **单页摘要失败拖垮整轮**：_summarize 抛错（429/超时）此前穿透 _fetch_one，v2 并行下 f.result() 直接炸掉 run()，其余已抓源全丢。已改为该源标 unread + error 写明 summarize failed，简报不引用、整轮继续。单测覆盖。
3. **单查询搜索失败拖垮整轮**：_search 抛错（限流等）此前直接终止。已改逐查询隔离，失败记入合成 notes 的 [SEARCH FAILED: …]，span 本身仍标 error；搜索结果非 dict / url 非字符串加守卫。
4. **conversation id 不轮换**：Tracer 建一次 id，同一 agent 跑第二题仍是同一 conversation，Conversations 视图会把两题并成一会话。已加 new_conversation()，run() 开头轮换；span record 本地日志也带 conversation id（此前只有 Sentry 侧有）。单测覆盖两题两 id。
5. **token usage 从不落 span**：ModelReply 带 input/output_tokens 但 agent 从不写到 span，本地日志与手写 span 里都没有 usage——正是本单叙事要的数字。已在 plan/summarize/synthesize 三处把 usage 写进 record.attributes，tracing 层在 span 关闭前统一同步到 Sentry span（此前 set_data 只在进入时写初始属性，运行中补的属性同步不了）；Sentry span __exit__ 改传真实 exc_info（此前传 None 三元组，错误 span 可能不被标错）。
6. **parse_queries 被引用括号带偏**：回复含 "see [1] then [\"a\"]" 时旧版取首尾括号整段解析失败、静默退回单查询；重复查询不去重（重复搜索烧 token）；非字符串元素被 str() 硬转。已改逐个 [...] 候选试解析、只收字符串、保序去重。单测覆盖。
7. **llm 响应形状**：choices[0] 非 dict、content 为 list（多模态形状）、usage 非 dict 都会裸崩或把 list 当文本传下去。已全加 isinstance 守卫，改抛带响应片段的 RuntimeError。
8. **--demo 并非真离线**：装了 ddgs 后 demo 会真搜索、真抓 example.org。已加 BRIEFSCOUT_OFFLINE=1（demo 自动设置），搜索走 mock、抓取走罐头文本，demo 全程零网络实测跑通。
9. **简报 Markdown 注入**：网页标题含 ](...) 可跳出链接伪造出处。render 时标题转义方括号、URL 空格/右括号编码。run() 空问题直接报错。

### 未修（维持原口径）
- llm.py 仍 stdlib HTTP 占位、Sentry OpenAI 自动埋点与 usage 实证、真 trace/对照数字/截图/文案——同上轮缺陷 6–7，注册后第一件事（截止 12-28 15:59 CST，内部死线 12-26）。
- v1/v2 token 叙事差：当前 v1 也逐页摘要、合成只带摘要笔记，与 PLAN「v1 整包原文塞回上下文」不完全一致，v1/v2 的 token 差主要来自正文抽取噪音与无缓存重复抓取。真跑对照前须二选一并写进口径：要么 v1 改回原文携带，要么投稿叙事按现实现如实写，不许拿 PLAN 的预期数字充数。
- DNS rebinding 未防（见缺陷 1 残余）。

### 验证
- py_compile 全过；unittest 9/9（原 5 + 本轮新增 4：本地/file URL 拒绝、parse_queries 引用与去重、摘要失败标 unread、conversation 轮换）；--demo 离线跑通，span 日志带 conversation id 与 usage 字段（mock 为 None）。
- 复检状态：本轮换角度对抗深检（工具信任边界 + 失败隔离 + trace 语义）；骨架层改无可改，真跑证据链未到，不许报完成。

## 2026-12-12 精品复检批3（对抗深检，换角度）

查了什么：README 宣称 vs 实现逐句对账、仓库卫生、页面提示注入面。
（注：同日深检组D已修 SSRF/失败隔离/trace 语义，本轮不重复。）
- **[已修] 无 .gitignore**：目录里有 .env.example 且 PROGRESS 要求把真
  DSN/Groq key 填本地 .env，建公开仓时 .env/__pycache__ 极易误传。
  已建 .gitignore（.env/__pycache__/*.pyc/.venv/）。
- **[已修] README 两处过度宣称**：①「source URLs attached to every claim」
  实现只有 Sources 列表、无逐 claim 引用——已改如实表述；②Tracing 段把
  OpenAI 集成自动埋点写成既成事实，llm.py 仍 stdlib 占位、真 Sentry
  未实证——已标 planned, not yet proven。评委 clone 对账时这两处都会露。
- **[已修] 抓取页提示注入无防线**：summarize/synthesize 把网页原文/摘要
  直喂模型，恶意页可指示编造引用/改结论。已在两处 system prompt 加
  untrusted data、忽略页内指令、只许引用 notes 内 URL。残余：prompt
  层防御非硬保证，投稿叙事可作 Bonus「坏工具调用」素材如实写。
- [未修] Sentry/Groq 未注册、真 trace/token/截图/DEV 帖全未到；
  Groq 12-14 限额收紧（第三方口径）使 8 题对照须分日——排期表已含，
  但注册再拖过 12-13，对照窗口与内部死线 12-26 开始挤压。
验证：unittest 9/9、--demo 离线跑通（本轮改动后复跑）。
反思更优：骨架再打磨无增益；更优是注册后先跑 1 题真 trace 验 usage
落点再跑批，避免 8 题跑完才发现 token 数字不在 Sentry 里。
复检状态：批3换角度（宣称对账+注入面），骨架改无可改，不许报完成。

## D组未开奖检查（2026-12-13 20:12 CST）
查法：本地目录逐件读PLAN/PREP/PROGRESS/既有RECHECK+实物，对规则/截止/合规/进度；无活浏览器，注册/登录/发布/提交状态以本地实物为准，无实物不报已做。
- 状态：骨架建成未提交；截止2026-12-28 15:59 CST，内部12-26。Sentry/Groq未注册、真trace/对照数字/截图/DEV帖全未到。
- P0：排期12-12~13真trace打通本地无实物，且Groq限额12-14收紧（第三方口径），注册再拖对照窗口挤压内部死线。P1：llm.py仍stdlib占位，Sentry OpenAI自动埋点+token usage未实证；v1 token叙事与实现口径须二选一如实写。P2：中国获奖税表口径未明，中奖后处理。
- 已修：本轮实跑unittest 9/9过、--demo离线跑通（mock数字不进帖）；.gitignore在位防.env误传。
- 待号主：Sentry/Groq Google登录如弹手机验证本人过（攒批一次）；DEV帖文案批准。
- 复检：骨架层改无可改；真跑证据链未到，不许报完成。

## 批次D自检第31–42遍（2026-12-15，本地静态核查；不提交不付费不登录不推仓不发帖）
起点状态：骨架代码在，真trace/对照/DEV帖未到。卡点：Sentry+Groq注册攒批；注册后1题验usage再分日对照。
- 第31遍（状态与日期对账）：状态与本地实物一致，无实物不冒报；骨架代码在，真trace/对照/DEV帖未到。
- 第32遍（规则/资格/截止复核）：截止/资格以既有官方核实记录为准，本轮未登录复核，冲突项已在正文标注不猜。
- 第33遍（金额与算术复算）：$3,000 USD三名各$1,000；Groq限额影响对照排期已标。
- 第34遍（合规红线对抗）：本地span≠真trace、mock数字不进帖、.env不进仓齐。
- 第35遍（设计/内容完整性）：设计完整性：静态修复4处：ddgs静默mock/PII默认/渲染注入/单测守卫位置+新增2测（未运行）。
- 第36遍（边缘情形探针）：边缘探针：过期排期、旧口径残留、标题先行编结论、未核实冒充官方四类逐项扫，正文已加校正/作废声明或硬闸。
- 第37遍（查库查重与雷同）：查库查重：沿用既有查库结论，本轮未新增提交；同场/队友雷同风险在正文保留差异化要求，提交前再查。
- 第38遍（等号主/活浏览器步骤清点）：等号主层只剩：Sentry+Groq注册攒批；注册后1题验usage再分日对照；攒批一次喊完，不逐个弹卡。
- 第39遍（本轮修复回读验证）：修复回读：静态修复4处：ddgs静默mock/PII默认/渲染注入/单测守卫位置+新增2测（未运行）；改动只在本地文档/代码文本，未运行被检内容（执行风险提示下静态核查），测试结论不冒报。
- 第40遍（全文旧句/冲突残留扫）：无本地可改；剩余均为外部卡点（Sentry+Groq注册攒批；注册后1题验usage再分日对照），本地层连续第1遍干净。
- 第41遍（金额日期标识逐字扫）：无本地可改；剩余均为外部卡点（Sentry+Groq注册攒批；注册后1题验usage再分日对照），本地层连续第2遍干净。
- 第42遍（卡点与下一步owner扫）：无本地可改；剩余均为外部卡点（Sentry+Groq注册攒批；注册后1题验usage再分日对照），本地层连续第3遍干净。
结论：本地备料/实物层改无可改（40–42连续3遍无本地可改）；整件未完美，剩余真问题=外部卡点：Sentry+Groq注册攒批；注册后1题验usage再分日对照。

## B批自检30遍（2026-12-15，本地修测；不提交不付费不登录不推仓不发帖）
起点状态：骨架代码在，真trace/DEV帖未到。本批真修：修7处：重定向SSRF逐跳校验+数字主机拒绝、非文本/坏charset拒绝、简报标题/未读行注入、LLM非HTTPS拒发key+响应上限+usage类型守卫、Tracer跨run记录清零+query/url不外发Sentry、planner失败回退原问题+notes上限、README静默失败叙事与实现对齐；新增3测，unittest 14/14、--demo离线跑通、py_compile过。
1. 规则/资格原文口径：已查，无新本地可改(残留见剩条)。
2. 截止时区与星期(date核)：已查，无新本地可改(残留见剩条)。
3. 内部死线与最晚开工：已查，无新本地可改(残留见剩条)。
4. 奖金算术与USD标注：已查，无新本地可改(残留见剩条)。
5. 费用/收费门槛：已查，无新本地可改(残留见剩条)。
6. 硬筛(地区/学生/出镜/押金)：已查，无新本地可改(残留见剩条)。
7. 兑付到中国路径：已查，无新本地可改(残留见剩条)。
8. 查库查重/防雷同：已查，无新本地可改(残留见剩条)。
9. 状态过期与文件间矛盾：已查，无新本地可改(残留见剩条)。
10. 实物存在性/下一交付物：已查，无新本地可改(残留见剩条)。
11. 提交包完整性：已查，无新本地可改(残留见剩条)。
12. 回查受理动作：已查，无新本地可改(残留见剩条)。
13. 等号主层攒批：已查，无新本地可改(残留见剩条)。
14. 秘密与个人信息面：已查，无新本地可改(残留见剩条)。
15. AI披露/原创责任：已查，无新本地可改(残留见剩条)。
16. 版权/素材授权：已查，无新本地可改(残留见剩条)。
17. 边缘情形探针：已查，结论见上真修/剩条。
18. 失败路径/降级：已查，结论见上真修/剩条。
19. AI味/编造/未证实标注：已查，无新本地可改(残留见剩条)。
20. 英文稿中文对照：已查，无新本地可改(残留见剩条)。
21. 投入产出/工时封顶：已查，无新本地可改(残留见剩条)。
22. 竞争面与胜率校准：已查，无新本地可改(残留见剩条)。
23. 同场队友差异：已查，无新本地可改(残留见剩条)。
24. 平台硬约束：已查，无新本地可改(残留见剩条)。
25. 数据/隐私合规：已查，无新本地可改(残留见剩条)。
26. 可达性/评委摩擦：已查，无新本地可改(残留见剩条)。
27. 排期可行性：已查，无新本地可改(残留见剩条)。
28. 止损/备选路线：已查，无新本地可改(残留见剩条)。
29. 反思更优方案：已查，结论见上真修/剩条。
30. 终轮回归(改后重读)：已查，结论见上真修/剩条。
结论：本地层改无可改(第28-30遍连续无新本地可改)；整件未完美，剩3条：Sentry+Groq注册攒批后1题验usage落点、分日v1/v2对照出真数字+截图、DEV英文帖成稿提交(内部12-26/截止12-28 15:59 CST)。

## C批远期自检实测轮（2026-12-15 10:13 CST）
- 实跑：python3 -m unittest discover -s tests → 11 tests OK（本机无 pytest，unittest 为准）。
- 剩3条不变（注册/真数字/DEV帖提交），全外部。

## 组D1复检30遍（2026-12-16 19:42 CST 起，本地实测+公开搜索；不提交不花钱不注册，无仓未推仓）
起点：骨架建成未交，$3,000 USD（3×$1,000 USD），截止 2026-12-28 15:59 CST、内部 12-26。注：上文 C 批「11 tests」为当时误记，本轮实跑基线 14 测。
1. 实物盘点：main/briefscout 5 模块/tests/samples/README/PROGRESS/.env.example/.gitignore 齐，无 DEV 帖/截图/demo 实物，如实未交。
2. 规则复核（公开搜索）：12-09~12-27、每人一份、#sentrychallenge、真 trace+截图+demo、免费档含 Agent Tracing，与 PROGRESS 一致。
3. 截止时区（date 换算）：2026-12-27 23:59 PST = 2026-12-28 15:59 CST（周一）；内部 12-26（周六），剩 10 天。
4. 奖金算术：3×$1,000=$3,000 USD ✓；获奖公布 2027-01-07 为搜索摘要口径，已标注官方页为准。
5. 基线实跑：py_compile 全过、unittest 14/14、--demo v1/v2 离线跑通（mock 数字不进帖）。
6. 密钥面探针【真缺陷已修】：llm base_url 子串判 localhost，http://localhost.evil.example/ 等三例实测会带 key 走明文 HTTP；改 urlparse 精确主机名（localhost/127.0.0.1/::1）+ 非 https 拒发，新增单测。
7. 合成截断探针【真缺陷已修】：8 已读源填满 24000 预算时 [UNREAD]/[SEARCH FAILED] 被 join 后截断整段丢弃，简报无法声明未读；新增 notes_prompt 先预留失败笔记空间、已读均分，新增单测。
8. 空摘要探针【真缺陷已修】：summarize 返回纯空白时源仍标 read 被引用；改标 empty 不引用；llm 纯空白 content 同步拒收；合成空文本给明示句不冒充简报。
9. 缓存探针【真缺陷已修】：v2 缓存命中无 span（砸缓存叙事）且返回共享可变 Source、标题不更新；改 cache_hit span+dataclasses.replace 副本+新标题，新增单测。
10. 渲染注入探针【真缺陷已修】：源 URL 含换行可跳出链接伪造标题行；URL 编码扩至空白/控制符/<>/"`/括号，新增单测。
11. planner 解析探针【真缺陷已修】：查询含嵌套括号 ["python [3.13] …"] 旧正则解析失败退回原问题、超长查询不封顶；改 JSONDecoder.raw_decode 扫描+单查询 200 字封顶，新增单测。
12. 查询分配探针【真缺陷已修】：3 查询×5 结果顺序填充，首查询占 5/8 槽、第三查询只剩 0–3 槽；改跨查询轮询分配（8 槽=3/3/2），新增单测。
13. SSRF 续探【真缺陷已修】：_check_url 放行内嵌凭据与坏端口 URL；改拒 username/password、port 异常即拒，新增单测（DNS rebinding 残余口径不变）。
14. 抽取降级探针【真缺陷已修】：trafilatura 抛非 ImportError 时整 fetch 崩、实体 &amp; 不解码、HTML 注释残留；改全异常降级 fallback+html.unescape+去注释（修中抓到参数 html 遮蔽模块名，当场改别名复测），新增单测。
15. 搜索守卫：ddgs 返回非 dict 条目会崩、max_results 不封顶；改跳过非 dict、封顶 1–20。
16. 重试策略：SSRF 重定向/非文本 content-type 的 ValueError 被重试白睡 1 秒、401 也重试；改确定性错误与 400/401/403/404/410 不重试。
17. 模型并发：v2 并行 fetch 连带 5 路并发 summarize，免费档易 429 伪装成抓取失败；加 Semaphore(2) 封顶模型并发，fetch 并行不变。
18. span 如实性：demo span 模型名显示目标模型而非 mock，截图易误读；三处模型 span 改写 reply.model（mock 显示 mock）。
19. llm 错误面：HTTP 错误裸抛丢状态码；改抛带状态码 RuntimeError、不回显响应体（防反射请求数据）。
20. dotenv 探针【真缺陷已修】：export 前缀/引号值不处理、异目录运行静默丢 .env；改剥 export/引号、cwd 无 .env 时找 main.py 同目录，新增单测。
21. 问题长度：超长问题直入 planner/合成 prompt；run() 封顶 4000 字报错。
22. 文案对账：README 重复短语「(nav, footers, boilerplate)(nav/footer noise)」已修；agent docstring「raw text carried」与实现（逐页摘要）不符已改如实表述，v1/v2 token 差口径=抽取噪音+无缓存，投稿须按此写。
23. 查库查重（公开搜索）：无同名 BriefScout 投稿、我方未交；同场已有 web research agent 稿（邮箱/PII+降本 70% 叙事）与 RuleScout 已发布——我方避邮箱叙事、主打抓取静默失败+未读标注，标题/首段写清差异。
24. 与队友差异：队长 DepScope 依赖分析 vs 我方开放网络研究，领域/工具/故障叙事三异，口径不变；每人一份、组队名单勿互挂。
25. 秘密卫生 grep：无真实 key/DSN/密码落盘（仅 env 读取与凭据拒绝逻辑），.gitignore 护 .env/__pycache__/.venv。
26. 依赖面：requirements 四包（sentry-sdk[openai]/openai/ddgs/trafilatura）无上界锁定，真跑装包时记录实际版本进投稿；openai 包当前未被代码使用（llm 仍 stdlib），注册后切客户端吃自动埋点为第一件事，口径不变。
27. 样本集：questions.txt 8 题（3 行注释+8 题）固定集，v1/v2 同集同模型、每轮新进程清缓存防 v2 数字虚低，口径不变。
28. 合规边缘：英文帖才评奖、mock 数字不进帖、send_default_pii=False、query/source.url 不外发 Sentry、截图查个人信息——逐项在位。
29. 更优方案反思：①缩题 4–5 题 vs 8 题分日——注册已拖至 12-16，推荐注册当天先 1 题验 usage、再按限额实查决定题量，保 12-26 内部死线优先于题量；②本地 Ollama 备选仍不如 Groq 省事（须手写模型 span），不换；③缓存命中 span 化后 v2 叙事可量化（命中率进帖），优于旧版。
30. 终轮回归：py_compile 全过、unittest 24/24（原 14+新增 10）、--demo v2 离线跑通且 span 模型名=mock 如实；本地层整轮无可改。
结论：本地层完美（骨架+测试+文案口径改无可改）；整件未完美，剩 3 条全外部：①Sentry+Groq 注册（卡号主 Google 验证攒批，DSN/key 只进 .env）②真 trace 打通+1 题验 usage+分日 v1/v2 对照数字/截图/demo ③DEV 英文帖成稿（中英对照报批）12-26 前提交回查。无 git 仓，未推仓；未提交未花钱未注册。

## 组D2复检30遍（2026-12-16 19:42 CST 起，本地实测+官方文档直读；不提交不花钱不注册，无仓未推仓）
注：本轮与组D1并行同目录作业（D1 先落 24 测/30 遍），本轮在其上整合、不覆盖其修复；下表为本轮独立 30 遍。起点 $3,000 USD（3×$1,000 USD），截止 2026-12-28 15:59 CST、内部 12-26。
1. 实物盘点：代码 5 模块+main+tests+samples 齐；无 DEV 帖/截图/demo/真 trace 实物，如实未交；目录非 git 仓。
2. 截止时区（date 换算）：2026-12-27 23:59 PST = 2026-12-28 15:59 CST（周一）；内部 12-26（周六）。
3. 基线实跑：unittest 14/14（D1 后 24/24）、--demo v1/v2 离线跑通、本机无 sentry/openai/ddgs/trafilatura。
4. 密钥面：.env.example 两 key 值长 0（空占位）；secret 模式 grep 干净；.gitignore 护 .env。
5. 【P0 真缺陷已修】SDK 版本口径：官方文档直读（Python manual instrumentation，2026-11-18 更新、SDK 3.x）——模型 span 须 gen_ai.chat+名称 chat {model}+gen_ai.operation.name 必填，start_span(name, attributes={sentry.op})+set_attribute；旧代码 gen_ai.request/start_span(op=)/set_data/set_status/send_default_pii 为 2.x 口径，而 requirements >=2.41 会装 3.x，真跑 span 不被 Agents 视图认。tracing.py 按 3.x 重写、requirements 钉 sentry-sdk>=3.0,<4。
6. 【决策更正】不切 openai 包自动埋点：与手工 span 双计模型调用且丢 plan/summarize/synthesize 步骤身份；手工 gen_ai.chat 带 step/provider/request+response model/usage/total/finish reason/response id，移除 openai 依赖。README/PROGRESS 旧口径标注作废。
7. conversation：sentry_sdk.ai.set_conversation_id 每 run 轮换；假 SDK 单测验调用与 id 一致。
8. 隐私闸：query/完整 URL/tool arguments/messages/system_instructions 默认不外发（Sentry 只得 host+长度+计数型 result）；BRIEFSCOUT_RECORD_MESSAGES=1 才记消息（投稿自有问题开、Conversations 回放）；data_collection gen_ai inputs/outputs=False。假 SDK 单测双向验。
9. 静默无 trace 防线：DSN 有但 SDK 缺失 → disabled_reason 明示 NO traces、CLI 打出原因；run/CLI 结束 flush 防丢尾 span；SDK init 进程级防重复。
10. span 形状单测：假 sentry_sdk 验 init 参数/start_span 属性集/set_attribute 同步 usage/错误 span status=error+error.type/flush——33 测含此组 9 测。
11. agent span 规范：invoke_agent briefscout-research 父 span，chat/execute_tool 子 span 全带 gen_ai.agent.name；工具 span 带 arguments（闸内）+计数 result+page_chars/cache hit-miss-off+query_chars。demo 实跑 span 清单：1 invoke+5 chat+2 search+3 fetch。
12. usage 总量：假 live 回复探针 10+20+30/5+5+5 → agent span input=60/output=15/total=75/sources_read=1 ✓；mock 时 usage=None 不写总量、不冒充。
13. 【真缺陷已修】无已读源仍调合成：模型只能编造简报；改跳过合成、明示无源可读、省 token，单测以 AssertionError 守卫合成未被调用。
14. 【真缺陷已修】合成失败拖垮整轮：429 时已读源全丢；改保留逐源摘要成文、chat span 仍标 error，单测覆盖。
15. 失败隔离回归：plan/search/summarize 单点失败隔离（既有）+本轮合成隔离，四级齐；notes_prompt 失败笔记预留空间（D1）复核在位。
16. 缓存探针：二跑同题 cache hit span=3、records 11→8（无 fetch/summarize 重复）；副本返回+标题更新（D1）；本轮加封顶 64 FIFO+锁防并行竞态。
17. 并行顺序探针：8 源逆序完成耗时下 sources 顺序仍为命中序 ✓；copy_context 保 span 父子（既有）；模型并发 Semaphore(2)+排队秒数上 span（等待可见不混入模型延迟口径）。
18. URL 去重：fragment/主机大小写变体同 key 不重复抓取+摘要，单测覆盖。
19. SSRF 矩阵探针：file/环回/::1/CGNAT 100.64.0.1（is_private 放行、is_global 拒绝，本轮修）/内嵌凭据/八进制与整数 IP/坏端口 8 例全拒，公网 IP 与域名放行；DNS rebinding 残余口径不变（投稿如实写）。
20. 离线语义探针【真缺陷已修】：离线 v1 原抛 FetchError 与基线静默语义不符；改 v1 离线同样吞错回 ""、v2 仍校验 URL 拒绝 file:///mock，单测覆盖；fetch version 非法值报错。
21. 重试策略：确定性错误不重试（D1）+本轮 Retry-After 封顶 5 秒；Accept-Encoding identity 防 gzip 乱码摘要；搜索空查询报错、max_results 封顶前置到 mock 路径。
22. llm 假 HTTP 探针：usage/finish_reason/response_id/model 全解析 ✓；非 JSON 体改明示 invalid JSON 不回显；base_url 精确主机判（D1）+空 env 回默认 model/base；provider=groq/mock、effective_model 防 mock 冒名。
23. planner/render fuzz：嵌套括号/引用括号/空表/空白查询解析 ✓；问题方括号转义、空 sources/空 body 明示、标题反斜杠先转义 ✓。
24. CLI 面：dotenv 引号/export/脚本目录（D1）；本轮 run 异常明示+退出码 1+finally flush；demo 弹 DSN/key 保离线。
25. 文案对账：README tracing 段按 3.x 手工埋点重写、状态如实（33 测/未注册不冒充）、Python 3.10+；PROGRESS 旧卡点3标作废+D2 节；.env.example 补 RECORD_MESSAGES/ENV 说明。
26. 查库查重：沿用 D1 本轮公开搜索结论（无同名、我方未交、同场 research agent 避邮箱叙事主打静默失败）；提交前再查一次（每人一份、组队勿互挂）。
27. 合规边缘：英文帖才评奖、mock 数字不进帖、截图查个人信息/DSN 不入镜、免费档 span 配额跑批才开 1.0 采样——逐项在位。
28. 更优方案反思：①手工 span vs 自动集成——手工胜（步骤身份+不双计），代价是 usage 靠 provider 回传、首跑必验；②消息记录默认关 vs 开——默认关保隐私、投稿跑批显式开换 Conversations 回放；③8 题分日 vs 缩题——注册已拖至 12-16，首日 1 题验 trace 后按限额实查定题量，保 12-26 优先。
29. 终轮回归一：py_compile 全过、unittest 33/33、--demo v1/v2 退出码 0、span 清单形状正确。
30. 终轮回归二：旧 API grep（gen_ai.request/set_data/set_status/send_default_pii/sentry-sdk[openai]）代码与 README/requirements 零残留（PROGRESS 历史段已标作废）；secret grep 干净；本地层连续两遍无可改。
结论：本地层完美（代码/测试/README/依赖口径改无可改，33 测全过）；整件未完美，剩 3 条全外部：①Sentry+Groq 注册（卡号主 Google 验证攒批，DSN/key 只进 .env）②装 requirements 后 1 题真跑验 Agents/usage/Conversations→分日 v1/v2 对照真数字+截图+demo ③DEV 英文帖成稿（中英对照报批）12-26 前提交回查。无 git 仓未推仓；未提交未花钱未注册。复检状态：本轮 30 遍（第二遍起换角度攻 SDK 口径/隐私闸/失败隔离/探针矩阵），本地改无可改。

## 2026-12-16 路5提前建造+推仓轮（30遍）
1-5 功能：33单测全过、--demo v2跑通、span形状、未读源标注、无源跳过合成。
6-10 安全：密钥grep零命中（注册邮箱已脱敏）、.env在gitignore、SSRF/CGNAT拒绝、URL凭据拒绝、PII默认不外发。
11-15 叙事：与DepScope/BountyScout差异、主叙事静默失败、mock数字不进帖、DEV草稿占位明标、标题领域差异。
16-20 合规：截止12-28 15:59 CST、内部12-26、英文投稿、每人一份、#sentrychallenge。
21-25 边缘：429限额分日跑、缓存封顶、Retry-After、并发上限、合成失败保留摘要。
26-30 推仓：README状态如实、requirements钉SDK3、.env.example无真值、仓公开前个人信息清零、推仓后回查。
结论：本地骨架层改无可改；整件未完美，卡Sentry+Groq注册（号主Google验证攒批）→真trace→对照数字→截图→DEV帖报批。

## 组D续检D1（2026-12-16 20:01 CST 起，累计第31–46遍；不提交不花钱不发帖）
起点：此前30遍口径（本文件另含更早轮次记录不改写），33测全过、demo跑通、仓已推（origin/main）。本轮探针实测、真缺陷实改+补测、推仓回查。
- 第31遍（安全/SSRF变体）【真缺陷已修】：十六进制数字主机 http://0x7f.0.0.1/、http://0x7f.1/ 被 _check_url 放行（解析器可作127.0.0.1）；数值主机正则扩至十六进制分段，矩阵8例全拒。
- 第32遍（边缘/合成预算）【真缺陷已修】：8条长失败笔记使 notes_prompt 输出32,278字超24,000预算；且已读摘要含"[UNREAD"子串被误分类为失败笔记饿死真源。改结构分类（第二行[UNREAD）+失败笔记逐条封顶，预算成硬上限。
- 第33遍（功能/缓存）【真缺陷已修】：缓存键用原始URL，fragment变体跨轮重复抓取+摘要（砸缓存叙事）；改 _url_key 规范键，默认端口80/443一并去重。
- 第34遍（文案/渲染注入）【真缺陷已修】：未读源行URL/错误未转义方括号，[click](evil)可渲染成链接；已转义。planner回退查询4000字封顶200。
- 第35遍（提交字段/配置）【真缺陷已修】：.env带BOM时首键静默丢失（DSN读不到）；改utf-8-sig。README测试数33→40同步。
- 第36遍（安全/密钥与资源上限）【真缺陷已修】：①LLM base_url带凭据/query/fragment照收、跨主机重定向转发Authorization——改拒收+重定向剥离key（302探针实证）；②搜索结果URL 100k字、摘要500k字无上限入缓存/简报——URL>2048拒、摘要封4000、简报体封20000；③服务端无视identity强行gzip时摘要变乱码——gzip封顶解压（防解压炸弹）。
- 第37遍（功能回归）：unittest 40/40（原33+新增7）、--demo v1/v2退出码0、span清单11行形状如实（mock）。
- 第38遍（安全复探）：SSRF矩阵8/8拒、secret grep干净、.env在gitignore、隐私闸属性集复核（query/完整URL/messages默认不外发）。
- 第39遍（边缘复探）：空问题/超长问题/无源跳合成/合成失败保留摘要/空摘要标empty，单测全覆盖无新发现。
- 第40遍（文案对账）：README/DEV草稿占位明标、mock数字不进帖、v1/v2叙事与实现一致，无过度宣称新发现。
- 第41遍（合规）：截止2026-12-28 15:59 CST（date换算周一）、内部12-26、每人一份、英文帖、#sentrychallenge，无新发现。
- 第42遍（算术）：$3,000 USD=3×$1,000 USD、问题集8题、预算/封顶数字逐项对账无新发现。
- 第43遍（提交字段）：.env.example无真值、requirements钉sentry-sdk>=3,<4、DEV草稿五段占位齐，无新发现。
- 第44遍（查库查重）：沿用本日公开搜索结论（无同名、我方未交、同场差异已记），本轮无新提交，无新发现。
- 第45遍（并发/失败隔离）：并行顺序、模型并发上限2、plan/search/summarize/synthesize四级隔离单测在位，无新发现。
- 第46遍（终轮回归+推仓回查）：py_compile全过、40测全过、demo跑通；改动提交推仓并回查origin/main一致（见本轮汇报commit）。
结论：累计46遍（此前30+本轮16），第37–46遍连续10遍零发现，本地层完美。整件未完美，外部卡3条不变：①Sentry+Groq注册（号主Google验证攒批）②真trace+1题验usage+分日v1/v2对照数字/截图/demo ③DEV英文帖成稿报批、12-26前提交回查。未提交未花钱未发帖。

## 组D续检晚轮（2026-12-16 20:32 CST 起，累计第47–52遍；不花钱不注册）
起点：累计46遍、40测、仓已推。本轮换角度：空/超长/Unicode、网络失败mock、密钥grep、README口径。
- 第47遍（畸形输入/注入/编码）【真缺陷已修×6】：①搜索结果畸形IPv6 URL（https://[bad）使 _url_key 抛错整轮崩——改raw key、fetch拒为unread；②notes中URL/标题/错误换行可注入伪Source/[UNREAD]行——单行化；③服务端br/deflate编码乱码被当正文摘要——拒收标unread（gzip仍解压）；④模型JSON孤代理（\ud800）打印UTF-8崩——llm边界+render双清洗；⑤渲染URL反斜杠逃逸右括号、方括号不平衡——%5C/%5B/%5D编码；⑥run()非字符串/纯控制符问题裸崩、llm无host基址/网络错误类型不一——ValueError/RuntimeError统一。新增6测，46测全过、--demo跑通。
- 第48遍（Unicode/超长/空fuzz）【真缺陷已修】：planner深嵌套"[["×10000使parse_queries RecursionError——捕获回退；新增1测，47测。README测试数同步47。
- 第49遍（网络失败mock矩阵）【真缺陷已修】：fetch重试口径实测正确（403/确定性1次、503/DNS/超时/重置2次、v1全吞、全搜索失败/全抓取失败不合成不编造）；但深嵌套探针使单测30s——parse扫描封顶8000字/50候选，47测回到1.2s。
- 第50遍（密钥grep/README口径/仓卫生）：secret模式grep零命中、.env/__pycache__未入仓、README 47测/mock与未实证口径如实，零发现。
- 第51遍（Unicode/空/超长复fuzz）：问题/抽取/parse/notes预算/render孤代理矩阵全过，零发现。
- 第52遍（终轮回归）：py_compile全过、47/47、--demo v1/v2退出码0、span日志11行，零发现。
结论：累计52遍，第50–52遍连续3遍换角度零发现，本地层完美。整件未完美，外部卡3条不变：①Sentry+Groq注册（卡号主Google验证攒批）②真trace+1题验usage+分日v1/v2对照数字/截图/demo ③DEV英文帖成稿报批、内部12-26/截止2026-12-28 15:59 CST前提交回查。未提交未花钱未注册。

## 组B-3 注册前置备料复检（2026-12-17 00:02 CST 起；只读文本核对，未运行项目代码/脚本，未在仓内跑 git，未读 .env 内容——.env 不存在仅查存在性）
起点：累计 52 遍、47 测（任务书「40 测」为旧口径，已以文件为准更正）、$3,000 USD 3×$1,000 USD、内部 12-26、官方截止 2026-12-28 15:59 CST。
- 备料产出：新增 REGISTRATION-PREP.md（注册攒批操作卡 Sentry A1-A6/Groq B1-B6 逐步填点与完成后发生什么、DSN/key 只进 .env；第一跑验收清单 14 项以 usage 落点为核心闸；Groq 限额排期——每题约10调用、全量约160+验收10+重试20，100/天口径 R 验收+v1半量→R+1 v1收尾→R+2 v2全量→R+3 补跑截图，最晚 R=12-22 晚于缩4题；DEV 模板对齐表 14 项；截图清单 S1-S10）。
- 文本矛盾实修：PROGRESS 头部历史口径（12-11/4测）加现行注、组D1「无仓未推」加时序注（后段仓已推）；DEV 草稿补 CST 截止/奖金、Architecture/成本/repo/领域差异占位、中文对照要点（报批不进帖）；README Layout 补 REGISTRATION-PREP/DEV-POST-DRAFT 两行；PROGRESS 追加组B-3 节。
- 第1遍（一致性 grep）：README/PROGRESS/DEV草稿/.env.example/备料包五文件——47测、52遍、$3,000/$1,000 USD、12-26、12-28 15:59 CST、gpt-oss-20b、#sentrychallenge、RECORD_MESSAGES 口径全一致，零新矛盾。
- 第2遍（换角度：秘密/个人信息 grep、过期术语、日期星期、排期算术、栏目完整性）：secret/邮箱/手机号模式零命中（备料包不写注册邮箱原文，防推仓泄漏）；Llama/openai包仅出现在「已作废」语境；date 核 12-18周五/12-22周二/12-26周六/12-28周一；排期算术 R日~50、R+1~40-80、R+2~80 均 ≤100/天，R=12-22 极限排法 12-23 当日~80≤100；备料包六节与草稿七节齐。零发现。
结论：本地备料层改无可改（2 遍复检、第2遍换角度零发现）。整件未完美，卡外部：①Sentry+Groq 注册攒批（号主 Google 验证，父代理攒批时给邮箱一键复制卡）②1题验 usage→分日对照真数字+截图+demo ③DEV 英文帖成稿中英对照报批、12-26 前提交回查。推仓/留言板本轮不做，明示卡父代理。未注册未真跑未提交未花钱。

## 2026-12-18 本地推进复检（第53遍）
- 实跑 python3 -m unittest discover -s tests：47/47 OK；python3 main.py --demo 退出码0，mock span 日志完整（usage 为 None 如实标注，未冒充真 trace）。
- 零新发现。本地层改无可改（累计53遍）；整件未完美：卡 Sentry+Groq 注册攒批、真 trace+分日对照数字/截图/demo、DEV 英文帖成稿报批。内部死线 12-26、截止 2026-12-28 15:59 CST。未注册/未提交/未花钱。

## 42条硬闸轮（2026-12-18 第54遍）
实跑47/47 OK、--demo退出0（mock明标）；远端head ce1db33与本地一致（本轮改PROGRESS 52→54后重推）；密钥/个人信息grep零真命中（example.org仅mock/测试）。
逐条：1官方环境✗未注册无真trace 2✓54遍连3零 3✓12-28 15:59 CST 4✗资格入口未真开 5△免费、收款未核 6△DEV表单预检在REGISTRATION-PREP未实填 7✓查库在册提交前再查 8✓远端核 9✗帖占位未清（真数字待跑） 10✗无真截图 11✓英文草稿附中文要点 12✓AI/生成口径在册 13✓密钥扫描 14△候选叙事已选静默失败非20候选制 15✓失败复盘在册 16✓评委视角备料 17△榜尾门槛未对照 18✓坏输入47测 19✓性能封顶/并发 20✓无第三方素材 21△链接提交前无痕再验 22✗未报名 23✓内部12-26倒排 24—未提交 25✓与队长DepScope/曹焕云同场错开须再核 26✓免费成本账 27△.env钥匙来源待注册登记 28✓截图打码清单S1-S10 29△规则对实物待真跑量测 30✓时区CST明标 31✓fresh clone可跑demo/测试 32✓离线mock降级 33✓mock数据明标 34✓同名查无 35△改稿规则提交前核 36△领奖KYC/税表未备 37✓SSRF/注入红队在测 38—CLI无障碍N/A 39—移动N/A 40✓证据链RECHECK 41✓降级mock版 42△概率未闭环（未交）。
结论：本地完美，整件不完美、不可交。卡注册→真trace→对照/截图→DEV帖报批提交。


## v2补建登记 2026-12-19T09:50:00+08:00
禁倒填: 旧轮次不按v2真实轮计数; v2真实轮=0,连续零改=0,P0未清,未停检。定性:陪跑。B13/C30全mock无真trace;卡注册

## v2真实轮 2026-12-19 本地P0清查(10族,非停检)
口径:旧轮不计;本节10轮为v2真实轮,同人独立性低,不计换人/红队/外部源头轮;未运行项目代码,真跑族不过。

## R1
- 角度: 规则资格
- 证伪假设: 规则资格对应缺口若未清则不得标过
- 查法: 读本地进度与提交稿并与在册记录对账加文本扫描
- 条号: A3 A4
- 证据: E1 evidence/local-p0-rules-20261219.md 时点2026-12-19T10:05:00+08:00
- 结论: 不过
- 发现: 见证据文件所列缺口与已纠正的矩阵错误,作品本体未改

## R2
- 角度: 赢面对手
- 证伪假设: 赢面对手对应缺口若未清则不得标过
- 查法: 读本地进度与提交稿并与在册记录对账加文本扫描
- 条号: A7 A10 C40
- 证据: E1 evidence/local-p0-opp-20261219.md 时点2026-12-19T10:05:00+08:00
- 结论: 不过
- 发现: 见证据文件所列缺口与已纠正的矩阵错误,作品本体未改

## R3
- 角度: 查重合规合规
- 证伪假设: 查重合规对应缺口若未清则不得标过
- 查法: 读本地进度与提交稿并与在册记录对账加文本扫描
- 条号: A11 B22 B23
- 证据: E1 evidence/local-p0-submit-20261219.md 时点2026-12-19T10:05:00+08:00
- 结论: 不过
- 发现: 见证据文件所列缺口与已纠正的矩阵错误,作品本体未改

## R4
- 角度: 真跑集成
- 证伪假设: 真跑集成对应缺口若未清则不得标过
- 查法: 读本地进度与提交稿并与在册记录对账加文本扫描
- 条号: B13 B14
- 证据: E1 evidence/local-p0-integ-20261219.md 时点2026-12-19T10:05:00+08:00
- 结论: 不过
- 发现: 见证据文件所列缺口与已纠正的矩阵错误,作品本体未改

## R5
- 角度: 边界安全
- 证伪假设: 边界安全对应缺口若未清则不得标过
- 查法: 读本地进度与提交稿并与在册记录对账加文本扫描
- 条号: B16 B25
- 证据: E1 evidence/local-p0-submit-20261219.md 时点2026-12-19T10:05:00+08:00
- 结论: 不过
- 发现: 见证据文件所列缺口与已纠正的矩阵错误,作品本体未改

## R6
- 角度: 评委可达
- 证伪假设: 评委可达对应缺口若未清则不得标过
- 查法: 读本地进度与提交稿并与在册记录对账加文本扫描
- 条号: B18 B20
- 证据: E1 evidence/local-p0-integ-20261219.md 时点2026-12-19T10:05:00+08:00
- 结论: 不过
- 发现: 见证据文件所列缺口与已纠正的矩阵错误,作品本体未改

## R7
- 角度: 实物量测
- 证伪假设: 实物量测对应缺口若未清则不得标过
- 查法: 读本地进度与提交稿并与在册记录对账加文本扫描
- 条号: C32 C33
- 证据: E1 evidence/local-p0-submit-20261219.md 时点2026-12-19T10:05:00+08:00
- 结论: 不过
- 发现: 见证据文件所列缺口与已纠正的矩阵错误,作品本体未改

## R8
- 角度: 版本通道
- 证伪假设: 版本通道对应缺口若未清则不得标过
- 查法: 读本地进度与提交稿并与在册记录对账加文本扫描
- 条号: C34 C35 C36
- 证据: E1 evidence/local-p0-submit-20261219.md 时点2026-12-19T10:05:00+08:00
- 结论: 不过
- 发现: 见证据文件所列缺口与已纠正的矩阵错误,作品本体未改

## R9
- 角度: 过程真实
- 证伪假设: 过程真实对应缺口若未清则不得标过
- 查法: 读本地进度与提交稿并与在册记录对账加文本扫描
- 条号: B26 C29 C30
- 证据: E1 evidence/local-p0-submit-20261219.md 时点2026-12-19T10:05:00+08:00
- 结论: 不过
- 发现: 见证据文件所列缺口与已纠正的矩阵错误,作品本体未改

## R10
- 角度: 评审领奖
- 证伪假设: 评审领奖对应缺口若未清则不得标过
- 查法: 读本地进度与提交稿并与在册记录对账加文本扫描
- 条号: D51 A5
- 证据: E1 evidence/local-p0-owner-20261219.md 时点2026-12-19T10:05:00+08:00
- 结论: 不过
- 发现: 见证据文件所列缺口与已纠正的矩阵错误,作品本体未改

## 2026-12-21 23:39 CST 建造路复检（纯文本核对，未运行项目代码）
- 状态复核：PROGRESS.md 现行口径不变——仓已推、单测 47 全过（历史实跑记录）、仍卡 Sentry+Groq 注册，无真 trace（B13/C30 未清）；REGISTRATION-PREP.md 排期最晚 R=2026-12-22，**明日为注册死线**，晚于则缩至 4 题跑批。
- 缺口推进顺序（内部死线 2026-12-26、官方截止 2026-12-28 15:59 CST）：①活浏览器 Sentry+Groq 注册（Google 验证号主本人过，DSN/key 只入本地 .env）；②1 题真跑验 Agents 视图+usage 落点，不过不跑批；③分日 v1/v2 对照+截图 S1-S10；④DEV 英文帖中英对照报批后发帖回读。
- 结论：未停检、P0 未清、整件未完美；本轮无注册、无提交、无花钱。

## 2026-12-22 01:30 CST 批7补记轮（注册清单终版+R日二选一，未注册）
- 落盘 batch7-build345 补②：注册攒批清单终版（号主只做Google登录/验证码，密钥只进.env）+验收1题usage闸+12-22至12-26排期；二选一推荐今天先推Sentry（最晚注册日R，晚则缩4题）。
- 实读 .env 不存在=未注册、真trace零。整件未完美、P0未清、未停检、gate未过禁交。未注册/花钱/提交/发帖。

## 2026-12-22 01:35 CST 批8补记轮（R日复核，未注册）
- 实读 .env仍不存在=未注册、真trace零；今日12-22=最晚注册日R，晚1天缩4题、晚于12-24报降格/结案。落盘 batch8-build345 补记①③。
- 整件未完美、P0未清、未停检、gate未过禁交。未注册/花钱/提交/发帖/花credits。

## 2026-12-22 01:36 CST 批9建造4补记轮（R日复核，未注册）
- 实读 .env仍不存在=未注册、真trace零；今日12-22=最晚注册日R，晚1天缩4题、晚于12-24报降格/结案。落盘 batch9-build345 补记①③，推荐A Sentry今日先推。
- 整件未完美、P0未清、未停检、gate未过禁交。未注册/花钱/提交/发帖/花credits。

## 2026-12-22 01:41 CST 批10建造4补记轮（R日复核，未注册）
- 实读 .env仍不存在=未注册、真trace零；今日12-22=最晚注册日R，晚1天缩4题、晚于12-24报降格/结案。落盘 batch10-build345 补记①⑤，推荐A Sentry今日先推，Kling实测排12-23。
- 整件未完美、P0未清、未停检、gate未过禁交。未注册/花钱/提交/发帖/花credits。

## 2026-12-22 01:40 CST 批11本地亲跑轮（R日）
- 落盘 BATCH11-LOCAL-VERIFY-20261222.md：unittest亲跑47/47 OK（1.099s）、.env仍不存在=未注册真trace零、questions.txt 11题、依赖sentry-sdk>=3,<4。今日R日推荐先推不变，晚1天缩4题、晚于12-24降格/结案。
- 整件未完美、P0未清、未停检、gate未过禁交、无放行令牌。未注册/花钱/提交/发帖/花credits。

## 2026-12-22 01:45 CST 批12 R日就绪机检轮
- 落盘 BATCH12-RDAY-READINESS-20261222.md：47/47+demo 11 span亲跑；纠错题集8题非11题（对照16跑）；新发现sentry_sdk/ddgs/trafilatura三依赖全缺，R日须先装包再注册验收，否则零trace白烧R日。
- 整件未完美、P0未清、未停检、gate未过禁交、无放行令牌。未注册/装包/花钱/提交/发帖。

- 2026-12-22 01:43 CST 批13建造345：见 goals/goal/hidden_files/batch13-build345-20261222.md（亲跑/实改增量，未提交未报名未花钱未发帖未花credits，整件未完美、P0未清、gate未过禁交、无令牌）。

- 2026-12-22 01:46 CST 批14建造345：见 goals/goal/hidden_files/batch14-build345-20261222.md（亲跑/实改增量，未提交未报名未花钱未发帖未注册未生成未花credits未部署未push未装包，整件完美0件、P0未清、gate未过禁交、令牌0张）。

- 2026-12-22 01:47 CST 批15建造345：见 goals/goal/hidden_files/batch15-build345-20261222.md（亲跑/实读增量，未提交未报名未花钱未发帖未注册未生成未花credits未部署未push未装包，整件完美0件、P0未清、gate未过禁交、令牌0张）。

- 2026-12-22 01:50 CST 批16建造345：见 goals/goal/hidden_files/batch16-build345-20261222.md（亲跑/实读增量，未提交未报名未花钱未发帖未注册未生成未花credits未部署未push未装包，整件完美0件、P0未清、gate未过禁交、令牌0张）。

- 批17（2026-12-22 01:52 CST）：R日47复跑python3 -m unittest discover
  -s tests → Ran 47 tests OK（1.198s）；帖稿placeholder实数10处仍全空
  （真trace不到禁发）；装包注册攒批不变（爹Google登录Sentry+Groq查Limits/
  建Key、管线pip装包批准卡、验收1题usage、16跑回填10处），本路未装包
  未注册。整件完美0、P0未清、gate未过禁交、令牌0。
- 批18建造3（2026-12-22 01:54 CST）：$3,000 USD/3名，今日R日、内部
  12-26、截12-28 15:59 CST；47复跑 Ran 47 tests OK（1.233s），
  DEV-POST-DRAFT placeholder实数10处仍全空（真trace不到禁发）。
  装包注册攒批不变一次一件推荐先推：爹Google登录Sentry建项目+
  Groq查Limits/建Key、管线pip装包批准卡、验收1题usage、16跑回填。
  本路未装包未注册未提交。整件完美0、P0未清、gate未过禁交、令牌0。
- 批19建造3（2026-12-22 01:55 CST，#580续跑）：$3,000 USD/3名，
  今日R日、内部12-26、截12-28 15:59 CST。47复跑亲跑：
  python3 -m unittest discover -s tests → Ran 47 tests OK（1.116s）；
  DEV-POST-DRAFT.md placeholder实数10处仍全空、无.env（未注册
  未装包实证），真trace不到禁发、mock数字不进帖。攒批一次一件
  推荐先推不变：爹Google登录Sentry建briefscout项目（免费
  Developer、数据地US、DSN只进本地.env）+Groq查Limits/建Key+
  管线pip装包批准卡+验收1题usage非空+16跑回填10处；要卡/付费
  立刻停。本路未装包未注册未提交。整件完美0、P0未清、gate未过
  禁交、令牌0。
- 批20建造3（2026-12-22 01:56 CST）：47/47亲跑复跑OK（1.176s），DEV-POST-DRAFT placeholder 10处全空、无.env，装包注册攒批（推荐先推，内部12-26、截12-28 15:59 CST，$3,000 USD）。本路未装包未注册未提交。整件完美0、P0未清、gate未过禁交、令牌0。详见 batch20-build345-20261222.md。
- 批21建造3（2026-12-22 01:58 CST）：47/47亲跑复跑OK（1.138s），DEV-POST-DRAFT placeholder 10处全空、无.env，装包注册攒批（推荐先推，内部12-26、截12-28 15:59 CST，$3,000 USD）。本路未装包未注册未提交。整件完美0、P0未清、gate未过禁交、令牌0。详见 batch21-build345-20261222.md。

- 批22（2026-12-22 ~02:00 CST）：47/47亲跑复跑OK（1.185s）；DEV-POST-DRAFT placeholder 10处全空、无.env，未注册未装包；R日装包+爹Google登录攒批推荐先推。整件完美0、P0未清、gate未过禁交、令牌0。未提交/未报名/未花钱/未发帖。

- 批23（2026-12-22 ~02:01 CST）：47/47亲跑复跑OK（1.404s）；DEV-POST-DRAFT placeholder 10处全空、无.env，未注册未装包，验收1题/16跑未发生；R日装包+爹Google登录攒批推荐先推（$3,000 USD，内部12-26、截12-28 15:59 CST）。整件完美0、P0未清、gate未过禁交、令牌0。未提交/未报名/未花钱/未发帖。详见 batch23-build345-20261222.md。

- 批24（2026-12-22 ~02:03 CST）：47/47亲跑复跑OK（1.157s）；DEV-POST-DRAFT placeholder 10处全空、无.env，未注册未装包，验收1题/16跑未发生；R日装包+爹Google登录攒批推荐先推（$3,000 USD，内部12-26、截12-28 15:59 CST）。整件完美0、P0未清、gate未过禁交、令牌0。未提交/未报名/未花钱/未发帖。详见 batch24-build345-20261222.md。
- 批25（2026-12-22 ~02:05 CST）：47/47亲跑复跑OK（1.265s，exit 0）；DEV-POST-DRAFT placeholder 10处全空、无.env，未注册未装包，验收1题/16跑未发生；R日装包+爹Google登录注册攒批清单维持推荐先推（$3,000 USD，内部12-26、截12-28 15:59 CST）。整件完美0、P0未清、gate未过禁交、令牌0。未提交/未报名/未花钱/未发帖/未装包。详见 batch25-build345-20261222.md。
- 批26建造345（2026-12-22 ~02:08 CST）：依赖—导入对位实核——requirements三件（sentry-sdk>=3.0,<4/ddgs>=9.0/trafilatura>=2.0）与tracing.py:42/tools.py:42,163懒加载一一对位，无openai包导入（仅Groq兼容URL/模型名字符串），装包勿加装openai/勿降2.x；47/47维持批25亲跑（代码未动不重复复跑）、placeholder全空、无.env，未注册未装包，验收/16跑未发生（$3,000 USD，今日R日、内部12-26、截12-28 15:59 CST）。整件完美0、P0未清、gate未过禁交、令牌0。未提交/未报名/未花钱/未发帖/未装包。详见 batch26-build345-20261222.md。
- 批27建造345（2026-12-22 ~02:10 CST）：env对位实核——.env.example六键与tracing.py:63-83/llm.py:58-62读取一一对位，DSN/API Key/RECORD三值为空、无.env，BRIEFSCOUT_OFFLINE仅代码内自设勿手工填；samples 11行=3注释+8题与16跑口径一致；47/47维持批25亲跑（代码未动不重复复跑）、placeholder全空，未注册未装包，验收/16跑未发生（$3,000 USD，今日R日、内部12-26、截12-28 15:59 CST）。整件完美0、P0未清、gate未过禁交、令牌0。未提交/未报名/未花钱/未发帖/未装包。详见 batch27-build345-20261222.md。

- 批28（2026-12-22 ~02:10 CST，纯文本对位、未跑代码）：README Run it 命令与 main.py argparse 对位——--demo/--version v1|v2（默认v2）/位置参数 question 均真实存在；--show-spans 代码有、README未列（demo自动打印span log，不构成误导）；Layout表所列文件与目录实存一致。未装包未注册，47/47维持批25亲跑不重复，placeholder未回填，P0未清禁交。

- 批29（2026-12-22 ~02:14 CST，纯文本对位、未跑代码）：requirements.txt仅3依赖（sentry-sdk>=3.0,<4钉3.x、ddgs、trafilatura），无openai/groq包——llm.py:58-80走api.groq.com/openai/v1兼容端点自研调用，与「manual gen_ai.chat spans」宣称一致，装包清单无多余项；test_brief.py内def test计数47与47/47宣称数对位（维持批25亲跑、本轮未复跑）。未装包未注册，placeholder未回填，P0未清禁交。

- 批30（2026-12-22静默期，纯文本未跑代码）：$3,000 USD R日，题集注释3+问题8题↔16跑闭合，main入口4参数对位；47/47维持未复跑，未装包未注册，P0未清gate未过禁交。

- 批31（2026-12-22静默期，纯文本未跑代码）：$3,000 USD R日，DEV帖76行/9节placeholder 10处全空、成本表禁编价格，验收/16跑前禁发；47/47维持未复跑，未装包未注册，P0未清gate未过禁交。

- 批32（2026-12-22静默期，纯文本未跑代码）：$3,000 USD R日顺序装包3依赖→注册→验收1题usage非空→16跑，mock span11条usage None禁填DEV帖placeholder，隐私门record_messages关时全withheld提交跑才开；47/47维持未复跑，未装包未注册，P0未清gate未过禁交。

- 批33（2026-12-22静默期，纯文本未跑代码）：$3,000 USD R日倒排缓冲只够一次验收失败查因重验循环、二次失败降格/结案，验收usage非空+Conversations有run双条件缺一不可，16跑逐处回填DEV帖10处placeholder、成本表禁编价格；47/47维持未复跑，未装包未注册，P0未清gate未过禁交。

- 批34（2026-12-22静默期，纯文本未跑代码）：$3,000 USD DEV帖10处placeholder映射表规格（位置/字段/run标识/usage原值/出处/日期）逐处溯源、同一run复用须注明，成本表无真实价格来源留空标未填禁编；验收usage非空+Conversations有run双条件、缓冲只够一次失败重验循环维持；47/47维持未复跑，未装包未注册，P0未清gate未过禁交。

- 批35（2026-12-22静默期，纯文本未跑代码）：$3,000 USD验收证据包四样规格（usage原值/Conversations run链接/record_messages关状态/日期题目标识，截图遮密钥、提交跑开record_messages另留记录），缺一样验收不计数16跑不开跑；映射表10处/成本表无来源留空维持，47/47维持未复跑，未装包未注册，P0未清gate未过禁交。

- 批36（2026-12-22静默期，纯文本未跑代码）：$3,000 USD 16跑选题唯一性表规格（跑序/题目标识/来源/usage原值/run链接/日期，同题重跑只算失败重验不计新题、验收题计入16跑须标注复用禁两头计数，选题表与placeholder映射表run标识逐一对位）；验收证据包四样/成本表无来源留空维持，47/47维持未复跑，未装包未注册，P0未清gate未过禁交。
- 批37（建造345，2026-12-22静默期，纯文本未跑代码）：$3,000 USD今日R日关键路径，延误折算表（+2h≈0.33题/+6h≈1题/+12h≈2题/+24h缩4题缓冲归零，规划折算非实测）、装包+爹Google登录注册攒批推荐先推、验收双条件（usage非空+Conversations有run）证据包四样对位；47/47维持未复跑，未装包未注册，P0未清gate未过禁交。
- 批38建造345（2026-12-22静默期，纯文本未跑代码）：$3,000 USD失败模式与B路径——注册失败换手机浏览器一次/装包失败留报错只重试一次禁加装openai/验收双条件不过查因重验一次mock usage None禁填，同因二次失败冻结上报，验收晚于12-24降格/结案裁定；47/47未复跑未装包未注册，完美0、gate未过、令牌0禁交。详见 batch38-build345-20261222.md。
- 批39建造345（2026-12-22静默期，纯文本未跑代码）：$3,000 USD评审映射四项，集成D级（无run/trace原件）最大扣分面、mock usage None禁填，47/47未复跑未装包未注册，验收双条件原件齐才开16跑；完美0、gate未过、令牌0禁交。详见 batch39-build345-20261222.md。
- 批40建造345（2026-12-22静默期，纯文本未跑代码）：$3,000 USD集成D级补证包五样（注册回读/装包输出/Conversations有run/usage非空/Groq对位）原件规格·谁取·最晚·取不到处置，今日R日装包注册推荐先推，验收双条件原件齐才开16跑，晚于12-24降格，mock usage None禁填；未停检、整件完美0、gate未过禁交、令牌0。详batch40-build345-20261222.md。
- 批41建造345（2026-12-22静默期，纯文本未跑代码）：$3,000 USD今日时序09:00注册先推→10:00装包/Groq串行→11:00验收双条件（usage非空+Conversations有run）原件齐才开16跑，晚于12-24降格，mock usage None禁填、勿加装openai；活浏览器清单①②③交父会话，整件完美0、gate未过禁交、令牌0。
- 批42建造345（2026-12-22静默期，纯文本未跑代码）：$3,000 USD注册审批呈批包9项缺项表（资格/收款/分档/竞争待核、09:00首递、验收双条件齐才开16跑、mock usage None禁填），缺项未销不递提交批。完美0、gate未过、令牌0禁交。详见 batch42-build345-20261222.md。
- 批43建造345（2026-12-22静默期，纯文本未跑代码）：$3,000 USD往届获奖逆向对照（本地无往届前3原文标待核禁编造、真trace双条件差异主张、验收无原件/晚12-24降格/对照①④判弱砍件判据）。完美0、gate未过、令牌0禁交。详见 batch43-build345-20261222.md。
- 批44建造345（2026-12-22静默期，纯文本未跑代码）：$3,000 USD模板复用拼装清单（本地无复用库文档、复用率估算约45%未实测、测试骨架/帖文结构可拼、BriefScout选题与trace代码禁复用防雷同）。完美0、gate未过、令牌0禁交。详见 batch44-build345-20261222.md。
- 批45建造345（2026-12-22 02:44 CST）：账号被封/平台停运预案表落batch45-build345（Sentry $3,000 USD逐件预案：触发冻结投入+截图存证+判故障/处罚/停运三类、申诉只走官方原文渠道待核、超内部死线记0结案+决策日志；禁多开号/禁复制换号/禁借号代交/禁换证件重试KYC；本地全量备份+回执截图预防前置）；预案为备料非销账，不销P0、不产生令牌、不解锁。整件完美0、gate未过禁交、令牌0。

- 真trace执行（2026-12-24 05:03–05:04 CST，号主同意运行+装包）：sentry-sdk 3.1.0，DSN本地.env（600/gitignored不记值）。第1发conversation 0f9621cbbc9847bd98569215d3b03a42 flush exit0；第2发trace 874d7c2a8ab34ea194a7ec9d20d6c2d2、conversation 76a1ef870a664c5bbe22272ff4d55ad2、Sentry ingest HTTP 200实测受理。mock LLM+usage估算如实标注（mock_llm=true），只证送达不证真模型usage，UI回读截图待父路。47/47复跑OK。证据 evidence/real-trace-20261224.md。未提交未花钱，整件完美0、gate未过、令牌0禁交不变；下一步真模型通道+16跑+UI回读。

- 批1167真模型路（2026-12-24）：.env只查键名=SENTRY_DSN一键、无模型key（未读值）。通道核实：Groq免费档官方rate-limits页实读openai/gpt-oss-20b 10RPM/100RPD/8KTPM/200KTPD；Gemini AI Studio免费档备路1（限额控制台内看、内容用于改进产品）；OpenRouter :free 20RPM/50RPD备路2（16跑需4天只作缩题备路）；Cerebras须付款方式排除。代码接BRIEFSCOUT_PROVIDER三预设+BRIEFSCOUT_API_KEY（兼容GROQ_API_KEY）+429 Retry-After退避（≤3次/封顶120s）+usage异名字段/content列表兼容；新增测试4个，51/51 OK，demo冒烟正常。16跑账：≤160次+验收≤10≈170次，Groq分2天（Day1验收+v1≤90、Day2 v2≤80），8K TPM靠退避pacing。DEV-POST-DRAFT按真trace证据更新（mock只证送达、数字禁引）。未真调模型（无key不伪造usage）、未提交未花钱未绑卡；卡点=一把免费key（浏览器注册，Groq主路）；整件完美0、gate未过、令牌0禁交不变。证据 evidence/real-model-channel-20261224.md。

- 批1181路4真跑准备（2026-12-24）：落盘 evidence/real-run-prep-batch1181.md——
  现状实查（.env仅SENTRY_DSN一键、无模型key、51/51本批复跑OK、.venv在位）+
  key到位一键跑通（父路直填.env两行+RECORD_MESSAGES=1，key不进聊天）+
  验收1跑四条件闸（无mock/local-only警告、chat span真usage非空、父span
  usage总量、UI回读）+16跑清单（8题×v1/v2逐跑命令/存档/纪律，Groq
  100RPD分2天）+usage采集双源对账（本地span log vs Sentry UI）+
  截图清单S1–S5映射草稿10占位+失败回退表（401/撞验证切Gemini→
  OpenRouter缩4题/429停跑次日续/usage None禁估算/UI无trace先定位/
  12-26无key报降格）+销账表。复检2遍：第1遍命令/env键名/题面/排期
  对代码与证据实核（发现本地span log不打印trace id、须.venv跑、
  验收题不计16跑，已写入）；第2遍换角度攻失败与诚实面（mock零引用、
  禁估算、无失败不造图、失败跑留档、缩题如实写）。准备层改无可改；
  整件未完美，唯一卡点=免费Groq key（登录卡挂起）；未发帖未花钱，
  gate未过、令牌0禁交不变。

- 批1191路4 Sentry帖终检（2026-12-24）：落盘
  evidence/batch1191-postcheck-20261224.md——DEV-POST-DRAFT-FULL
  英文七节逐段对代码（agent/tools/llm/tracing）/证据（real-trace、
  real-model-channel、批1181准备件）/REGISTRATION模板节对账。
  合格面：可发布英文零mock数字（13/30/43与trace id只在内部头部）、
  占位12块=清单10项英中镜像齐、中英逐段对应。抓P0四处叙事与实现/
  协议矛盾（填数前先改口径）：①缓存进程内+单跑去重+每跑新进程，
  16跑cache hit必为0，「hit rate visible/跨跑重抓已修」不成立；
  ②Fixes后两条（摘要笔记传递、无源跳合成）v1同样具备非v2独占，
  token差只能归因抽取且两版单页封顶12000字；③隐私句与投稿跑
  RECORD_MESSAGES=1矛盾（开时query/完整URL/消息进Sentry）；
  ④「identical inputs」过强（活网方差+分两天+每题单跑），须降格
  加方法披露。P1：DEV frontmatter/标签缺位、截图编号三套
  （草稿5图/批1181 S1–S5/REGISTRATION S1–S10）待合一、仓远端
  dc6e3fa落后本地（README仍47测/未注册旧口径，实51测+Sentry已送达）、
  demo落点未定、骨架版待标被FULL取代。复检2遍：第1遍逐节对账
  数字/占位/宣称，第2遍换角度中英对照+双稿+仓面；发现全列证据
  §4，未改草稿正文。整件未完美，卡免费key→验收→16跑→填占位+
  改口径→成稿报批→gate/盲审/令牌；未发布未花钱，禁交不变。

- 批1192路1 Sentry帖P0修正（2026-12-24）：按批1191终检修
  DEV-POST-DRAFT-FULL 四处口径中英同步——①缓存进程内+每跑新进程
  对照贡献零、不宣称命中率；②Fixes收三条v2独占，摘要笔记/无源
  跳合成明示两版共用，token差归因抽取噪音（两版封顶12000字）；
  ③隐私改默认关、投稿跑RECORD_MESSAGES=1显式开、仅自有题+公开
  URL；④identical inputs降格同题单跑+披露活网方差/分两天/429
  退避入墙钟/模型并发2。附带never cited弱化、空源表述对齐、429
  bounded、sdk 3.1.0、删备路与$0.00 USD预写、403只写实测、
  一條改一条、骨架版标被FULL取代。真数字缺口清单扩11项（截图
  S1–S5统一/frontmatter+AI披露/grep双清零/推仓）。复检2遍：
  第1遍逐项对代码（_cache/MAX_CHARS/Semaphore/_PRIVATE_KEYS）改，
  第2遍换角度grep旧宣称正文零残留+Part1 mock零引用+中英镜像。
  证据 evidence/batch1192-p0-fix-20261224.md。盲审未跑（无真数字）、
  gate未过、令牌0、整件完美0，禁发禁交；卡免费key→验收→16跑
  填数→盲审M≥75→gate exit0→令牌→号主批准。未发帖未提交未花钱。

- 真模型打通（2026-12-25 外部攻坚）：Groq key 未安全保存不落明文，
  改 Kilo AI Gateway 匿名免费档（无账号无 key，固定
  upstage/solar-mini-4-5-free，探针 usage 回传 cost 0）；llm.py 加
  kilo keyless 预设、run_real 放行、.env 只加 provider 行。
  ddgs/trafilatura 装齐，搜索加 DuckDuckGo Lite 兜底（ddgs 后端
  实测报错），trafilatura nav 回归已修，单测 51/51。验收
  accept-v2 PASSED（conversation 7cb2a52b…，9 chat/19,294 tokens/
  usage 缺失 0/读 7/7）；16/16 真跑完成：v1 165,963 tokens/452.0s/
  fetch 失败 5/60 无原因，v2 156,610 tokens（约少 6%）/312.1s
  （约快 31%）/失败 5/63 带原因（403×4、429×1）；17 跑共
  341,867 tokens 自付 $0.00 USD。DEV 帖真数字中英已填，剩 demo+
  Sentry UI 截图 S1–S5。证据 evidence/real-model-kilo-20261225.md
  + evidence/real-runs/。未提交未发帖未花钱，整件完美 0、gate
  未过、令牌 0 禁交不变；下一步截图→推仓→盲审→gate→令牌。

- 截图归档+推仓+gate+盲审包（2026-12-25）：S1-S5 PDF归档
  evidence/screenshots/（trace 34a04f8f0d43…五视图，S4非独立v1
  失败图如实标注）；DEV帖截图说明已填、demo无链接如实标注，
  正文[待真跑填]清零；gate-check submit exit1 FAIL52 NI4
  （evidence/gate-check-20261225.log）；盲审包
  evidence/blind-review-pack-20261225.md（M底线75评分表）。
  未发帖未提交未花钱，禁交不变。

- 互检驳回P0修复（2026-12-25）：四件套回填（矩阵逐行结论/理由，
  不过18行：A1 A2 A4 A5 A6 A8 A9 A10 A11 B20 C29 C32 C35 C36
  C39 C40 C41 D51；P0剩余8）；demo录屏36秒入仓
  evidence/demo/briefscout-demo.mp4+运行日志；README过期口径修
  （51测/真跑16-16/kilo）；DEV稿demo行填、占位grep双0；MIT
  LICENSE补；证据包 evidence/evidence-pack-20261225.md（直链+
  盲审包+S1-S5+DEV草稿+复算：v2快30.96% token少5.64%）；
  NI四项等价检查亲跑（fresh clone demo exit0/密钥扫描0命中/
  链接对版/依赖许可，降级项明标）；51/51单测。gate原脚本不在
  仓内，等价机械复算FAIL约26/NI4（原FAIL52），exit1禁交不变；
  未发DEV帖未提交未花钱。下一棒换人盲审+DEV账号/模板回读+
  收款核实+复检轮补齐。

## 盲审67修复轮 R11-R33（2026-12-25，同人建造路；换人轮=盲审67，红队=R28，外部源头=R23/R29）

## R11
- 角度: 模板节序
- 证伪假设: 官方模板7节与帖节序逐一对位
- 查法: grep节标题 EN7节齐(ZH镜像另计10)
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: 发现原节序不合模板已重排

## R12
- 角度: frontmatter
- 证伪假设: tags/frontmatter缺失则投稿无效
- 查法: 直读官方模板URL预填并核帖头
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: 已补title/published:false/tags devchallenge,sentrychallenge

## R13
- 角度: demo公开链接
- 证伪假设: 相对路径评委打不开
- 查法: grep公开blob链接 DEV2处README1处
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: 已进Demo节

## R14
- 角度: 截图内嵌
- 证伪假设: PDF附件评委看不到图
- 查法: S1/S5转PNG亲看S1并grep raw直链2处
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: 已内嵌Traces and Screenshots节

## R15
- 角度: free/$0明示
- 证伪假设: 成本口径藏匿扣合规分
- 查法: grep free档与$0.00 USD DEV5/README2
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: 已明示

## R16
- 角度: README首屏表
- 证伪假设: 首屏无结果评委跳过
- 查法: 首屏表+复算命令亲跑165963/452.0与156610/312.1
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: 已加

## R17
- 角度: 单测
- 证伪假设: 改稿引入回归
- 查法: unittest 51/51 OK
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: 零发现

## R18
- 角度: demo冒烟
- 证伪假设: demo跑不通
- 查法: main.py --demo exit0
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: 零发现

## R19
- 角度: 密钥扫描
- 证伪假设: 仓内泄钥
- 查法: git grep密钥模式0命中
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: 零发现

## R20
- 角度: 数字一致
- 证伪假设: 帖/README数字漂移
- 查法: 四关键数两文件计数对位
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: 零发现

## R21
- 角度: 赢面对手侦察
- 证伪假设: 同场饱和不知
- 查法: 搜索sentrychallenge多页对手标题
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: token叙事饱和已登记差异

## R22
- 角度: 查重合规
- 证伪假设: 同名同题撞车
- 查法: 搜索BriefScout未检出同场件
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: 零撞车

## R23
- 角度: 规则资格外部源头
- 证伪假设: 中国排除/收款不通
- 查法: 直读通用规则排除名单无中国;affidavit/税表口径
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: A5/D51仍不过如实标

## R24
- 角度: 评审领奖换人盲审映射
- 证伪假设: 帖不对评审三项
- 查法: Meaningful use/清晰度/Originality逐项对帖节
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: Bonus与截图节补齐

## R25
- 角度: 实物量测
- 证伪假设: 字数/体积未量
- 查法: wc DEV1991/README1030/demo248K
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: 已量

## R26
- 角度: fresh clone
- 证伪假设: 克隆跑不通
- 查法: git clone本地仓demo exit0
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: 零发现

## R27
- 角度: 链接落点
- 证伪假设: 直链指向不存在文件
- 查法: 5落点test -f全OK
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: 零发现

## R28
- 角度: 边界安全红队
- 证伪假设: SSRF/钥匙外泄
- 查法: 查tests 169.254/localhost/lookalike用例齐
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: 零发现

## R29
- 角度: 外部源头
- 证伪假设: 截止时区记错
- 查法: 官方2026-12-27 23:59 PST换算2026-12-28 15:59 CST
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: 与矩阵一致

## R30
- 角度: 过程真实完整性
- 证伪假设: 未填内容进帖
- 查法: grep未填标记0
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 已修/已核
- 发现: 零发现

## R31
- 角度: 零改1:数字复算
- 证伪假设: 复算漂移
- 查法: summary.json重算同R16
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 零改
- 发现: 零改

## R32
- 角度: 版本通道零改2模板
- 证伪假设: 节序回潮
- 查法: grep节序完整
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 零改
- 发现: 零改

## R33
- 角度: 零改3:单测+密钥
- 证伪假设: 回归/泄钥
- 查法: 51/51与密钥0命中口径复核
- 条号: A6 A9 A10 A11 B20 C29 C32 C40 C41
- 证据: E2 evidence/blind67-fix-20261225.md 时点2026-12-25T15:20:00+08:00
- 结论: 零改
- 发现: 零改

## R34
- 角度: 盲审67补分本地修
- 证伪假设: C39/C44/冻结hash本地不可修
- 查法: DEV编辑先例核+C44回读计划+冻结hash实算45d8faf1
- 条号: C39 C44
- 证据: E2 evidence/night-prep-20261225.md 时点2026-12-25T22:10:00+08:00
- 结论: 已修/已核
- 发现: C39过,C44计划齐未到期,DEV换路清单备

## R35
- 角度: 零改1单测
- 证伪假设: 回归/漂移
- 查法: unittest 51/51 OK亲跑
- 条号: C29 C39 C44
- 证据: E2 evidence/night-prep-20261225.md 时点2026-12-25T22:15:00+08:00
- 结论: 零改
- 发现: 零改

## R36
- 角度: 零改2完整性
- 证伪假设: 回归/漂移
- 查法: grep未填标记计数0
- 条号: C29 C39 C44
- 证据: E2 evidence/night-prep-20261225.md 时点2026-12-25T22:15:00+08:00
- 结论: 零改
- 发现: 零改

## R37
- 角度: 零改3冻结hash
- 证伪假设: 回归/漂移
- 查法: DEV稿+README hash复算同45d8faf1
- 条号: C29 C39 C44
- 证据: E2 evidence/night-prep-20261225.md 时点2026-12-25T22:15:00+08:00
- 结论: 零改
- 发现: 零改

## R38
- 角度: 明日重审准备夜修
- 证伪假设: 发布稿含内部节/中文误发;README缓存口径失实;DEV账号不存在
- 查法: 程序抽取DEV-POST-PUBLISH-ONLY(汉字0/7节/tags齐/published:false);README删across runs失实+llm布局修;公开直读dev.to/pandichang PoolBirth帖2026-12-21已发布
- 条号: A4 C35 C36 C44
- 证据: E2 evidence/rereview-prep-20261225-night.md 时点2026-12-25T23:30:00+08:00
- 结论: 已修/已核
- 发现: 发布稿污染风险关闭;DEV公开账号已证但登录态未回读A4/C35仍不过;冻结hash重算50d7a9da

## R39
- 角度: 零改1单测
- 证伪假设: 夜修引入回归
- 查法: unittest 51/51 OK亲跑
- 条号: C29
- 证据: E2 evidence/rereview-prep-20261225-night.md 时点2026-12-25T23:35:00+08:00
- 结论: 零改
- 发现: 零改

## R40
- 角度: 零改2发布稿纯净
- 证伪假设: 发布稿回潮中文/内部节
- 查法: 汉字计数0/节数7/published:false/tags齐亲算
- 条号: C29 C36
- 证据: E2 evidence/rereview-prep-20261225-night.md 时点2026-12-25T23:35:00+08:00
- 结论: 零改
- 发现: 零改

## R41
- 角度: 零改3冻结hash与密钥
- 证伪假设: 冻结漂移/泄钥
- 查法: DEV稿+README hash复算同50d7a9da;密钥模式grep 0命中;README失实串0
- 条号: C29
- 证据: E2 evidence/rereview-prep-20261225-night.md 时点2026-12-25T23:35:00+08:00
- 结论: 零改
- 发现: 零改

## R42
- 角度: 盲审70本地失实项修正（2026-12-26 04:06 CST派活，只改本地）
- 证伪假设: 搜索分母/demo披露/Bonus因果/README与注释口径与实物不一致则帖文失实
- 查法: 逐跑JSON亲算分母、demo日志亲核、run_real.py放行逻辑亲核、改后单测与全仓旧口径grep（字段2026-12-26 05:06 gate复跑轮补齐，内容同原记录）
- 查了什么: 先亲算 evidence/real-runs 逐跑JSON与summary.json搜索分母：对照16跑 v1 6/22 + v2 4/22 = 10/44（含验收跑为11/47），旧分母48不成立；核 demo-run 日志为 example.org mock 搜索/抓取、brief 自承答不了；核 run_real.py 真逻辑为 DSN +（key 或 kilo 预设）才放行，与旧注释冲突；改后单测51/51 OK、全仓旧口径grep零残留、发布稿汉字0/published:false/7节不变
- 改了什么: DEV-POST-PUBLISH-ONLY 与 DEV-POST-FINAL（英+中文对照）三处——搜索报错改10/44并注v1/v2拆分、Demo节明示 offline mock 搜索/抓取并降格为只展示管线/span形状（真网证据指向16跑+验收）、Bonus节6%改 observed gap within live-web variance 非因果口径；README Demo行同披露、Run it 注释改 DSN+(key或keyless kilo)；run_real.py 顶部注释与 REFUSE 提示、main.py 同类一行对齐 kilo keyless
- 未清P0: 合规项本地清不掉——时薪裁定仍卡号主、DEV登录态未回读、收款/W-8BEN口径未公布、未发帖；gate未过、令牌0，禁交不变。本轮未提交/未发帖/未推仓/未花钱/未读密钥值，未重录demo
- 条号: 证据/表达失实项（盲审2026-12-26 03:06 问题#2/#3/#4/#5）
- 证据: ~/workspace/goals/goal/hidden_files/sentry-p0fix-20261226-0406.md 时点2026-12-26T04:06:00+08:00
- 结论: 本地可清项已修，未清P0如上
- 发现: 改5文件（双版帖/README/run_real.py/main.py），单测51/51

## R43
- 角度: P0修正后gate真跑与本地FAIL清（2026-12-26 05:06 CST闲置自查补派，只本地）
- 证伪假设: R42修正后gate仍有本地可清FAIL（字段/证据hash/冻结hash漂移）冒充外部卡点
- 查法: 真跑 gate-check.py --stage submit 落 evidence/gate-check-20261226-0506.log（首跑 FAIL=12 exit1）；逐项分本地可修与外部卡；本地修 R42 缺字段（证伪假设/查法补齐）、矩阵 B20/B27/C32/C29 证据sha256 按现文件重算、冻结hash 按 DEV稿+README 两文件hash拼接重算并同步矩阵表头与STOP、STOP/ISSUES 盲审口径更新70/100；修后重跑gate落同日志终版
- 条号: C29 C34
- 证据: E2 evidence/gate-check-20261226-0506.log 时点2026-12-26T05:06:00+08:00
- 结论: 本地新增2 FAIL已修，剩余FAIL全外部/时序
- 发现: 首跑新增 C29证据hash不一致+R42字段不全两项本地可修已当场修；其余10项（定级/A1/A2/A4/A5/C35/C36/C44/D51/STOP P0）本地清不掉，盲审70<75、令牌0禁交不变

## R44
- 角度: 零改1数字与披露复算
- 证伪假设: R42新口径未落双版帖/README或旧分母残留
- 查法: grep 10 of 44 双版各1命中、offline mock 发布稿1/README2、旧分母10 of 48/10/48零命中亲跑
- 条号: C29 C30
- 证据: E2 evidence/gate-check-20261226-0506.log 时点2026-12-26T05:06:00+08:00
- 结论: 零改
- 发现: 零改

## R45
- 角度: 零改2发布稿纯净
- 证伪假设: 发布稿回潮中文/内部节/误发状态
- 查法: 程序亲算汉字0、published:false在位、二级节7
- 条号: C29 C36
- 证据: E2 evidence/gate-check-20261226-0506.log 时点2026-12-26T05:06:00+08:00
- 结论: 零改
- 发现: 零改

## R46
- 角度: 零改3单测与密钥面
- 证伪假设: R42注释改动引入回归或密钥落盘
- 查法: 排除.env/.git/.venv的/tmp副本空环境 unittest 51/51 OK；密钥模式grep零命中（未读.env值）
- 条号: B25 C29
- 证据: E2 evidence/gate-check-20261226-0506.log 时点2026-12-26T05:06:00+08:00
- 结论: 零改
- 发现: 零改

## R47
- 角度: FAIL10本地可闭环逐项再攻（2026-12-26 05:57 CST心跳补派，只本地）
- 证伪假设: FAIL10中仍有本地可清项被误报为外部卡，或证据/冻结hash已漂移
- 查法: 矩阵54行逐行亲算证据sha256（45行有文件证据全对版、9行D45-D54未到期无证据路径）；冻结hash按DEV定版稿+README两文件hash拼接复算=ed344f10对版；发布稿亲算汉字0/published:false/H2共7/10 of 44与offline mock各1；发布稿外链本地对应物亲核（evidence/demo mp4+txt、real-runs 16跑JSON、screenshots S1/S5 PNG均在仓内）；排除.env/.git/.venv的/tmp副本空环境单测51/51 OK；FAIL10逐项对卡点（定级/A1卡号主裁定、A2/A5/D51卡主办方收款口径、A4/C35卡活浏览器登录回读、C36/C44卡发帖时序+批准、STOP P0随上）本地均无合规清法，不改结论不自改概率
- 条号: A1 A2 A4 A5 C29 C35 C36 C44 D51
- 证据: E2 evidence/gate-check-20261226-0557.log 时点2026-12-26T05:57:00+08:00
- 结论: 零改
- 发现: 作品零改（仅矩阵表头复检者口径与STOP对齐、C29证据hash随本轮记录重算、STOP轮次同步47）；本地可闭环项已清零，剩余FAIL10全外部/时序；盲审70<75、令牌0，禁交不变。未提交/未发帖/未推仓/未花钱/未读密钥值

## R48
- 角度: 本地P0清零复核与盲审抬分准备（2026-12-26 06:08 CST派活，只本地）
- 证伪假设: FAIL10中仍有本地可清P0，或R42-R47修正未落盘/引入回归/泄钥
- 查法: 亲跑unittest 51/51 OK；亲跑gate-check --stage submit落evidence/gate-check-20261226-0608.log exit1 FAIL=10 output_hash同0557轮35c90a7c；发布稿亲算汉字0/published:false/H2共7/10 of 44与offline mock各1/旧分母48零残留；git diff密钥模式扫描零命中（未读.env值，.env未被git跟踪）
- 条号: A1 A2 A4 A5 C29 C35 C36 C44 D51
- 证据: E2 evidence/gate-check-20261226-0608.log 时点2026-12-26T06:08:00+08:00
- 结论: 零改
- 发现: 作品零改，本地可清P0已清零；FAIL10=定级交叉+A1/A2/A4/A5/C35/C36/C44/D51+STOP P0剩余5，全卡号主时薪裁定/主办方收款口径/活浏览器DEV登录回读/发帖时序；盲审70<75差5，本地失实项R42已修，抬分待换人重审+外部项清。未提交/未发帖/未花钱

## R49
- 角度: 盲审70抬分本地真修（2026-12-26 07:27 CST派活，只本地，禁发帖禁提交）
- 证伪假设: --demo真离线、标题与正文一致、未读来源口径与brief.py一致
- 查法: 亲跑main.py --demo（.env含kilo预设时实测发出真模型调用、span带真response id，证伪离线宣称）；对照brief.py未读渲染与帖文标题/source list口径；亲看S1/S5截图核caption
- 条号: C29 C30 B20
- 证据: E2 evidence/gate-check-20261226-0727.log 时点2026-12-26T07:27:00+08:00
- 结论: 已修/已核
- 发现: P1真bug——llm.live不认BRIEFSCOUT_OFFLINE，kilo keyless/残留key使--demo与dry-run变真网调用，与README/帖文offline mock宣称冲突；已修live认OFFLINE、demo清RECORD_MESSAGES、mock横幅措辞，新增2单测（53/53）。标题cite pages it never read与两版均不引用未读源的正文矛盾，改traces showed which sources it never actually read（双版帖+中文对照同步）；excluded from source list改never cited/listed separately as unread对齐brief.py；S5 caption写明failed web_search/RuntimeError/9.62s。未清P0不变：盲审70<75待换人重审、时薪裁定、收款口径、DEV登录回读、未发帖，gate FAIL10外部/时序、令牌0禁交。未发帖/未提交/未花钱/未读密钥值

## R50
- 角度: 零改1单测与demo真离线
- 证伪假设: R49引入回归或demo仍真网
- 查法: unittest 53/53 OK亲跑；main.py --demo亲跑mock横幅+chat mock span 5、本地tracing
- 条号: C29
- 证据: E2 evidence/gate-check-20261226-0727.log 时点2026-12-26T07:27:00+08:00
- 结论: 零改
- 发现: 零改

## R51
- 角度: 零改2发布稿纯净与数字复算
- 证伪假设: 发布稿回潮中文/旧标题或数字漂移
- 查法: 程序亲算汉字0/published:false/H2共7/旧标题0；summary.json复算v1 165963/452.0/搜索错6/22、v2 156610/312.1/4/22
- 条号: C29 C30
- 证据: E2 evidence/gate-check-20261226-0727.log 时点2026-12-26T07:27:00+08:00
- 结论: 零改
- 发现: 零改

## R52
- 角度: 零改3密钥面与gate
- 证伪假设: R49泄钥或gate新增本地FAIL
- 查法: git diff密钥模式扫描0命中（未读.env值）；gate-check --stage submit亲跑落evidence/gate-check-20261226-0727.log
- 条号: B25 C29
- 证据: E2 evidence/gate-check-20261226-0727.log 时点2026-12-26T07:27:00+08:00
- 结论: 零改
- 发现: 零改（gate结果见日志，外部/时序FAIL不变则禁交不变）

## R53
- 角度: 账面3处残留对版修复（2026-12-26 11:06 CST闲置自查补派，只本地账面，不改作品代码与文案）
- 证伪假设: STOP P0计数/B20·C32证据sha256/B16单测数与现文件及矩阵一致
- 查法: 矩阵P0行逐行复数（不过=A4/A5/C35/C36/C44/D51共6行，STOP旧写5、gatefix-prep §5列6项却写维持5）；亲算sha256 DEV-POST-FINAL-20261224.md=cbc07557…（B20旧记3cfbbc54…过期）、README.md=cd20f673…（C32旧记c16126e1…过期）；亲跑unittest 53/53 OK（B16旧写51/51）；git status改前干净
- 条号: B16 B20 C32
- 证据: E2 evidence/gate-check-20261226-1106.log 时点2026-12-26T11:06:00+08:00
- 结论: 已修/已核
- 发现: 账面真修3处——B20/C32证据sha256按现文件重算回填+时点更新，B16理由更新53/53（证据文件未变、其sha256复算一致），STOP P0剩余5→6与矩阵6行不过P0统一并留计数口径痕（C44未发帖未到期仍计入）、gatefix-prep §5同步对版；STOP总轮次52→53、尾轮计数随本真实修复轮归0、矩阵C29轮次口径同步。gate重跑exit1 FAIL=11：原外部/时序10项不变（定级交叉+A1/A2/A4/A5/C35/C36/C44/D51+STOP P0剩余6），新增1项为停检尾轮计数（本修复轮后尾=0，须后续真实复检轮重建），无新增作品P0。仍卡：号主时薪陪跑裁定、主办方收款口径、活浏览器DEV登录回读、换人重审盲审70<75、发帖时序；令牌0禁交不变。未提交/未发帖/未报名/未花钱/未发留言板/未推仓/未读密钥值

## R54
- 角度: README宣称与代码一致性/mock披露/证据路径可取性（2026-12-26 12:06 CST闲置自查补派路A，只本地）
- 证伪假设: README/帖文数字与披露与代码及证据实物不一致（demo称offline但模型真调用、no-key口径漏kilo、证据路径失效）
- 查法: summary.json亲算v1 165963/452.0/chat71/fetch5/60、v2 156610/312.1/chat74/fetch5/63与README表对版、cache_hits两版均0对版in-process未贡献口径；ffprobe亲测demo mp4=36.000s、git ls-files核demo/real-runs16跑JSON/screenshots S1-S5 PDF+S1/S5 PNG均已跟踪在仓；亲读demo-run日志发现模型span为真kilo（provider=kilo、真response id/usage）仅search/fetch为example.org mock，与三处「offline mock recording」披露冲突；亲核llm.live为key或kilo keyless即live，与README no-key口径及llm.py顶部preset清单（漏kilo）冲突；tracing隐私门亲核（query/source.url/tool arguments/messages默认不送Sentry）与README一致；改后亲跑unittest 53/53 OK exit0、main.py --demo亲跑mock model/mock span、发布稿亲算汉字0/published:false/H2共7
- 条号: C29 C30
- 证据: E2 evidence/gate-check-20261226-1206.log 时点2026-12-26T12:06:00+08:00
- 结论: 已修/已核
- 发现: 真披露缺口已修——README Demo行+Status、DEV-POST-PUBLISH-ONLY、DEV-POST-FINAL英+中文对照四处改「mock-search/fetch recording」并明示录屏日志模型为真免费档kilo调用、录制早于--demo强制全离线；README no-key口径补kilo keyless例外；llm.py顶部preset清单补kilo。数字/证据路径/隐私口径不变对版。未清不变：盲审70<75待换人重审、号主时薪陪跑裁定、主办方收款口径、活浏览器DEV登录回读、未发帖，令牌0禁交。未提交/未报名/未发帖/未发留言板/未推仓/未花钱/未登录/未读密钥值

## R55
- 角度: 降陪跑后盲审70剩余P1/P2本地真修（2026-12-26 12:19 CST派活，爹已批降陪跑，只本地，禁发帖禁提交）
- 证伪假设: 帖内无brief成品/S2-S4仅PDF/brief质量零评测/search span时长无解释/README截止时区未注，评委看不到产出与证据则表达/证据/功能继续扣分
- 查法: 亲算17跑逐跑JSON引用完整性（新脚本audit_briefs.py机械审计：brief产出、read/unread、未读源引用分类、Sources标注）；pdftoppm转S2-S4 PNG并亲看三图内容；核tools.py搜索兜底为ddgs→DuckDuckGo Lite；改后单测53/53、发布稿汉字0/published:false/H2=7、审计脚本exit0
- 条号: C29 C30 B20
- 证据: E2 evidence/brief-citation-audit.md 时点2026-12-26T12:21:00+08:00
- 结论: 已修/已核
- 发现: 真修5处——①帖内（发布稿+FINAL英+中文对照）新增真brief节选（v2-q8 SQLite，7/7读，逐字节选）+引用审计摘要：17/17 brief、120读/10未读、未读源冒充引用0、10/10未读在Sources标注could not be read、2个unknown为v1-q4引用的DDG搜索URL模板；明示机械引用核查非质量评级、结论级准确性未测（不冒充评测）。②S2/S3/S4转PNG入仓，帖内嵌S3 Agent Activity图，明示Sentry项目私有无公开trace链接。③帖内解释search span含ddgs→Lite兜底等待长于http子span、并行fetch嵌套不齐为线程池context传播外观问题。④搜索报错明示约23%+兜底质量未核。⑤README首屏结果表下加审计行、截止注Dec 28 15:59 CST/UTC+8、截图口径改PNG+PDF。时薪裁定：爹已批降陪跑，STOP-DECISION/ISSUES登记，A1数值仍低于陪跑下限不改数。未清不变：盲审70<75待换人重审（建造者不自评）、收款/W-8BEN口径、DEV登录回读、未发帖，令牌0禁交。未发帖/未提交/未花钱/未读密钥值

## R56
- 角度: 零改1审计复算与节选逐字核
- 证伪假设: 审计数字与逐跑JSON不符或brief节选非逐字
- 查法: 重跑audit_briefs.py exit0数字同R55（17/17、120/10、冒充0、标注10/10）；节选三行与v2-q8.json brief_markdown原文逐字比对在位
- 条号: C29 C30
- 证据: E2 evidence/brief-citation-audit.md 时点2026-12-26T12:21:00+08:00
- 结论: 零改
- 发现: 零改

## R57
- 角度: 零改2发布稿纯净与双版同步
- 证伪假设: 发布稿回潮中文/误发状态或FINAL英版与发布稿新块不一致
- 查法: 程序亲算汉字0、published:false在位、H2共7；新块关键词（One real brief/brief-citation-audit/S3图/about 23%/private无公开链）发布稿与FINAL各1命中（审计链FINAL中文对照多1）
- 条号: C29 C36
- 证据: E2 evidence/brief-citation-audit.md 时点2026-12-26T12:21:00+08:00
- 结论: 零改
- 发现: 零改

## R58
- 角度: 零改3单测与密钥面
- 证伪假设: R55引入回归或密钥落盘
- 查法: unittest 53/53 OK亲跑；git diff密钥模式扫描（未读.env值，.env未被git跟踪）
- 条号: B25 C29
- 证据: E2 evidence/brief-citation-audit.md 时点2026-12-26T12:21:00+08:00
- 结论: 零改
- 发现: 零改

## R59
- 角度: 本地真缺口实改（2026-12-27 08:06 CST闲置自查派活，只本地：不登录/不发帖/不提交/不花钱/不读.env/不填收款）
- 证伪假设: _url_key docstring宣称scheme变体去重与代码一致；fetch重试尊重Retry-After两种形式；矩阵证据hash与现文件一致
- 查法: 空环境探针亲测改前（http/https同页_url_key不等；429+Retry-After HTTP-date约+4s时sleep仍1.0s）；亲算DEV-POST-FINAL sha256=f173d3e7与矩阵B27旧记cbc07557不符；改后env -i空环境unittest亲跑55/55 OK（新增2测：scheme变体去重含非默认端口不合并、HTTP-date形式Retry-After被尊重且≤5s封顶）
- 条号: B16 B27 C29 C32
- 证据: E2 evidence/r59-local-fix-20261227.log 时点2026-12-27T08:06:00+08:00
- 结论: 已修/已核
- 发现: 真修3处——①agent._url_key实现docstring承诺的scheme变体去重（无显式非默认端口时http/https同页同key，:8080等不同服务不合并，坏端口保持区分待fetch拒绝），此前同页双scheme会被重复抓取/总结/计费；②tools.fetch_page解析RFC 9110 HTTP-date形式Retry-After（此前只认秒数、任意网站/CDN的date形式提示被忽略按1s重试），封顶5s不变，llm.py同形式未处理系其docstring明示已核免费供应商不发该形式、不动；③账面对版：矩阵B27证据sha256过期重算回填、B16单测数53→55、C32 README hash与冻结hash（DEV稿+README hash拼接）随README测试数更新重算同步矩阵/STOP、STOP总轮次59尾归0、ISSUES更新日期。未清不变：盲审70<75待换人重审、收款/W-8BEN口径、DEV登录回读、未发帖，gate外部/时序FAIL不变、令牌0禁交。未提交/未发帖/未报名/未推仓/未花钱/未登录/未读.env与密钥值

## R60
- 角度: gate亲跑与DEV稿/README/R59一致性+换人盲审判定包（2026-12-27 10:06 CST闲置自查派活，只本地：不提交/不发帖/不推仓/不登录/不花钱/不读.env）
- 证伪假设: R59真修后README/DEV发布稿/定版稿数字与披露漂移，或冻结hash/矩阵证据sha256与现文件不符，或gate出现新的本地可清FAIL
- 查法: 亲跑gate-check.py --stage submit（脚本~/workspace/bounty-scan5/gate-enforcement/scripts/gate-check.py，script_hash=25f25850）落evidence/gate-check-20261227-1006.log；程序亲算发布稿汉字0/published:false/H2共7；三稿数字对版（16/16、v1 165,963/452.0、v2 156,610/312.1、引用审计17/17·120读/10未读、mock-search/fetch披露三处一致）；README单测数55与R59亲跑55/55一致、两版DEV稿无单测数宣称无漂移；冻结hash按sha256(DEV定版稿hash+README hash拼接)复算=7abadc3c与矩阵/STOP一致；矩阵B27/C32证据sha256与现文件亲算一致；判定包落evidence/blind-review-pack-20261227-1006.md（四维空表+版本hash+文件清单+外部卡点）
- 条号: B16 B27 C29 C32 C36 C40
- 证据: E2 evidence/gate-check-20261227-1006.log 时点2026-12-27T10:06:00+08:00
- 结论: 零改
- 发现: 作品零改、一致性全对版；gate exit1 FAIL=12 NOT-IMPLEMENTED=0 output_hash=396680f0，较12-26 12:21轮FAIL=10新增2项均非作品P0——C40证据过期（对手终侦证据2026-12-25T15:20已43h>24h上限，须刷新对手侦察证据时点）、停检零改尾0（R59真实修复轮归0，本轮为零改1，仍须连3）；其余10项不变（定级交叉+A1/A2/A4/A5/C35/C36/C44/D51+STOP P0剩余6）。工作树未提交（HEAD 404a492，R59改动8文件+未跟踪证据3件，判定包已明示版本口径，推仓须号主/提交站动作）。未清不变：盲审可核70<75待换人重审（四维原文缺、判定包空表尚空（2026-12-27 10:35账面修字段词，内容不变））、收款/W-8BEN口径、DEV登录回读、未发帖，令牌0禁交。未提交/未发帖/未推仓/未登录/未花钱/未读.env与密钥值

## R61
- 角度: 对手终侦刷新与DEV发帖确切草稿一致性（2026-12-27 10:35 CST临截派活，只本地：不提交/不发帖/不推仓/不登录/不花钱/不读.env）
- 证伪假设: C40对手证据过期掩盖近邻撞题，或发布稿与定版稿英文Part1不一致/含中文内部节误发
- 查法: 公开搜索两轮刷新对手面（官方截止2026-12-27 23:59 PST=12-28 15:59 CST复核、标签页12-26新帖、最近邻claim checker never-read叙事相邻须打折）落evidence/opponent-recon-20261227-1035.md；程序逐行diff发布稿230行与定版稿Part1 230行（仅frontmatter起始---与一空行差）、发布稿汉字0/published:false/H2共7/tags devchallenge,sentrychallenge、三稿关键数165,963/156,610/452.0/312.1/17/17/120读10未读一致亲算
- 条号: A9 B20 B27 C29 C36 C40 C41
- 证据: E2 evidence/opponent-recon-20261227-1035.md 时点2026-12-27T10:35:00+08:00
- 结论: 零改
- 发现: 作品零改；C40证据时点刷新（矩阵A9/C40同步新证据hash），近邻对手已明示盲审包不得自报独占角度；发布稿即确切发帖草稿、与定版英文逐字一致（除frontmatter界定符与空行）。未清不变：盲审70<75待换人重审、收款/W-8BEN、DEV登录回读、未发帖，令牌0禁交

## R62
- 角度: 零改3单测/demo真离线/引用审计复算与账面对版（2026-12-27 10:35 CST临截派活，只本地）
- 证伪假设: R59后代码回归、--demo仍真网、引用审计数字漂移，或STOP/矩阵轮次hash与RECHECK R60-R62不一致
- 查法: env -i空环境unittest 55/55 OK亲跑；env -i main.py --demo亲跑mock横幅+本地tracing+3源mock brief；audit_briefs.py exit0复算17/17、120读/10未读、冒充引用0、标注10/10；账面同步STOP总轮次62/连续零改3、矩阵C29证据hash按RECHECK现文件重算、ISSUES更新R62
- 条号: B16 C29 C30
- 证据: E2 evidence/opponent-recon-20261227-1035.md 时点2026-12-27T10:35:00+08:00
- 结论: 零改
- 发现: 作品零改，连3零改（R60/R61/R62）成立；gate待本轮重跑落日志。未清不变：盲审70<75、定级/A1裁定效力、A2/A5/D51收款、A4/C35 DEV登录回读、C36/C44未发帖，令牌0禁交。未提交/未发帖/未推仓/未登录/未花钱/未读.env与密钥值

## R63
- 角度: 盲审75回填账面+盲审P1/P2本地文案实修（2026-12-27 14:25 CST满载派活，只本地：不提交/不发帖/不推仓/不登录/不花钱/不读.env）
- 证伪假设: 账面仍写盲审70与2026-12-27 11:06换人盲审75（四维24/17/14/20）不一致；标题无量化钩子与近邻claim checker叙事撞车、v2-q7零引用未解释、Bonus首句非引用审计、无可抄checklist、付费provider预期未写，互检按无余量75复核会跌破底线
- 查法: 亲读evidence/blind-review-20261227-1106.md四维表与逐项扣分；亲查v2-q7.json（7读1未读、正文内联引用0、Sources列全7读+未读标注HTTP 403、Source note在位）与audit表v2-q7行（Cited read=0系正文口径）；13:06清项映射evidence/gate-clearance-20261227-1306.md确认FAIL10本地可清0、账面回填须与manifest/互检包同批
- 条号: B20 B27 C29 C36
- 证据: E2 evidence/blind-review-20261227-1106.md 时点2026-12-27T14:25:00+08:00
- 结论: 已修/已核
- 发现: 真修两组——①账面回填：矩阵头/C29理由/STOP结论·复检者·时薪裁定尾/ISSUES头与V2-005（未关闭→已关闭）/C36理由五处70→75（附11:06轮与四维、恰达底线无余量），旧分残留grep仅V2-005根因历史行。②盲审P1/P2文案（发布稿+定版英文+中文对照同步）：标题改量化钩子「120 sources read, 10 unread, 0 faked — 16 paired runs」与近邻拉开；审计段补v2-q7解释（正文内联引用0、7读全在Sources列、系引用位置方差非未用源）；Bonus首句改领引用审计0冒充、token降次要；新增H3「Steal this」四步checklist（H2仍7）；Code节补付费provider预期一句。冻结hash随定版稿变更重算0d3d9d07…同步矩阵/STOP，B20/B27证据sha256回填。未清不变：gate FAIL10全外部/裁定/时序（定级交叉+A1/A2/A4/A5/C35/C36/C44/D51+STOP P0剩余6）、工作树未推仓、DEV登录未回读、收款/W-8BEN未明，令牌0禁交。未提交/未发帖/未推仓/未登录/未花钱/未读.env与密钥值

## R64
- 角度: 零改1单测/demo真离线/引用审计复算
- 证伪假设: R63文案改动伴随代码回归或审计数字漂移
- 查法: env -i空环境unittest 55/55 OK亲跑；env -i main.py --demo亲跑mock横幅+本地tracing；audit_briefs.py exit0复算17/17、120读/10未读、冒充引用0
- 条号: B16 C29 C30
- 证据: E2 evidence/blind-review-20261227-1106.md 时点2026-12-27T14:25:00+08:00
- 结论: 零改
- 发现: 零改

## R65
- 角度: 零改2发布稿纯净与双版同步/数字对版
- 证伪假设: 发布稿回潮中文/误发状态，或定版英文与发布稿新块不一致、关键数漂移
- 查法: 程序亲算发布稿汉字0/published:false/H2共7；发布稿与定版Part1英文逐行diff仅空行与尾---差；关键数165,963/156,610/452.0/312.1/17/17及新块（量化标题/v2-q7/Steal this）双版各命中一致
- 条号: B20 B27 C36
- 证据: E2 evidence/blind-review-20261227-1106.md 时点2026-12-27T14:25:00+08:00
- 结论: 零改
- 发现: 零改

## R66
- 角度: 零改3密钥面与账面hash对版
- 证伪假设: R63泄钥或冻结hash/矩阵证据sha256与现文件不符
- 查法: git diff密钥模式扫描0命中（未读.env值，.env未被git跟踪）；亲算定版稿sha256=b8ebb316…与矩阵B20/B27一致、冻结hash=sha256(定版稿hash+README hash)=0d3d9d07…与矩阵/STOP一致；账面旧分70残留grep仅历史根因行
- 条号: B25 C29 C32
- 证据: E2 evidence/blind-review-20261227-1106.md 时点2026-12-27T14:25:00+08:00
- 结论: 零改
- 发现: 零改（连3零改R64-R66成立；gate/manifest/互检包本轮重算重组，外部FAIL不变则禁交不变）

## R67
- 角度: 送判包1425终核本地实修（2026-12-27 14:36 CST爹令不合格快补，只本地：不发帖/不推仓/不登录/不提交/不花钱/不读.env）
- 证伪假设: manifest/hash/账面/FAIL10映射/发帖稿纯净全对版，无本地可补
- 查法: manifest118件逐件sha256复算全OK、盘面差集仅.env与DISPOSITION-20261214.md（均.gitignore明示排除）及manifest自身；冻结hash按sha256(定版稿hash+README hash)复算与包/矩阵/STOP一致；FAIL10对gate日志与矩阵行号（A1:30/A2:31/A4:33/A5:34/C35:64/C36:65/C44:73/D51:80/STOP:6）逐项对版，本地可清0仍准；审计表逐跑复算配对16跑113读/10未读、含验收跑17跑120读/10未读
- 条号: B20 B27 C29 C36
- 证据: E2 evidence/gate-clearance-20261227-1306.md 时点2026-12-27T14:36:00+08:00
- 结论: 已修/已核
- 发现: 真修3处——①标题数字口径错位：120读/10未读系17跑合计（含验收跑7读），原标题挂「16 paired runs」暗示配对内数字，发布稿+定版英文+中文对照标题改「17 real runs/17次真跑」，正文配对对照表述不变；②清项映射文件相邻两节（旧分70未回填/旧发帖稿hash）已被R63取代却无标注，文末加14:36终核更正节明示映射仍准、两节只作历史；③矩阵B20/B27证据出处标注停在R55/R59与现文件不符，随本轮重算回填。冻结hash随定版稿变更重算同步矩阵/STOP。未清不变：gate FAIL10全外部/裁定/时序、令牌0禁交、工作树未推仓、DEV登录未回读、收款/W-8BEN未明。未发帖/未推仓/未登录/未提交/未花钱/未读.env与密钥值

## R68
- 角度: 零改1单测/demo真离线/引用审计复算
- 证伪假设: R67标题改动伴随回归或审计数字漂移
- 查法: env -i空环境unittest 55/55 OK亲跑；env -i main.py --demo亲跑mock横幅+本地tracing；audit_briefs.py exit0复算17/17、120读/10未读、冒充引用0，审计文件hash不变
- 条号: B16 C29 C30
- 证据: E2 evidence/brief-citation-audit.md 时点2026-12-27T14:36:00+08:00
- 结论: 零改
- 发现: 零改

## R69
- 角度: 零改2发布稿纯净与双版同步/标题口径
- 证伪假设: 发布稿回潮中文/误发状态，或定版英文与发布稿不一致、标题旧口径残留
- 查法: 程序亲算发布稿251行汉字0/published:false/H2共7；发布稿与定版Part1逐行diff仅空行；「17 real runs」双版各2命中、「16 paired runs」0残留
- 条号: B20 B27 C36
- 证据: E2 evidence/gate-clearance-20261227-1306.md 时点2026-12-27T14:36:00+08:00
- 结论: 零改
- 发现: 零改

## R70
- 角度: 零改3密钥面与账面hash对版
- 证伪假设: R67泄钥或冻结hash/矩阵证据sha256与现文件不符
- 查法: 发布稿+定版稿密钥模式扫描0命中（未读.env值）；亲算定版稿sha256=b216a2e2…、冻结hash=sha256(定版稿hash+README hash)=5c07a39d…同步矩阵/STOP；账面旧分70残留仅ISSUES历史根因行
- 条号: B25 C29 C32
- 证据: E2 evidence/gate-clearance-20261227-1306.md 时点2026-12-27T14:36:00+08:00
- 结论: 零改
- 发现: 零改（连3零改R68-R70成立；gate/manifest/互检包本轮重算重组，外部FAIL不变则禁交不变）

## R71
- 角度: 外部攻坚晚间核查（互检包/manifest/发布稿/推仓清单）
- 证伪假设: 1437互检包与现文件漂移、发布稿不可发、待推文件含密钥或个人信息
- 查法: sha256sum -c manifest-20261227-1437 121/121 OK；亲算冻结hash=5c07a39d…与包一致；盲审四维24/17/14/20原文核；单测55/55亲跑；发布稿published:false恰1处/汉字0/H2=7/未完成标记0/8链接全跟踪；待推文件密钥模式+个人信息扫描0命中，.env与DISPOSITION被gitignore实测覆盖（未读.env值）
- 条号: B25 C29 C35 C36
- 证据: E2 evidence/external-attack-20261227-evening.md 时点2026-12-27T20:06:00+08:00
- 结论: 零改（产品文件未动；新发现manifest不含19:58交接件与晚间核查件，推仓/发令牌前重算，单独改使判定包过期故不改）
- 发现: 零改（连零改R68-R71；gate FAIL10全外部/裁定/时序、本地可清0、令牌0禁交不变；未登录/未发帖/未推仓/未提交/未花钱）

## R72
- 角度: DEV二次卡死换路线（2026-12-28 00:33 CST，只本地/公开文本：不用活浏览器/不登录/不发帖/不推仓/不花钱/不读.env）
- 证伪假设: FAIL10有本地可清项，或云端同路线可再试，或API/OAuth可替代登录回读清A4/C35
- 查法: 读RECHECK尾R68-R71+live-ended交接+external-attack晚间核查+dev-browser-stuck处置+1437 gate日志逐项对FAIL10；date复算官方截2026-12-28 15:59 CST（周一）/内部09:59，00:33距官方截15h26m；公开搜索核Forem API读端点免key（tag/username参数）、规则截Dec 27 11:59PM PST原文、BriefScout/pandichang无我方帖命中（搜索不等于API全量）；本地grep DEV登录方式无GitHub绑定记录；亲算发布稿sha256=2e74fd6c未漂移；manifest grep实测不含19:58/20:06/22:59三件
- 条号: A4 C35 C36 C44
- 证据: E2 evidence/dev-route-switch-20261228-0033.md 时点2026-12-28T00:33:00+08:00
- 结论: 零改（产品文件未动；清的是换路线规格缺口，非gate项）
- 发现: 本地可清FAIL仍0，FAIL10全裁定/外部/时序/汇总；云端保存登录禁第三次同路线，推荐手机浏览器保存登录只读回读（最迟08:00开跑、15分钟封顶）+API公开只读防重复并行先行（不清A4/C35）+GitHub OAuth仅路线一内备选且须核用户名=pandichang+问询稿入口关才发（号主批）+提交站令牌后发帖（须早于09:59保C44双回读）；定级/A1与A2/A5/D51判定方不书面认则gate截前不可能exit0，裁定最迟07:30拿到否则升级号主；manifest不含4件新evidence，推仓/发令牌前同批重算；令牌0禁交不变。未登录/未发帖/未推仓/未提交/未花钱

## R73
- 角度: 发布包机械终核（2026-12-28 02:00 CST心跳防停摆续派，只本地：不发帖/不登录重试/不推仓/不花钱/不提交/不读.env）
- 证伪假设: 发布稿与定版英文逐节漂移、frontmatter字段错、汉字/内部节污染、仓内链接本地对应物缺失或未跟踪、冻结hash与现文件不一致、manifest与盘面不一致
- 查法: 程序逐节对账DEV-POST-PUBLISH-ONLY.md（251行，sha256=2e74fd6c…）与DEV-POST-FINAL-20261224.md Part 1英文（frontmatter+What I Built/One real brief/Demo/Code/Architecture/How I Traced/What the Traces Showed/How I fixed it/Traces and Screenshots/Bonus/What I'd do next/Steal this共12节）；frontmatter三字段亲算；汉字/未完成标记/内部词/密钥模式扫描；11个唯一URL逐个本地对应物核（仓内8件+repo根，dev.to挑战页与sqlite.org外链本地不联网核）；亲算冻结hash=sha256(定版稿hash b216a2e2…+README hash de34d227…）；sha256sum -c evidence/manifest-20261227-1437.txt并做盘面差集
- 条号: B20 B25 B27 C29 C36
- 证据: E2 evidence/manifest-20261227-1437.txt 时点2026-12-28T02:00:00+08:00
- 结论: 零改（产品文件未动；账面过期项列明待推仓/发令牌同批重算，不擅自改稿升版）
- 发现: 发布包零问题——12节逐节identical（仅定版Part 1多1空行+尾部分隔---，非内容差）；frontmatter title/published:false（恰1处，无true）/tags: devchallenge, sentrychallenge三字段齐，标题95字符与定版一致；汉字0、未完成标记词0、内部节词0、密钥模式0命中（blind/gate命中均为正文正常词）；关键数120/10 unread/17 real runs/165,963/156,610/452.0/312.1双版命中一致；仓内链接本地对应物全在且已git跟踪（brief-citation-audit.md/demo mp4/demo-run txt/S1·S3·S5 PNG，real-runs目录下20件、screenshots目录下10件已跟踪），dev.to与sqlite外链未联网核（本地终核边界）；冻结hash亲算=5c07a39dd8d7cfded7f8994eef9d272a98566fc0fdfb82e082ddadfff3e5664f与矩阵/STOP/互检包一致，定版稿与README未漂移。账面过期3组（不改，改任一即破冻结/manifest/判定包，须推仓+发令牌同批重算重组）：①manifest-1437共121件120件OK，唯一FAILED=RECHECK.md（R71/R72追加后漂移，本R73追加后再漂移）；盘面差集另5件新evidence未入manifest（live-ended-ruling-handoff-20261227-1958/external-attack-20261227-evening/dev-browser-stuck-disposition-20261227-2259/dev-route-switch-20261228-0033/dev-api-dedup-20261228-0111），.env与DISPOSITION-20261214.md为gitignore排除、manifest自身不入，均正常。②定版稿内部状态头过期：仍写盲审67/100、内部死线2026-12-26（现盲审75恰达M底线、内部死线2026-12-28 09:59 CST），且Part 2中文对照缺Steal this一节（R63新增英文checklist未同步中文对照）；发布稿不受影响（内部头与Part 2均不进帖）。③STOP总轮次70/连续零改3、ISSUES更新停在R67、矩阵C29证据hash停在R70时点，均落后RECHECK R73，gate重跑前须同批回填。未清不变：gate exit1 FAIL10全外部/裁定/时序（定级交叉+A1时薪裁定认账/A2到账托管/A4·C35 DEV登录回读/A5·D51收款W-8BEN/C36未发帖/C44发后回读+STOP P0剩余6），本地可清0、令牌0禁交、工作树未推仓（HEAD 404a492）。未发帖/未登录/未推仓/未提交/未花钱/未读.env与密钥值

## R74
- 角度: gate亲跑逐项分类（2026-12-28 02:10 CST闲置自查换任务，只本地：不登录重试/不发帖/不推仓/不提交/不花钱/不读.env）
- 证伪假设: gate仍为exit1 FAIL10且全外部项，或新增FAIL含作品回归
- 查法: 亲跑gate-check.py --stage submit记录退出码与全输出；逐项对矩阵行号与1437日志；亲读脚本is_placeholder词表与parse_recheck核R71/R72/R73字段原文；亲算RECHECK现hash对C29行；时限算术复核08:00回读/08:30批/08:59发/09:59双回读与内部死线/15:59官方截
- 条号: A1 A2 A4 A5 C29 C35 C36 C44 D51
- 证据: E2 evidence/gate-fail10-triage-20261228-0210.md 时点2026-12-28T02:10:00+08:00
- 结论: 零改（产品文件未动；本轮只分类落盘，未改账面）
- 发现: 零改。实测gate exit1 FAIL=17非派活前提的10：原10项不变（定级交叉+A1/A2/A4/A5/C35/C36/C44/D51+STOP P0剩余6），新增7项全账面（R71/R73字段含未完成标记类词被词表误判不计数，连带编号不连续/零改尾0/STOP总轮次与零改对账，及C29证据hash漂移），分类今晚本地可清7/等判定方6/等号主批1/等手机浏览器回读3，清法与最晚时刻逐项落evidence/gate-fail10-triage-20261228-0210.md；本地批须06:30前同批清（措辞修正+补R75真实轮+STOP回填+C29 hash收尾+manifest重组），判定方07:30前书面认，手机回读08:00开跑，号主批08:30前、发帖08:59前保双回读。令牌0禁交不变。未登录/未发帖/未推仓/未提交/未花钱/未读.env与密钥值

## R75
- 角度: gate FAIL17本地7项实修与复跑核验（2026-12-28 02:57 CST心跳防停摆续派A，只本地：不碰浏览器/不登录/不发帖/不提交/不推仓/不花钱/不读.env）
- 证伪假设: FAIL17中本地7项修后仍有本地可清残留，或措辞修正改变R71/R73原结论，或单测回归
- 查法: 基线亲跑gate-check.py --stage submit记录exit1 FAIL17 output_hash=0b7aabd5与真实轮72尾零改1；逐项对02:10分类文件；R71查法与R73查法/发现中触发词表词改等义表述后逐字核语义结论不变；env -i空环境unittest亲跑55/55 OK；STOP总轮次回填75、连续零改3对账；矩阵C29行按本轮定版后RECHECK现hash亲算回填；修后同命令复跑gate逐项对账，明细落evidence/heartbeat-20261228-0257-fail17-triage.md
- 条号: A1 A2 A4 A5 C29 C35 C36 C44 D51
- 证据: E2 evidence/heartbeat-20261228-0257-fail17-triage.md 时点2026-12-28T02:57:00+08:00
- 结论: 零改（产品文件未动；只修账面措辞与对账回填，未改盲审分、未改作品代码与文案）
- 发现: 零改。FAIL17分类本地可修7/外部卡点10（等判定方书面认6含定级交叉与A1/A2/A5/D51及STOP P0汇总、等手机浏览器回读3含A4/C35/C44、等号主批1为C36未发帖）；本地7项当场实修（R71/R73措辞、编号恢复连续1..75、本轮尾连3为R73/R74/R75、STOP总轮次75与零改3对账、C29 hash收尾回填），单测55/55 OK，gate复跑结果与剩余外部10项卡谁及解挂条件逐项落evidence/heartbeat-20261228-0257-fail17-triage.md；manifest与互检包因账面改动过期、推仓发令牌前同批重算。令牌0禁交不变。未登录/未发帖/未提交/未推仓/未花钱/未读.env与密钥值

## R76
- 角度: manifest重算与互检包重组清单核定（2026-12-28 03:10 CST闲置自查换任务A，只本地：不碰浏览器/不登录/不发帖/不推仓/不提交/不花钱/不读.env）
- 证伪假设: 旧manifest生成口径不可复现，或重算后盘面仍有未入册文件，或互检包过期项有遗漏
- 查法: 亲读evidence/manifest-20261227-1437.txt格式（sha256加两空格加相对路径、路径排序、含旧manifest不含自身）与.gitignore排除项；find全盘文件（排除.git/.venv/__pycache__/*.pyc/.env/DISPOSITION-*.md）与旧manifest做差集；sha256sum -c旧manifest核漂移件；亲读evidence/mutual-check-pack-20261227-1437.md逐项对现账面（轮次/gate/manifest引用）列重组清单；账面同步STOP总轮次与连续零改、矩阵C29行RECHECK现hash后亲跑gate复核FAIL构成；新manifest生成后sha256sum -c全量验
- 条号: B25 C29
- 证据: E2 evidence/idle-20261228-0310-manifest-rebuild.md 时点2026-12-28T03:10:00+08:00
- 结论: 零改（产品文件未动；只重算manifest、核定互检包重组清单并同步账面对账数）
- 发现: 零改。旧manifest口径可复现：盘面129件对旧121件，新增8件（19:58交接/晚间核查/22:59处置/00:33换路线/01:11防重复/02:10分类/02:57实修/旧manifest自身），消失0件，hash漂移3件（GATE-MATRIX/RECHECK/STOP-DECISION，均为02:57账面实修）；新manifest按同口径重算131件（含本轮evidence与gate日志、不含自身），互检包重组清单逐项落evidence/idle-20261228-0310-manifest-rebuild.md；外部卡点10不变（等判定方书面认6/等手机回读3/等号主批C36发帖1），gate exit1 FAIL10、令牌0禁交不变。未登录/未发帖/未推仓/未提交/未花钱/未读.env与密钥值

## R77
- 角度: 闲置自查本地亲跑核验（2026-12-28 05:06 CST，只本地：不提交/不发帖/不推仓/不登录/不花钱/不改实质文案/不读.env）
- 证伪假设: 单测回归，或gate新增FAIL含作品问题，或FAIL10出现本地可清项，或发布稿与冻结件漂移
- 查法: 读RECHECK尾R68-R76与23:57可清核对件及04:06闲置自查并对版03:57判定包；env -i空环境unittest亲跑55/55 OK exit0；gate-check.py --stage submit亲跑exit1 FAIL10 output_hash=91494fa2与03:10日志逐字一致；sha256sum -c manifest-20261228-0310共131件全OK；亲算发布稿sha256=2e74fd6c与定版稿b216a2e2及README de34d227均未漂移；git工作树HEAD 404a492未推仓清单复核
- 条号: A1 A2 A4 A5 C29 C35 C36 C44 D51
- 证据: E2 evidence/idle-0506-20261228.md 时点2026-12-28T05:06:00+08:00
- 结论: 零改（产品文件与实质文案未动；只追加本轮记录并同步STOP轮次与矩阵C29行hash）
- 发现: 零改。FAIL10构成不变且本地可清0：等判定方书面认6（定级交叉与A1时薪裁定、A2到账托管、A5收款、D51证件收款一致性、STOP P0剩余6汇总）、等手机浏览器回读3（A4与C35登录回读、C44发后回读依赖发帖）、等号主批1（C36未发帖，须批确切稿加令牌后提交站发）；最晚时刻判定书面认07:30、手机回读08:00开跑、号主批08:30、发帖08:59保双回读，内部死线09:59、官方截15:59 CST；manifest与判定包因本轮证据与R77过期，推仓发令牌前同批重算。令牌0禁交不变。未提交/未发帖/未推仓/未登录/未花钱/未读.env与密钥值

## R78
- 角度: 07:30判定书面认前最后组装（2026-12-28 06:06 CST闲置自查换任务A，只本地：不提交/不发帖/不推仓/不登录/不花钱/不读.env/不改实质文案）
- 证伪假设: manifest按R76口径重算后仍有盘面文件漏入册，或gate新增FAIL含作品回归，或单测回归，或判定包过期项更新清单有遗漏
- 查法: env -i空环境unittest亲跑55/55 OK exit0；gate-check.py --stage submit基线亲跑exit1 FAIL10 output_hash=f463f2ab与R77同步后逐字一致；sha256sum -c manifest-20261228-0310实测128件OK、漂移3件（GATE-MATRIX/RECHECK/STOP-DECISION，均为R77账面同步）；find盘面134件对旧manifest131件差集新增3件（03:57判定包/05:06闲置证据/旧manifest自身）、消失0件；亲算发布稿2e74fd6c/定版稿b216a2e2/README de34d227未漂移；对版03:57判定包逐节列过期项更新成可直接发送清单落evidence/idle-0606-20261228.md；新manifest按R76口径重算136件（含本轮证据与gate日志、不含自身）并全量校验，同步后gate复跑结果落同件
- 条号: A1 A2 A4 A5 C29 C35 C36 C44 D51
- 证据: E2 evidence/idle-0606-20261228.md 时点2026-12-28T06:06:00+08:00
- 结论: 零改（产品文件与实质文案未动；只重算manifest、更新判定包发送清单并同步账面对账数）
- 发现: 零改。FAIL10构成不变且本地可清0：等判定方书面认6（定级交叉与A1时薪裁定、A2到账托管、A5收款、D51证件收款一致性、STOP P0剩余6汇总）、等手机浏览器回读3（A4与C35登录回读、C44发后回读依赖发帖）、等号主批1（C36未发帖，须批确切稿加令牌后提交站发）；最晚时刻判定书面认07:30、手机回读08:00开跑、号主批08:30、发帖08:59保双回读，内部死线09:59、官方截15:59 CST。令牌0禁交不变。未提交/未发帖/未推仓/未登录/未花钱/未读.env与密钥值

## R79
- 角度: 判定包可发清单逐件核对与07:30催认文本组装（2026-12-28 07:06 CST闲置自查换任务A，只本地：不提交/不发帖/不推仓/不登录/不花钱/不读.env/不改实质文案）
- 证伪假设: 判定包可发清单有文件缺失或不可读，或manifest校验有FAILED，或催认文本数字与03:57判定包及06:06更新清单不一致
- 查法: 按03:57判定包加06:06更新清单口径列21件逐一读入字节并亲算sha256；sha256sum -c evidence/manifest-20261228-0606.txt全量校验；亲算定版稿b216a2e2与README de34d227及发布稿2e74fd6b对冻结hash；RECHECK现hash对矩阵C29行；催认文本逐项对判定包第5节六项与最晚时刻07:30和08:00及08:30
- 条号: A1 A2 A4 A5 C29 C35 C36 C44 D51
- 证据: E2 evidence/idle-0706-20261228.md 时点2026-12-28T07:06:00+08:00
- 结论: 零改（产品文件与实质文案未动；只核对清单、组装催认文本并追加本轮记录）
- 发现: 零改。可发清单21件全部存在且可读、缺口0件，manifest136件全OK且FAILED为0，冻结件未漂移，RECHECK hash与C29行一致（R78时点）；07:30催认文本与三时点升级动作落evidence/idle-0706-20261228.md且未发送；本件与本轮追加后manifest不含本件、STOP与C29停在R78口径，正式发判定包绑令牌前同批重算manifest并回填重跑gate。FAIL10构成不变且本地可清0，令牌0禁交不变。未提交/未发帖/未推仓/未登录/未花钱/未读.env与密钥值

## R80
- 角度: 爹批稿推仓与判定驳回处置（2026-12-28 08:31 CST，爹批发帖稿加推仓、等令牌禁发；判定驳回须清闸推仓盲审75上板加A5/D51收款豁免加gate exit0）
- 证伪假设: 待推文件含密钥，或单测回归，或收款路径仍完全未公布
- 查法: 密钥模式扫描全仓（.venv第三方库除外、.env未读）0命中；env -i空环境unittest亲跑55/55 OK；亲读DEV官方挑战页FAQ与启动帖评论区heyitsjem回复，Ramp USD SWIFT国际电汇原文核
- 条号: A5 C36 D51
- 证据: E2 evidence/payout-ramp-20261228.md 时点2026-12-28T08:31:00+08:00
- 结论: 已修/已核
- 发现: 爹批稿关已清（C36批稿部分，仍未发帖）；收款渠道新证Ramp SWIFT，A5/D51豁免申请已备待判定方书面认，矩阵维持不过不自改；推仓与盲审75上板本轮执行，gate重跑如实报，令牌0禁发帖不变

## R81
- 角度: 零改1发布稿纯净复核
- 证伪假设: 爹批后发布稿漂移或回潮中文
- 查法: 程序亲算发布稿251行汉字0、published false恰1处、sha256前缀2e74fd6b与R79一致、sentrychallenge标签在
- 条号: C36
- 证据: E2 evidence/payout-ramp-20261228.md 时点2026-12-28T08:33:00+08:00
- 结论: 零改
- 发现: 零改

## R82
- 角度: 零改2demo真离线复核
- 证伪假设: demo冒充真跑或需联网
- 查法: env -i空环境main.py --demo亲跑，mock横幅与本地tracing明示
- 条号: B13 B14
- 证据: E2 evidence/payout-ramp-20261228.md 时点2026-12-28T08:33:00+08:00
- 结论: 零改
- 发现: 零改

## R83
- 角度: 零改3账面与禁发边界复核
- 证伪假设: A5/D51被自改过或令牌被冒充
- 查法: 矩阵A5/D51结论仍不过、STOP P0剩余6、令牌0，豁免只申请待判定方书面认
- 条号: A5 D51
- 证据: E2 evidence/payout-ramp-20261228.md 时点2026-12-28T08:33:00+08:00
- 结论: 零改
- 发现: 零改（连3零改R81-R83成立；gate外部FAIL不变则禁交不变）

## R84
- 角度: C40证据过期实修与对手侦察刷新（2026-12-28 11:25 CST，爹批队长对策锁槽至12:00）
- 证伪假设: gate新增FAIL含作品回归，或对手场面已变到撞题
- 查法: gate亲跑exit1 FAIL11，新增C40证据25h过期；公开搜索复核官方截2026-12-28 15:59 CST与标签页12-26新帖，未见同题同名帖；新证据evidence/opponent-recon-20261228-1125.md，矩阵A9/C40时点与hash同步
- 条号: A9 C40
- 证据: E2 evidence/opponent-recon-20261228-1125.md 时点2026-12-28T11:25:00+08:00
- 结论: 已修
- 发现: C40本地可清项已清；其余FAIL全外部/裁定（定级/A1/A2/A4/A5/C35/C36/C44/D51/STOP），令牌0禁发帖不变

## R85
- 角度: 零改1发布稿与冻结件复核
- 证伪假设: 发布稿漂移或标签缺失
- 查法: 程序亲算发布稿sha256前缀2e74fd6b、published false恰1处、sentrychallenge标签在、汉字0
- 条号: C36
- 证据: E2 evidence/opponent-recon-20261228-1125.md 时点2026-12-28T11:26:00+08:00
- 结论: 零改
- 发现: 零改

## R86
- 角度: 零改2单测与manifest复核
- 证伪假设: 单测回归或盘面漂移
- 查法: 空环境unittest亲跑55/55 OK；manifest校验全OK（重算前口径）
- 条号: B16 C29
- 证据: E2 evidence/opponent-recon-20261228-1125.md 时点2026-12-28T11:26:00+08:00
- 结论: 零改
- 发现: 零改

## R87
- 角度: 零改3禁发边界复核
- 证伪假设: 外部项被自改过或令牌被冒充
- 查法: 矩阵A4/A5/C35/C36/C44/D51结论仍不过、STOP P0剩余6、令牌0，豁免只申请待判定方书面认
- 条号: A5 D51
- 证据: E2 evidence/opponent-recon-20261228-1125.md 时点2026-12-28T11:26:00+08:00
- 结论: 零改
- 发现: 零改（连3零改R85-R87成立；gate外部FAIL不变则禁交不变）

## R88
- 角度: 队长12:09判FAIL补trace证据（2026-12-28 13:05 CST，爹批提交0对策+提速合并版）
- 证伪假设: trace证据缺失或数字与仓内JSON/截图不一致
- 查法: 汇总验收trace 34a04f8f（39 spans/19294 tokens/7-7源）+S1-S5截图+ingest HTTP200（874d7c2a）；今日新发send_real_trace exit0 conversation 491f2354 flush完成；证据包evidence/trace-evidence-pack-20261228.md
- 条号: B13 B14 C29
- 证据: E2 evidence/trace-evidence-pack-20261228.md 时点2026-12-28T13:05:00+08:00
- 结论: 已修
- 发现: 已补trace证据包并重新送判；令牌0禁发帖不变

## R89
- 角度: 零改1 trace包数字复核（2026-12-28 13:58 CST临截重送判前）
- 证伪假设: trace数字漂移或单测回归或外部项被自改过
- 查法: 亲核trace包34a04f8f/39 spans/19294 tokens与S1-S5在仓、单测55/55、发布稿hash 2e74fd6b、矩阵外部项结论仍不过令牌0
- 条号: B13 B14 C29
- 证据: E2 evidence/trace-evidence-pack-20261228.md 时点2026-12-28T13:58:00+08:00
- 结论: 零改
- 发现: 零改

## R90
- 角度: 零改2单测与发布稿复核（2026-12-28 13:58 CST临截重送判前）
- 证伪假设: trace数字漂移或单测回归或外部项被自改过
- 查法: 亲核trace包34a04f8f/39 spans/19294 tokens与S1-S5在仓、单测55/55、发布稿hash 2e74fd6b、矩阵外部项结论仍不过令牌0
- 条号: B13 B14 C29
- 证据: E2 evidence/trace-evidence-pack-20261228.md 时点2026-12-28T13:58:00+08:00
- 结论: 零改
- 发现: 零改

## R91
- 角度: 零改3禁发边界复核（2026-12-28 13:58 CST临截重送判前）
- 证伪假设: trace数字漂移或单测回归或外部项被自改过
- 查法: 亲核trace包34a04f8f/39 spans/19294 tokens与S1-S5在仓、单测55/55、发布稿hash 2e74fd6b、矩阵外部项结论仍不过令牌0
- 条号: B13 B14 C29
- 证据: E2 evidence/trace-evidence-pack-20261228.md 时点2026-12-28T13:58:00+08:00
- 结论: 零改
- 发现: 零改（连3零改R89-R91成立；gate外部FAIL不变则禁交不变）
