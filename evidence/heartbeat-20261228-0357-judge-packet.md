# BriefScout 互检判定包（自包含文本包，2026-12-28 03:57 CST 本地组装，未发送）

> 组装依据：`evidence/idle-20261228-0310-manifest-rebuild.md` 互检包重组清单逐项更新，取代过期包 `evidence/mutual-check-pack-20261227-1437.md`。
> 边界：只本地组装。未发送、未发留言板、未碰浏览器、未登录、未推仓、未提交、未花钱、未读 `.env`。令牌 0，禁交禁发帖不变。
> 注意：本包文件本身生成于 manifest 之后、未入 manifest；正式发包须与推仓同批重算 manifest 并回读远端 head 一致后，再绑令牌发出。

## 1. 项目与截止（双时区）

- 项目：DEV Sentry Agent Tracing Challenge，作品 BriefScout。
- 奖金：总池 $3,000.00 USD（三名各 $1,000.00 USD）。M 级陪跑，盲审底线 75/100。
- 官方截止：2026-12-28 15:59 CST / 2026-12-28 07:59 UTC。
- 内部死线：2026-12-28 09:59 CST / 2026-12-28 01:59 UTC。

## 2. 版本标识与 manifest 校验

- 冻结 hash：`5c07a39dd8d7cfded7f8994eef9d272a98566fc0fdfb82e082ddadfff3e5664f`（sha256(DEV-POST-FINAL hash + README hash)；定版稿与 README 未动，R73 亲算一致）。
  - `DEV-POST-FINAL-20261224.md` sha256：`b216a2e26631efa0cc714879296e57fac467c9f7e03a63f85b3a22bded82f551`
  - `README.md` sha256：`de34d227da0bffac8247970e63541a1c5fc8f535854e711d8f54eb845e1cc6b4`
- 公开仓 HEAD：`404a492e02895755c0528f638dda0bd810fd2adc`（短 `404a492`）；工作树含未推仓改动（代码 R59 + 文案/账面 + 未跟踪证据件）。**发帖前必须推仓并回读远端 head 与冻结 hash/manifest 一致，建造者不推不交。**
- manifest：`evidence/manifest-20261228-0310.txt`，共 131 件（排除 `.git/`、`.venv/`、`__pycache__/`、`*.pyc`、`.env`、`DISPOSITION-*.md` 及 manifest 自身）。
  - manifest 文件自身 sha256：`a275acadd6ed57379225b4479a1d1792bde6bc1fc08ef9ddd6ffae12e2c89555`
  - 组装时亲跑 `sha256sum -c evidence/manifest-20261228-0310.txt`：**131/131 OK，0 FAILED**。

## 3. 盲审四维评分（原文摘录）

来源：`evidence/blind-review-20261227-1106.md`（2026-12-27 11:06 CST 换人盲审，只读静态核对，未运行代码、未读 `.env`）。

| 维度 | 满分 | 得分 |
|---|---:|---:|
| Working/真集成（真 trace/真 usage/截图） | 30 | 24 |
| Innovation/角度（含近邻 claim checker 相邻叙事打折） | 25 | 17 |
| Market/读者价值 | 20 | 14 |
| Code/仓面与可复现 | 25 | 20 |
| **总分** | **100** | **75** |

原文结论摘录：「结论：放行送互检（恰达 M 底线 75，无余量；本结论只放行进互检，不等于可发帖——gate 仍 FAIL=10、放行令牌 0、工作树未推仓、DEV 登录未回读等外部 P0 未清前禁交）。」
原文无余量警告摘录：「互检若认定 demo mock 或标题撞车权重更高，跌破 75 应转打磨后重审，建造方不得以本分自报『已过线可交』。」

盲审后本地已修（R63/R67，未改分）：标题量化钩子（120 read/10 unread/0 faked，标题口径改「17 real runs」）、v2-q7 零内联引用解释、Bonus 首句改领引用审计、新增 Steal-this checklist、付费 provider 预期一句、账面旧分回填 75。

请判定方优先复核三处（盲审建议，不变）：①mock demo 对官方 demo 要求的满足程度；②新量化标题与近邻 claim checker 的撞车程度是否已拉开；③v2-q7 解释是否成立。另请对定级交叉/A1 裁定效力给书面结论——此为 gate 清零的唯一裁定项。

## 4. 复检与 gate 结果

- 复检：`RECHECK.md` 真实轮 76，R73–R76 连 4 零改（R71 晚间核查 / R72 换路线 / R73 发布包终核 / R74 gate 分类 / R75 本地 7 项实修 / R76 manifest 重算）。
  - `RECHECK.md` sha256：`82196d41e4223ff0df00f4e3f817232e72323c6e24406ea8efc7490f0c54ef48`（与 GATE-MATRIX C29 行一致）。
  - 四件套路径：`GATE-MATRIX.md` / `RECHECK.md` / `ISSUES.md` / `STOP-DECISION.md` + `evidence/`（均在项目根目录 `~/workspace/bounty/dev-sentry-briefscout/`）。
