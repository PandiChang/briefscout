# DEV Sentry BriefScout 互检判定包（2026-12-27 12:06 CST 组包）

- 项目：DEV Sentry Agent Tracing Challenge（BriefScout）
- 奖金：总池 $3,000.00 USD，三名各 $1,000.00 USD；收款路径主办方未公布，预期按 $0.00 USD 打折（见 A5）
- 截止：2026-12-28 15:59 CST / 2026-12-28 07:59 UTC（官方 2026-12-27 23:59 PST）
- 定级：M 级（陪跑，2026-12-26 号主已批降陪跑），盲审底线 75
- 本包性质：只申请互检判定（放行/驳回+问题清单）。**不等于可发帖**：gate 仍 FAIL=10、放行令牌 0、未推仓、DEV 登录未回读、收款/W-8BEN 未清、未发帖，以上未清前禁交禁发帖。本包未提交/未发帖/未推仓/未登录/未花钱/未读 `.env` 与任何密钥。

## 版本标识

- 公开仓 HEAD：`404a492`（gate 远端 head 回读 PASS：404a492e0289）
- 工作树含未推仓改动（P0，见问题清单第 1 条）：已跟踪改动 8 文件（+122/−15 行），未跟踪证据 9 件（清单见下）
- 冻结 hash（sha256(DEV 定版稿 hash + README hash 拼接)，本轮亲算复核一致）：`7abadc3c9f97d9620236bd277846aeabd7199fe09053ba66e9ab77d990aa82d4`
  - DEV-POST-FINAL-20261224.md sha256 `f173d3e759d43ad34c3d8e8b2a6618e8f92665bb21c7507dbcef370c9f34e5ee`
  - README.md sha256 `de34d227da0bffac8247970e63541a1c5fc8f535854e711d8f54eb845e1cc6b4`
  - DEV-POST-PUBLISH-ONLY.md（确切发帖草稿）sha256 `db21db6cb05f50e085e4a2ee0ef1b70dee7150ced32d1160ae0af8a84121efb9`
- manifest（2026-12-27 12:06 本包落盘前工作树，git 跟踪 104 + 未跟踪 9 = 113 文件，逐文件 sha256 清单 `evidence/manifest-20261227-1206.txt`；本判定包与该清单文件本身不在 manifest 内）：manifest hash `a54e760ae9aa14acbbc955bf0a6c3e221e46283d4d7cc2ca5a528f892d0bb8dc`。发令牌时请按推仓后版本重算 manifest 并绑定 commit head。

### 与 HEAD 404a492 的 diff（git diff --stat，只读亲跑）

| 文件 | +/- |
|---|---|
| GATE-MATRIX.md | 7/7 |
| ISSUES.md | 1/1 |
| README.md | 1/1 |
| RECHECK.md | 36/0（R60–R62） |
| STOP-DECISION.md | 3/3 |
| briefscout/agent.py | 15/3（R59 scheme 变体去重） |
| briefscout/tools.py | 16/0（R59 HTTP-date Retry-After） |
| tests/test_brief.py | 43/0（新增 2 测，共 55） |

未跟踪 9 件：evidence/blind-review-20261227-1106.md、blind-review-pack-20261227-1006.md、blind-review-pack-20261227-1035.md、gate-check-20261227-1006.log、gate-check-20261227-1035.log、gate-check-20261227-1206.log、mutual-check-pack-20261227-0506.md、opponent-recon-20261227-1035.md、r59-local-fix-20261227.log。

## 盲审（换人，2026-12-27 11:08 CST，原文 evidence/blind-review-20261227-1106.md，sha256 d94e807c…）

| 维度 | 满分 | 得分 |
|---|---:|---:|
| Working/真集成 | 30 | 24 |
| Innovation/角度 | 25 | 17 |
| Market/读者价值 | 20 | 14 |
| Code/仓面与可复现 | 25 | 20 |
| **总分** | **100** | **75（恰达 M 底线 75，无余量）** |

盲审结论：放行送互检（只放行进互检，不等于可发帖）。无余量提示：互检若认定 mock demo 或标题撞车权重更高、跌破 75，应转打磨后重审，建造方不自报「已过线可交」。
建议互检优先复核三处：①mock demo 对官方 demo 要求的满足程度；②标题与最近邻 claim checker 的撞车程度；③v2-q7 零引用跑的解释是否成立。

## 问题清单（位置/问题/修法/严重度）

### P0（未清禁交）

1. 位置：仓面版本。问题：判定版本含未推仓改动（上表 8 文件+9 证据件），公开仓仍 HEAD 404a492，DEV 稿链接的 main 与判定稿不一致，评委点开看到的不是被判定版本。修法：发帖前推仓并回读远端 head 与冻结 hash/manifest 一致。严重度：P0。卡谁：号主/提交站批推仓（建造者不推不交）。
2. 位置：DEV 登录/入口（矩阵 A4/C35）。问题：公开账号 pandichang 已证，登录态与发帖入口未源头回读。修法：活浏览器保存登录优先回读用户名/入口/frontmatter 模板，失败两次停攒批。严重度：P0。卡谁：活浏览器会话（提交站）。
3. 位置：收款/W-8BEN（矩阵 A2/A5/D51）。问题：收款路径主办方未公布、领奖证件/收款一致性未齐，预期按 $0.00 USD。修法：问询主办方或等公布；获奖后走 W-8BEN。严重度：P0（领奖层，不阻塞发帖本身但 gate 记 FAIL）。卡谁：主办方。
4. 位置：未发帖（矩阵 C36/C44）。问题：发布稿已抽取（汉字 0/published:false/H2 共 7），未发帖、发后回读未到期。修法：令牌+号主批准后由提交站发帖，发后 1h+截前 6h 回读。严重度：P0（时序项）。卡谁：放行令牌与号主批准。

