# DEV Sentry BriefScout 换人盲审判定包（纯文本，可直接送审）

- 整理时点：2026-12-27 10:06 CST（闲置自查派活，只本地）
- 本轮未做：未提交、未发帖、未推仓、未登录、未花钱、未读 `.env`；建造者不自评，本包不含自评分。
- 判定要求：盲审者填 §5 四维评分表（满分 100，M 级底线 75），结论只许三值：放行送互检 / 打磨后重审 / 砍；问题逐项写位置/问题/修法/严重度。无四维评分表原文的分数不计数（此前可核盲审 70/100 无四维原文，见 §2）。

## 1. 项目 / 奖金 / 截止

- 项目：DEV Sentry Agent Tracing Challenge — BriefScout（小 web-research agent，Sentry Agent Tracing 全链路追踪）。
- 官方链接（GATE-MATRIX 表头）：https://root.benhalpern.com/challenges/sentry-2026-12-02
- 奖金：总池 $3,000.00 USD，三名各 $1,000.00 USD；定级 M、角色陪跑（2026-12-26 号主已批降陪跑），校准概率 0.01、预期到手 $10.00 USD、预期时薪 $0.50 USD/h、付费 $0.00 USD。
- 截止双时区：2026-12-28 15:59 CST（UTC+8）/ 2026-12-28 07:59 UTC。
- 建造者：常盼娣管线；裁定人：号主；放行令牌：0，禁交。

## 2. 盲审现状（送审原因）

- 可核最新盲审：70/100（2026-12-26 03:06 换人轮，GATE-MATRIX 表头「复检者：换人盲审70」），低于 M 底线 75，差 5；该轮四维分项原文不在仓内，不得以无原文分数计数。
- 70 分后本地已修（待本轮重审验分）：R55 真 brief 节选+引用审计、S2–S4 转 PNG 并嵌 S3、search span 时长解释、搜索报错约 23% 明示；R49 `--demo` 真离线修复+标题口径修正；R59 `_url_key` scheme 变体去重、fetch 解析 HTTP-date 形式 Retry-After（封顶 5s），单测 53→55。

## 3. 版本口径（判定对象，务必按此版本评）

- git HEAD：`404a492e02895755c0528f638dda0bd810fd2adc`（远端 head 同值，gate PASS「远端head: 404a492e0289」）。
- 工作树未提交：R59 改动 8 文件（GATE-MATRIX.md、ISSUES.md、README.md、RECHECK.md、STOP-DECISION.md、briefscout/agent.py、briefscout/tools.py、tests/test_brief.py）+ 未跟踪证据 3 件（evidence/gate-check-20261227-1006.log、evidence/mutual-check-pack-20261227-0506.md、evidence/r59-local-fix-20261227.log）+ 本包。推仓未做，仓面公开版仍为 HEAD；判定以本包文件清单的 sha256 为准，任一文件 hash 变化本包作废须重出。
- 冻结 hash：`7abadc3c9f97d9620236bd277846aeabd7199fe09053ba66e9ab77d990aa82d4`，复算式 sha256(DEV-POST-FINAL-20261224.md 的 sha256 hex + README.md 的 sha256 hex 拼接)，2026-12-27 10:06 亲算与 GATE-MATRIX/STOP-DECISION 一致。

## 4. 文件清单（sha256，2026-12-27 10:06 亲算）

