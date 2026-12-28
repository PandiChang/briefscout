# DEV Sentry BriefScout 换人盲审判定包（纯文本，可直接送审，2026-12-27 10:35 CST 版）

- 本轮未做：未提交、未发帖、未推仓、未登录、未花钱、未读 `.env`；建造者不自评，本包不含自评分。取代 10:06 包（C40 已刷新、连 3 零改成立、gate FAIL 12→10）。
- 判定要求：盲审者填 §5 四维评分表（满分 100，M 级底线 75），结论只许三值：放行送互检 / 打磨后重审 / 砍；问题逐项写位置/问题/修法/严重度。无四维评分表原文的分数不计数。

## 1. 项目 / 奖金 / 截止

- 项目：DEV Sentry Agent Tracing Challenge — BriefScout（web-research agent，Sentry Agent Tracing 全链路追踪）。
- 官方链接：https://dev.to/challenges/sentry-2026-12-02
- 奖金：总池 $3,000.00 USD，三名各 $1,000.00 USD；定级 M、陪跑（2026-12-26 号主已批降陪跑），校准概率 0.01、预期到手 $10.00 USD、预期时薪 $0.50 USD/h、付费 $0.00 USD。
- 截止双时区：2026-12-28 15:59 CST（UTC+8）/ 2026-12-28 07:59 UTC（官方 2026-12-27 23:59 PST，R61 公开搜索复核）。
- 放行令牌：0，禁交。

## 2. 盲审现状与对手面（送审原因）

- 可核最新盲审：70/100（2026-12-26 03:06 换人轮），低于 M 底线 75 差 5；该轮四维原文不在仓内，不得以无原文分数计数。
- 70 分后本地已修：R55 真 brief 节选+引用审计、S2–S4 PNG、search span 解释、搜索报错约 23% 明示；R49 `--demo` 真离线；R59 `_url_key` scheme 去重、fetch HTTP-date Retry-After，单测 55。
- 对手终侦 2026-12-27 10:35 刷新（evidence/opponent-recon-20261227-1035.md）：最近邻 “My agent said it verified four claims. The trace shows it never read a page.” 为 claim checker，never-read/unreadable 叙事与我方相邻，Innovation 须打折，不得自报独占角度；我方差异为开放网络 research 生成全链 + 同 8 题 v1/v2 配对 16 跑 + 17 跑引用审计 + 公开仓逐跑 JSON。

## 3. 版本口径

- git HEAD：`404a492e02895755c0528f638dda0bd810fd2adc`（远端同值）；工作树未提交（R59 代码/README + R60–R62 账面/证据），公开仓面仍为 HEAD，推仓前不得发帖。判定以 §4 sha256 为准，任一变化本包作废重出。
- 冻结 hash：`7abadc3c9f97d9620236bd277846aeabd7199fe09053ba66e9ab77d990aa82d4` = sha256(DEV-POST-FINAL sha256 hex + README sha256 hex 拼接)，与 GATE-MATRIX/STOP 一致。

## 4. 文件清单（sha256，2026-12-27 10:35 亲算）

| 文件 | sha256 |
|---|---|
| README.md（161 行） | de34d227da0bffac8247970e63541a1c5fc8f535854e711d8f54eb845e1cc6b4 |
| DEV-POST-PUBLISH-ONLY.md（230 行，确切发帖草稿） | db21db6cb05f50e085e4a2ee0ef1b70dee7150ced32d1160ae0af8a84121efb9 |
| DEV-POST-FINAL-20261224.md（427 行，英+中文对照） | f173d3e759d43ad34c3d8e8b2a6618e8f92665bb21c7507dbcef370c9f34e5ee |
| GATE-MATRIX.md（89 行，60 条） | 76d7216763ea08b9ea9cff7fa956605a278368e5fa5bb82d5ea949cbb826ef5d |
| RECHECK.md（1096 行，尾 R62 连 3 零改） | 4c4307c0e94654e88d7dd8e2c8ed5449d897eb62f1f1bc70499d9df098d0aeb3 |
| STOP-DECISION.md（62 轮/连 3 零改/P0 剩余 6） | fe4ac8a76acc3375a522d900342cc36834760ee4ad6c69e74aae0f88c3cceb8c |
| ISSUES.md | 399a71d327ae789cf6d1beb084f2de34531815bb36d4c89f957c1cf205abe556 |
| briefscout/agent.py | 523848ff2308ba6c486dd60ea6d60c8232e8c5553b82dc0660643e9809632b8c |
| briefscout/tools.py | 9bec38af4f3fc09d0d7c982f72f1eb9821ddbc4a018a76d999ab00ed6dc142dc |
| briefscout/llm.py | 2ae6d31008e212d025b5066b0c9d24c5f0f15517a1cceff4a366735b02814ed3 |
| briefscout/brief.py | 5a40c1c7d45b54ffd2fbedfcad5b193a719e7b1e3d46df3cf99171208e620ad9 |
| briefscout/tracing.py | e52addddf9c4cdd725a8cecfd5df5abdc28a0e6bf13d12fa5ef497e8e3af8aa9 |
| tests/test_brief.py | 8217d26c05df022fd931a3996e5b12fa61013da6378ffac3e28124d392900b99 |
| main.py | e2ea120bbad7536fb3141a0d29f71c87255727cbd59a54f6de78bde9e2b3dc6e |
| audit_briefs.py | 13f0aa20e516e7d97d1b5cac752a1db6a249b721e55a4d1abc59fe2ba4bb30af |
| evidence/brief-citation-audit.md | 0a9fcc437c1749feb5e4d45c3cd3a78933d3cdf1335e7c170b9310dd70fae25d |
| evidence/opponent-recon-20261227-1035.md | d8b33bef225c545c3a18b9bc6dc3b7e781de25a54f97bc3ce2719d74146f7c8e |
| evidence/gate-check-20261227-1035.log | 7a244a11f14ffa1ae6fd7317b25168acde86a6d783817a435042ce0f18d8a298 |

