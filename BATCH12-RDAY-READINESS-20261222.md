# Sentry 批12建造4a R日就绪机检 — 2026-12-22 01:45 CST
$3,000 USD/3名，截12-28 15:59 CST，内部12-26。今日=最晚注册日R。
边界：未注册/未花钱/未提交/未发帖/未装包（装包涉网络下载，父会话攒批）。

## 本轮亲跑+两处纠错
- unittest 47/47 OK（1.217s）；`main.py --demo` exit0：mock模式明示、
  本地span日志11条（plan chat+2搜索+3×(fetch+summarize)+synthesize+
  invoke_agent），usage为None（mock无真token，如实）。
- 纠错1：samples/questions.txt 实为8题（3行注释+8题，PROGRESS/RECHECK
  旧记8题），批11「11题」误数注释行。v1/v2对照=8题×2版=16跑；
  验收先1题（第2题token usage主题），usage非空才跑批。
- 纠错2/新发现：本机三依赖全缺——sentry_sdk/ddgs/trafilatura均未安装
  （importlib实查False）。只填DSN不装包=零trace（代码会明示
  disabled_reason，不会假成功，但白烧R日）。R日顺序必须：
  ①pip install -r requirements.txt（sentry-sdk>=3,<4/ddgs/trafilatura，
  一次下载父会话攒批）→②注册Sentry+Groq填.env→③验收1题看usage非空
  +Sentry端Conversations有run→④才跑16跑对照。①未做前注册了也验不了。

## 隐私门复核（换角度）
tracing.py _sentry_attributes：query/source.url与gen_ai.*.messages/
system_instructions/tool.call.arguments在record_messages关时全 withheld，
开时才发；tests含opt-in用例（test_record_messages_opt_in_sends_content）。
本地span日志含全文只落本机、不外发。提交跑才开
BRIEFSCOUT_RECORD_MESSAGES=1（自有测试题），口径不变。

## 卡谁/下一棒
推荐A Sentry今日先推（推荐）：爹Google登录/验证码约10分钟+父会话
装包攒批一张卡。晚1天缩4题、晚于12-24降格/结案。整件完美0、P0未清、
gate未过禁交、无令牌、真trace零。
