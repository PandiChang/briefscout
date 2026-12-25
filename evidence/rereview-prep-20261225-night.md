# BriefScout 明日重审准备（2026-12-25 夜 23:22 起）
盲审67/100（功能22/30 证据20/25 表达13/20 合规12/25）差M底线75共8；
gate submit档 FAIL=10 NI=0（evidence/gate-check-20261225-night.log）；
内部死线2026-12-26，官方截2026-12-28 15:59 CST。未发帖未提交未花钱，禁交不变。

## 一、P0/FAIL 逐项剩余（gate FAIL10 拆解）
| 条 | 严重度 | 状态 | 卡谁/怎么清 |
|---|---|---|---|
| 定级交叉时薪$0.50 USD/h<陪跑$2.00 | — | 不过 | 号主裁定（陪跑明说/止损），管线不自改概率0.01 |
| A1 预期时薪 | P1 | 不过 | 同上，号主裁定 |
| A2 兑付未核实 | P1 | 不过 | 主办方收款口径未公布，预期$0.00 USD |
| A4 资格/提交通道 | P0 | 不过 | DEV登录态未源头回读（公开账号已证，见下） |
| A5 收款路径 | P0 | 不过 | 官方未公布渠道、W-8BEN未明示，获奖后问主办 |
| C35 报名源头回读 | P0 | 不过 | 同A4，须活浏览器登录回读 |
| C36 已提交回读 | P0 | 不过 | 未发帖；须盲审≥75+gate exit0+令牌+号主批准后发 |
| C44 提交后回读 | P0 | 不过 | 未发帖未到期；计划已备（发后1h+截前6h） |
| D51 领奖证件/收款一致 | P0 | 不过 | 同A5 |
| STOP P0剩余5 | — | 不过 | 上列P0清零才归零 |
今晚本地可清的已清（见下）；剩余全部卡号主裁定/活浏览器/主办方口径/发帖本身，
无本地文件能冒充清零。

## 二、今晚真修（本地文件，2026-12-25夜）
1. 新增 DEV-POST-PUBLISH-ONLY.md：从定版稿程序抽取纯英文发布正文
   （sha256 b7d922df3451bd5cbee4ee10577c2c2db6e10309ff4024113cfb004a61e6cf95），
   汉字0、官方7节齐（What I Built/Demo/Code/How I Traced/What the Traces
   Showed/Traces and Screenshots/Bonus）、frontmatter tags
   devchallenge,sentrychallenge、published:false 保留——防内部状态节/中文
   对照误发进帖；批准提交步才在DEV编辑器里翻published:true。
2. README修两处失实：删「re-fetches duplicate URLs across runs」（缓存
   进程内、对比跑每跑新进程、贡献为零，与帖内口径对齐）；
   llm.py布局行「(Groq)」改免费预设清单；布局表加发布稿行。
3. 冻结hash重算（README已改，旧45d8faf1作废）：DEV稿
   3106c433d739cbd88e781195d5a274ca73948ff07cea72e89cdb6c07d3e8d439 +
   README ff46ae76be7a382e65fa298d686c5fcb903879283ba47f9eb85a3e76fe2eabd4
   拼接sha256 = 50d7a9dab0cf151c0cdf47dd18f9ab89cad6dd3bf488841d450cbe818d48bb46，
   已写入GATE-MATRIX表头+STOP-DECISION。
4. 证据包更新：gate日志链接换夜跑log、加发布稿/S1·S5 PNG/盲审修复/
   夜备直链（evidence/evidence-pack-20261225.md）。
5. 亲跑复核：单测51/51 OK；main.py --demo exit0；真跑复算
   v1 165963/452.0 v2 156610/312.1 与帖/README一致；密钥模式grep 0命中。

## 三、DEV账号回读（今晚公开层已回读，登录层待父路）
- 公开只读已证（2026-12-25夜搜索+直读）：DEV账号 pandichang 存在，
  PoolBirth帖 https://dev.to/pandichang/poolbirth-birth-certificates-for-solanas-newest-pools-4ng2
  已发布（2026-12-21T13:29:45Z，更新同日13:52:38Z）。只证账号存在且
  能发帖，不证当前登录态/编辑器入口，故A4/C35仍不过、不冒充。
- 登录层方案（保存登录优先、不重复催号主）：
  1. 父路先查保险库有无dev.to保存登录——有记录管线自用，绝不弹卡；
     LongTail/PoolBirth发帖史说明登录路线曾通，优先找那条保存路线。
  2. 云端浏览器试保存登录进 dev.to，核：右上头像用户名=pandichang、
     Create Post入口可达、编辑器frontmatter/tags可填
     devchallenge+sentrychallenge、挑战页模板入口一致；截图存
     evidence/dev-readback/。只读核查，不建草稿不发帖。
  3. 云端撞验证/登录墙：换手机浏览器（保存登录优先），不耗云端；
     同一路线失败两次即停，攒批一次报号主（说明卡在哪+要她做什么），
     不逐次弹卡、不重复催。
  4. 回读齐（用户名+入口+模板三截图）才许把A4/C35改过并重跑gate；
     建未发布草稿属外部写，须号主批准后才做，默认不做。

## 四、明日换人重审包清单（2026-12-26，内部死线日）
仓 https://github.com/PandiChang/briefscout（head以今晚推仓后为准，包内写明）
- [ ] DEV-POST-PUBLISH-ONLY.md（发布正文，冻结对象之一）
- [ ] DEV-POST-FINAL-20261224.md（英+中对照，号主报批用）
- [ ] README.md（首屏16/16结果表+复算命令，冻结对象之一）
- [ ] evidence/real-runs/SUMMARY.md + 逐跑JSON（usage可复算）
- [ ] evidence/screenshots/S1-S5（S1/S5 PNG已内嵌帖内）
- [ ] evidence/demo/briefscout-demo.mp4（36秒）+demo-run日志
- [ ] evidence/blind67-fix-20261225.md（67分项+P1修复+模板直读）
- [ ] evidence/night-prep-20261225.md（C39口径/C44计划/DEV换路）
- [ ] 本文件（P0逐项/今晚真修/DEV公开回读/重审清单）
- [ ] GATE-MATRIX/ISSUES/STOP-DECISION/RECHECK（R1-R41，尾连3零改）
- [ ] gate日志 evidence/gate-check-20261225-night2.log（今晚重跑，FAIL如实）
- 评分表按盲审67同维度：功能/30 证据/25 表达/20 合规/25，M底线75；
  官方评审三项映射（Meaningful use of Sentry Agent Tracing/traces讲解
  清晰度/Originality，平局看positive reactions）请盲审者逐项对帖节。
- 结论只许三值：放行送互检/打磨后重审/砍；问题一次列全
  （位置/问题/修法/严重度）。今日盲审一轮已用，明日新轮。
- 重审前父路先做：DEV登录层回读（上节）+号主时薪陪跑裁定——
  两项不清，合规维大概率仍压分、gate仍FAIL，须在包内明示不藏。