| 文件 | sha256 |
|---|---|
| README.md（161 行） | de34d227da0bffac8247970e63541a1c5fc8f535854e711d8f54eb845e1cc6b4 |
| DEV-POST-PUBLISH-ONLY.md（230 行，发布稿） | db21db6cb05f50e085e4a2ee0ef1b70dee7150ced32d1160ae0af8a84121efb9 |
| DEV-POST-FINAL-20261224.md（427 行，英正文+中文对照） | f173d3e759d43ad34c3d8e8b2a6618e8f92665bb21c7507dbcef370c9f34e5ee |
| GATE-MATRIX.md（89 行，60 条） | a0913517e2f8947e93b4ac8b41ed826faaa4e3522b1a7e5a497788046b69910a |
| RECHECK.md（1078 行，尾轮 R60） | f891476a4512c0dd43bf24c9c9a7419bc4c776b025bda44a920ff31476acb47f |
| STOP-DECISION.md | c6b62ae9a42fb250ee560c012a8d9083a5c414cd53abd0dd3126493f5b12f153 |
| ISSUES.md | 3bbed4bc35c5b133b9ebbb2ba678de972c76add380e3684cfa4d2c59256d1a67 |
| briefscout/agent.py | 523848ff2308ba6c486dd60ea6d60c8232e8c5553b82dc0660643e9809632b8c |
| briefscout/tools.py | 9bec38af4f3fc09d0d7c982f72f1eb9821ddbc4a018a76d999ab00ed6dc142dc |
| briefscout/llm.py | 2ae6d31008e212d025b5066b0c9d24c5f0f15517a1cceff4a366735b02814ed3 |
| briefscout/brief.py | 5a40c1c7d45b54ffd2fbedfcad5b193a719e7b1e3d46df3cf99171208e620ad9 |
| briefscout/tracing.py | e52addddf9c4cdd725a8cecfd5df5abdc28a0e6bf13d12fa5ef497e8e3af8aa9 |
| tests/test_brief.py | 8217d26c05df022fd931a3996e5b12fa61013da6378ffac3e28124d392900b99 |
| main.py | e2ea120bbad7536fb3141a0d29f71c87255727cbd59a54f6de78bde9e2b3dc6e |
| audit_briefs.py | 13f0aa20e516e7d97d1b5cac752a1db6a249b721e55a4d1abc59fe2ba4bb30af |
| evidence/brief-citation-audit.md | 0a9fcc437c1749feb5e4d45c3cd3a78933d3cdf1335e7c170b9310dd70fae25d |
| evidence/r59-local-fix-20261227.log | b858aa3b821b22c9c158cebff7880638c053a9091e98c0d8a0ca4e0c8cd9ecc8 |
| evidence/gate-check-20261227-1006.log | 97609433465041add5944e3446f74b56c842f1a7800ce17d836010548f27d2b6 |

仓内其余证据（判定方按需取）：evidence/real-runs/（16 跑对照+验收逐跑 JSON 与 SUMMARY.md）、evidence/screenshots/S1–S5（PNG+PDF，Sentry 项目私有无公开 trace 链）、evidence/demo/briefscout-demo.mp4（36s）+ demo-run-20261225.txt、evidence/mutual-check-pack-20261227-0506.md（05:06 互检备包）。

## 5. 四维评分表（盲审者填，满分 100，底线 75；维度口径沿用 evidence/blind-review-pack-20261225.md）

| 维度 | 满分 | 得分 | 扣分理由（逐项：位置/问题/修法/严重度） |
|---|---|---|---|
| Working/真集成（真 trace/真 usage/截图） | 30 |  |  |
| Innovation/角度 | 25 |  |  |
| Market/读者价值 | 20 |  |  |
| Code/仓面与可复现 | 25 |  |  |
| **总分** | **100** |  | 结论（三值选一）：放行送互检 / 打磨后重审 / 砍 |

## 6. 作品自报关键数（供判定方核，非盲审分；2026-12-27 10:06 三稿一致性亲核全对版）

- 真跑 16/16（2026-12-25，免费模型 upstage/solar-mini-4-5-free，自付 $0.00 USD）：v1 165,963 tokens / 452.0s，v2 156,610 tokens / 312.1s（约快 31%、少约 6% tokens）。README、发布稿、定版稿英+中文对照四处一致。
- 引用审计（audit_briefs.py，机械核查非质量评级）：17/17 brief、120 源读 / 10 未读、未读源冒充引用 0、10/10 未读在 Sources 标注 could not be read。三稿一致。
- demo 36s 为 mock-search/fetch 录屏，模型为真免费档 kilo 调用、录制早于 `--demo` 强制全离线，三稿均已明示披露；`--demo` 现为全离线 mock（R49 修）。
- 单测：README 记 55 unit tests，与 R59 空环境亲跑 55/55 一致；两版 DEV 稿无单测数宣称，无漂移。
- 发布稿纯净度亲算：汉字 0、frontmatter `published: false`、tags: devchallenge, sentrychallenge、H2 共 7 节。
- 矩阵证据 sha256：B27（定版稿 f173d3e7…）、C32（README de34d227…）与现文件亲算一致。