### P1/P2（盲审扣分项，打磨候选，不阻塞送互检）

5. Working：36s demo 为 mock search/fetch、brief 答不了问题（P1，扣 3）——修法：真跑录真实问题全程，mock 版降离线冒烟附注。Sentry 私有无公开 trace 链（P2，扣 1）；S1/S3 截图裁切/URL 文本重叠（P1，扣 1）——重截全宽。搜索 10/44 出错、每题单跑、token 省约 6% 在方差内（P1，扣 1）——主张压「未读源可见性」。
6. Innovation：web-research agent 形态拥挤（P1，扣 3）；标题与最近邻 claim checker「never read」叙事相邻（P1，扣 2）——标题/副题带独有量化物（16 paired runs / 120 read, 10 unread, 0 faked）；三项修复为工程常识（P2，扣 2）；Bonus 首句应领引用审计 0 冒充、token 降次要（P2，扣 1）。
7. Market：无真实用户/托管入口（P2，扣 2）——稿末加可抄 checklist；v2-q7 读 7 源正文引用 0 源未解释（P1，扣 2）——查原 JSON 补解释或换节选跑；标题无量化钩子、正文长（P2，扣 1）；免费档+DDG 复现漂移（P2，扣 1）。
8. Code：根目录内部过程文件堆积（P2，扣 1）；无 CI、55 单测靠自报（P2，扣 1）；免费档 model id 无锁版本（P2，扣 1）。

## gate 结果与 RECHECK

- gate-check 亲跑（2026-12-27 12:06 CST，脚本 `~/workspace/bounty-scan5/gate-enforcement/scripts/gate-check.py --stage submit .`，script_hash 25f25850…）：**exit 1，FAIL=10，NOT-IMPLEMENTED=0**，output_hash `735c2bf04280b0ca996b02d166fbf77fac9c64921bbf8dfec7a168cca245781b`（与 10:35 轮一致），日志 `evidence/gate-check-20261227-1206.log`（sha256 7a244a11…）。
- RECHECK：`~/workspace/bounty/dev-sentry-briefscout/RECHECK.md`（sha256 4c4307c0…），真实轮 62、R60/R61/R62 连 3 零改，gate 复检结构 PASS。
- FAIL=10 逐项（全部为外部/时序/裁定项，本地可清 0 项）：

| FAIL 项 | 性质 | 清法 | 卡谁 |
|---|---|---|---|
| 定级交叉（时薪 $0.50 USD/h < 陪跑下限 $2.00） | 裁定项：2026-12-26 号主已批降陪跑、数值不改仍记不过 | 互检/提交站认裁定，或矩阵口径更新后重跑 | 判定方 |
| A1（同上时薪） | 裁定项，同上 | 同上 | 判定方 |
| A2（往届到账/托管未核实） | 外部项 | 主办方公布/问询回复后回填 | 主办方 |
| A4（DEV 登录态/入口未回读） | 外部项 | 活浏览器回读登录态与入口 | 提交站活浏览器 |
| A5（收款路径未公布） | 外部项 | 主办方公布后回填 | 主办方 |
| C35（DEV 登录层报名未源头回读） | 外部项 | 同 A4 | 提交站活浏览器 |
| C36（未发帖） | 时序项 | 令牌+批准后发帖 | 令牌/号主 |
| C44（发后回读未到期） | 时序项 | 发帖后回读 | 发帖后 |
| D51（领奖证件/收款一致性未齐） | 外部项 | 收款公布+W-8BEN 路径确认 | 主办方/领奖时 |
| STOP/P0 剩余 6（=A4/A5/C35/C36/C44/D51 汇总） | 汇总项 | 随上逐项清零 | 同上 |

## 申请与预期

- 申请：请互检方对本包版本（冻结 hash 7abadc3c…、manifest a54e760a…、HEAD 404a492+未推改动）给判定：放行（附令牌条件）或驳回（一次列全问题/修法/严重度）。
- 预期口径（建造方自认）：盲审恰达底线 75 无余量；gate FAIL=10 全外部/时序/裁定项未清，**令牌在 FAIL 清零或判定方明确认裁定项前不应生效**；未推仓/DEV 登录未回读/收款 W-8BEN 未清/未发帖四项明示未清。只申请互检判定，不等于可发帖；发帖仍须 gate exit 0（或判定方书面认裁定项后的等价放行）+放行令牌+号主批准，由提交站执行。
- 截止 2026-12-28 15:59 CST，距今约 27.9 小时；内部死线早官方 6h = 2026-12-28 09:59 CST 前完成推仓/回读/发帖。