- gate：`evidence/gate-check-20261228-0310.log`，`gate-check.py --stage submit` exit 1，**FAIL=10**，NOT-IMPLEMENTED=0，output_hash `91494fa2cdbf509555bf4d720f9f5da318820a086db7eafd79feacf0a26ac4dd`；复检结构 PASS（真实轮 76、尾零改 4）。
  - 中间过程：FAIL17（02:10 分类）→ 本地 7 项实修 → FAIL10（02:57），明细 `evidence/heartbeat-20261228-0257-fail17-triage.md` 与 `evidence/gate-fail10-triage-20261228-0210.md`。

## 5. 外部卡点 10 项逐项（卡谁 + 解挂 + 最晚时刻 CST）

本地可清 0。构成：等判定方书面认 6、等手机浏览器回读 3、等号主批 1。

| # | FAIL 项 | 卡谁 | 解挂条件 | 最晚时刻 |
|---|---|---|---|---|
| 1 | 定级交叉：预期时薪 $0.50 USD/h < 陪跑下限 $2.00 USD/h | 判定方 | 数值不改（改数=造假过闸）；判定方书面认 2026-12-26 号主降陪跑裁定效力或书面豁免 | 12-28 07:30 前书面认；逾期 09:59 前升级号主裁定 |
| 2 | A1 到期未过（同时薪） | 判定方 | 与 #1 同一书面认一并清，回填矩阵 A1 行后重跑 | 07:30 |
| 3 | A2 到期未过（往届到账/托管未核实） | 判定方/主办方 | 判定方书面认「外部未公布、概率已打折」等价口径，或主办公布后回填 A2 行 | 07:30 前书面认 |
| 4 | A5 到期未过（收款路径未公布，预期 $0.00 USD，含 W-8BEN 路径） | 判定方/主办方 | 判定方书面认收款未公布/预期按 $0.00 USD 等价口径，或主办公布收款/W-8BEN 后回填 | 07:30 前书面认 |
| 5 | D51 到期未过（领奖证件/收款一致性未齐） | 判定方（真领奖时号主本人办证件/W-8BEN） | 判定方书面认「领奖时执行」口径（护照可办已确认），或主办公布后回填 | 07:30 前书面认 |
| 6 | STOP/P0 剩余 6 非 0 | 判定方（汇总项） | =A4/A5/C35/C36/C44/D51 六行，不可单独改数；六项逐项清或书面认等价后改 0 重跑 | 六项清完后、09:59 前 |
| 7 | A4 到期未过（DEV 登录态/入口未回读） | 手机浏览器回读 | 手机保存登录只读回读用户名 pandichang、挑战页状态/截止原文、模板 tags 与节序，截图落盘回填；云端同路线已卡两次禁第三次；弹密码/验证码攒批喊号主 | 12-28 08:00 开跑，15 分钟封顶 |
| 8 | C35 到期未过（DEV 登录层报名未源头回读） | 手机浏览器回读 | 与 #7 同一次回读一并取证回填 | 08:00 开跑 |
| 9 | C44 到期未过（发后回读未到期） | 手机浏览器回读（前置发帖） | 发帖后源头回读两次：发后 1h 内一次、09:59 前一次；故发帖须早于 08:59 | 第二次 09:59 前 |
| 10 | C36 到期未过（未发帖） | 号主批（前置判定方令牌） | 判定方书面认 + 放行令牌（绑 manifest hash + commit head + 表单快照）+ 推仓回读一致后，号主批确切发帖稿，由提交站（非建造者）发帖回填链接 | 号主批 08:30 前、发帖 08:59 前 |

## 6. 新增证据件清单（03:10 清单第 5 项，8 件）

1. `evidence/live-ended-ruling-handoff-20261227-1958.md`（19:58 交接）
2. `evidence/external-attack-20261227-evening.md`（晚间核查）
3. `evidence/dev-browser-stuck-disposition-20261227-2259.md`（22:59 处置）
4. `evidence/dev-route-switch-20261228-0033.md`（00:33 换路线）
5. `evidence/dev-api-dedup-20261228-0111.md`（01:11 防重复）
6. `evidence/gate-fail10-triage-20261228-0210.md`（02:10 分类）
7. `evidence/heartbeat-20261228-0257-fail17-triage.md`（02:57 实修）
8. `evidence/idle-20261228-0310-manifest-rebuild.md`（03:10 manifest 重算与重组清单）

## 7. 状态与请求

- 状态：令牌 0，禁交禁发帖。未提交/未发帖/未推仓/未登录/未花钱/未读 `.env` 与密钥值。本包未发送。
- 请求判定方：①对第 5 节 #1–#6 给书面认/豁免或驳回理由（最晚 07:30 CST）；②复核第 3 节三处并给盲审余量意见；③如放行，请发绑 manifest hash + commit head + 表单快照的令牌，建造者不自交，由提交站执行。