## 7. gate 亲跑结果（2026-12-27 10:06 CST 本轮亲跑）

- 命令：`gate-check.py --stage submit`（脚本 ~/workspace/bounty-scan5/gate-enforcement/scripts/gate-check.py，script_hash=25f2585058e6cb38444ee6c97daab5ec660751d82f03f8f19af7d61b364825e7），日志 evidence/gate-check-20261227-1006.log。
- **退出码 1，FAIL=12，NOT-IMPLEMENTED=0，output_hash=396680f032c86e243373337147b0012d9dc110a933ce10d200f05642f2191c1f。**
- FAIL 原文逐项：
  1. `FAIL 定级交叉: 预期时薪 $0.50 USD/h 低于陪跑下限 $2.00 (v2 0.4)`
  2. `FAIL A1/到期未过: 到期条目结论不过, 不进下一阶段`
  3. `FAIL A2/到期未过: 到期条目结论不过, 不进下一阶段`
  4. `FAIL A4/到期未过: 到期条目结论不过, 不进下一阶段`
  5. `FAIL A5/到期未过: 到期条目结论不过, 不进下一阶段`
  6. `FAIL C35/到期未过: 到期条目结论不过, 不进下一阶段`
  7. `FAIL C36/到期未过: 到期条目结论不过, 不进下一阶段`
  8. `FAIL C40/证据过期: 证据43h前, 上限24h (v2 0.6)`（本轮新增：对手终侦证据时点 2026-12-25T15:20+08:00，须刷新）
  9. `FAIL C44/到期未过: 到期条目结论不过, 不进下一阶段`
  10. `FAIL D51/到期未过: 到期条目结论不过, 不进下一阶段`
  11. `FAIL 停检零改: 须连续3轮零改, 现尾0`（本轮新增：R59 真实修复轮尾归 0；R60 为零改 1，仍须连 3）
  12. `FAIL STOP/P0剩余: 6 非0`
- PASS 面：四件套齐、evidence 非空、截止时区、矩阵 60 行、复检结构「真实轮59 尾零改0」（gate 亲跑时点，R60 追加后为 60 轮）、远端 head 404a492e0289、未实装等价四项（fresh-clone/链接标题/密钥OCR/依赖漏洞与许可证）均有换人等价证据。日志自注：只验形式/证据存在与对应/新鲜度/轮次结构，PASS 不等于内容完美。
- 账面待同步（本轮未改，防与并行活冲突）：矩阵 C29 证据 sha256 仍记 R59 时点 c47bfa19…，RECHECK 追加 R60 后现值为 f891476a…；STOP-DECISION 总轮次/连续零改仍记 59/0，R60 后应为 60/1。gate 重跑前须由件主同步此两处并重算 C29 hash。

## 8. 已知外部卡点（还卡谁）

1. 换人盲审（卡判定方）：70<75 差 5，本包即送审件；须四维评分表原文回填，≥75 才进互检放行。
2. DEV 登录回读 A4/C35（P0，卡活浏览器）：公开账号 pandichang 已证（PoolBirth 帖 2026-12-21），登录态/挑战入口/登录层报名未源头回读。
3. 收款/W-8BEN A5/D51（P0）+ A2（P1）（卡主办方口径）：收款路径未公布、预期按 $0.00 USD，领奖证件/收款一致性未齐，往届到账/托管未核实。
4. 未发帖 C36/C44（P0，卡时序+批准）：发布稿已备（published: false），须盲审≥75 + gate exit0 + 放行令牌 + 号主批准后由提交站发，发后 1h 与截前 6h 两次源头回读。
5. 定级交叉+A1（卡判定口径确认）：时薪 $0.50 USD/h < 陪跑下限 $2.00 USD/h，号主已批降陪跑、数值不改 gate 仍 FAIL，须判定方确认该裁定对放行的效力。
6. C40 证据过期（卡本地刷新）：对手终侦证据超 24h，须刷新对手侦察并更新矩阵时点/hash 后重跑 gate。
7. 停检连 3 零改（卡复检轮次）：R60 零改 1，还须 2 轮真实零改复检（换角度，非灌水）。
8. 工作树未推仓（卡号主/提交站动作）：R59 改动+本包均在本地，公开仓面仍为 HEAD 404a492，评委可达面与判定版本不一致，推仓前不得发帖。
