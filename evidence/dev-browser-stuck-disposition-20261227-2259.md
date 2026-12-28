# BriefScout DEV 浏览器卡死处置（2026-12-27 22:59 CST）

## 核实（22:59 subagent.list 实查）
- 卡死路：agent `09620b21-08a9-417a-9987-9e79c4236809`，browser_task_id `browser-task:522862d3-f7cd-5292-889a-df7508e2f023`，owner scheduled `hourly-idle-check-v3` run `be18603d-bdb3-40cf-8245-6057d2e48242`；已运行 3081 秒、最近活动 2962 秒前（约49分钟无活动，与「卡47分钟」一致）。
- 其子路 browser_login `bc712e13-7cc7-4927-af60-2afaf13cf46f` 同样约49分钟无活动，疑卡登录步。
- 任务内容：22:06 闲置自查派的 BriefScout 只读入口回读（官方截 2026-12-28 15:59 CST、内部 09:59、盲审75、gate exit1 FAIL10、令牌0禁交）。
- 除此一路外，无其他 BriefScout DEV 浏览器路在跑（防双跑基线已核）。

## 关闭尝试结果
- 本子代理尝试 `subagent.close`（descendants）被拒：该 agent 属定时任务 owner，不在本子代理可关闭范围。**未关闭成功，不得报已关。**
- 须父路/主会话关闭：关 `09620b21-08a9-417a-9987-9e79c4236809`（browser task owner，关它即停整个浏览器任务），连带 login 子路一并停。关闭后回读确认 status 非 running 再重试。

## 排队重试（只读，单路，防双跑锁）
锁规则：旧路未确认关闭前，禁止新开任何 BriefScout DEV 浏览器路；确认关闭后只开 1 路，下单前先查 subagent.list 无同任务 running。
重试规格（照 19:58 交接，只读不填不发）：
1. 保存登录进 DEV 核用户名 pandichang 截图（有记录不弹卡；卡登录/验证超5分钟立刻停报，不耗、不让号主接管点验证，换手机浏览器排队）。
2. 实开 https://dev.to/challenges/sentry-2026-12-02 截图状态/截止原文/模板入口（队长裁定认截 12-28 15:59 CST、不认 Live Ended）。
3. 点模板入口实开编辑器核 tags 含 devchallenge,sentrychallenge 与七节序，只回读不填稿不发布不存草稿（自动存则记 URL 标未发布）截图。
4. 入口活→清 A4/C35，仍须 gate 清零+令牌+号主批稿+推仓回读一致才由提交站发；入口关→带时间戳截图留证不硬闯，问询稿在 live-ended-ruling-handoff-20261227-1958.md，发前号主批。
5. 时限：单路 15 分钟封顶，5 分钟无活动判卡关掉排队，不双开。

## 现状不变
gate exit1 FAIL10、令牌0禁交、未发帖未推仓未花钱；其余线照跑不受影响。
复检2遍：核在跑路数/时间戳防双跑，第二遍核关闭权限与重试只读边界。