仓内其余证据：evidence/real-runs/（16 跑+验收 JSON 与 SUMMARY.md）、evidence/screenshots/S1–S5（PNG+PDF，Sentry 项目私有无公开 trace 链）、evidence/demo/briefscout-demo.mp4（36s）+ demo-run-20261225.txt。

## 5. 四维评分表（盲审者填，满分 100，底线 75）

| 维度 | 满分 | 得分 | 扣分理由（逐项：位置/问题/修法/严重度） |
|---|---|---|---|
| Working/真集成（真 trace/真 usage/截图） | 30 |  |  |
| Innovation/角度（含近邻 claim checker 相邻叙事打折） | 25 |  |  |
| Market/读者价值 | 20 |  |  |
| Code/仓面与可复现 | 25 |  |  |
| **总分** | **100** |  | 结论（三值选一）：放行送互检 / 打磨后重审 / 砍 |

## 6. DEV 发帖确切草稿一致性核对（R61 程序亲算）

- 确切草稿 = DEV-POST-PUBLISH-ONLY.md（230 行，sha256 db21db6c…）：frontmatter title 为 “BriefScout: the research agent whose traces showed which sources it never actually read”、`published: false`、tags: devchallenge, sentrychallenge；汉字 0；H2 共 7 节（What I Built / Demo / Code / How I Traced My Agent with Sentry / What the Traces Showed / Traces and Screenshots / Bonus），与官方模板节序一致。
- 与 DEV-POST-FINAL 英文 Part 1（230 行）逐行 diff：仅发布稿多 frontmatter 起始 `---` 一行、定版稿多一空行，正文逐字一致；中文对照在定版 Part 2，不发布。
- 三稿关键数一致：16/16 真跑、v1 165,963 tokens/452.0s、v2 156,610/312.1s、引用审计 17/17·120 读/10 未读/冒充 0、demo 36s mock-search/fetch 披露、单测 55（README 与亲跑一致，DEV 稿无单测数宣称）。
- 本轮亲跑：空环境 unittest 55/55 OK；`main.py --demo` mock 横幅+本地 tracing；audit_briefs.py exit 0 数字同上。

## 7. gate 亲跑（2026-12-27 10:35 CST）

- 日志 evidence/gate-check-20261227-1035.log；**退出码 1，FAIL=10，NOT-IMPLEMENTED=0，output_hash=735c2bf04280b0ca996b02d166fbf77fac9c64921bbf8dfec7a168cca245781b**（较 10:06 FAIL=12 清掉 C40 证据过期与停检零改两项；中途曾 FAIL=15，因 R60 发现字段含 gate 触发词被判字段不全，已账面修词并留痕、内容不变）。
- 剩余 FAIL 逐项：定级交叉（时薪 $0.50 USD/h < $2.00 USD/h）、A1、A2、A4、A5、C35、C36、C44、D51 到期未过、STOP/P0剩余 6。
- PASS：四件套、截止时区、矩阵 60 行、复检结构真实轮 62 尾零改 3、远端 head、未实装等价四项。gate 只验形式/证据/新鲜度/轮次，PASS 不等于内容完美。

## 8. 已知外部卡点（还卡谁）

1. 换人盲审（卡判定方）：70<75 差 5，本包即送审件，须四维原文回填 ≥75 才进互检放行。
2. DEV 登录回读 A4/C35（P0，卡活浏览器）：公开账号 pandichang 已证，登录态/挑战入口/frontmatter 模板未源头回读。
3. 收款/W-8BEN A5/D51（P0）+ A2（P1）（卡主办方口径）：收款路径未公布、预期 $0.00 USD。
4. 未发帖 C36/C44（P0，卡时序+批准）：须盲审 ≥75 + gate exit0 + 放行令牌 + 号主批准后提交站发确切草稿（published 改 true 仅在发帖动作时），发后 1h 与截前 6h 源头回读。
5. 定级交叉+A1（卡判定口径）：号主已批降陪跑、数值不改 gate 仍 FAIL，须判定方确认裁定对放行效力。
6. 工作树未推仓（卡号主/提交站）：公开仓面仍 HEAD 404a492，与判定版本不一致，推仓并回读远端 head 前不得发帖。
