# BriefScout manifest 重算与互检包重组清单（2026-12-28 03:10 CST 闲置自查换任务A，只本地）

- 项目：DEV Sentry BriefScout，总池 $3,000.00 USD，官方截 2026-12-28 15:59 CST，内部死线 2026-12-28 09:59 CST。盲审 75/100（2026-12-27 11:06 轮，四维 24/17/14/20）恰达 M 底线。
- 边界：未碰浏览器、未登录、未发帖、未推仓、未提交、未花钱、未读 `.env`。令牌 0，禁交不变。

## manifest 生成口径（仓内既有方式，亲核复现）

- 旧件 `evidence/manifest-20261227-1437.txt` 格式：每行 `sha256  相对路径`（两空格），按路径排序；含此前 manifest、不含自身。
- 收录范围：仓内全部文件，排除 `.git/`、`.venv/`、`__pycache__/`、`*.pyc`，及 `.gitignore` 明示的 `.env`、`DISPOSITION-*.md`。
- 差集实测（重算前盘面 129 件 vs 旧 manifest 121 件）：新增 8 件——`evidence/live-ended-ruling-handoff-20261227-1958.md`、`evidence/external-attack-20261227-evening.md`、`evidence/dev-browser-stuck-disposition-20261227-2259.md`、`evidence/dev-route-switch-20261228-0033.md`、`evidence/dev-api-dedup-20261228-0111.md`、`evidence/gate-fail10-triage-20261228-0210.md`、`evidence/heartbeat-20261228-0257-fail17-triage.md`、旧 manifest 自身；消失 0 件。
- hash 漂移 3 件（`sha256sum -c` 旧 manifest 实测 FAILED）：`GATE-MATRIX.md`、`RECHECK.md`、`STOP-DECISION.md`，均为 02:57 账面实修所致，非产品文件。

## 本轮动作

1. RECHECK 追加 R76 真实轮（manifest 重算与互检包清单核定，结论零改）。
2. 账面对账同步（防 R76 追加再破 gate 账面项）：STOP-DECISION 总轮次 75→76、连续零改 3→4、签署时点更新；GATE-MATRIX C29 行回填 R76 定版后 RECHECK.md sha256 `82196d41e4223ff0df00f4e3f817232e72323c6e24406ea8efc7490f0c54ef48`。
3. gate 亲跑：`gate-check.py --stage submit .` exit 1，**FAIL=10**，NOT-IMPLEMENTED=0，output_hash `91494fa2cdbf509555bf4d720f9f5da318820a086db7eafd79feacf0a26ac4dd`，日志 `evidence/gate-check-20261228-0310.log`；复检结构 PASS（真实轮 76、尾零改 4）。FAIL 构成与 02:57 实修后逐项相同，全外部（见下）。
4. 新 manifest `evidence/manifest-20261228-0310.txt` 按上口径重算，共 **131 件**（含本文件与本轮 gate 日志、不含自身），生成后 `sha256sum -c` 全量校验（结果见回报；本文件不写 manifest 自身 hash，避免自引用）。

## 互检判定包重组清单（现包 `evidence/mutual-check-pack-20261227-1437.md` 过期项）

重组新包时须逐项更新（本轮只核定清单，未重组发包——发包须与推仓/令牌同批）：

| # | 过期项 | 现包写法 | 应改为 |
|---|---|---|---|
| 1 | manifest 引用 | `evidence/manifest-20261227-1437.txt`（121 件） | `evidence/manifest-20261228-0310.txt`（131 件）；推仓后远端 head 与 manifest 一致回读仍为发帖前置 |
| 2 | 复检轮次 | 真实轮 70，R68–R70 连 3 零改 | 真实轮 76，R73–R76 连 4 零改（R71 晚间核查/R72 换路线/R73 发布包终核/R74 gate 分类/R75 本地 7 项实修/R76 manifest 重算） |
| 3 | gate 结果 | `gate-check-20261227-1437.log` FAIL=10，output_hash `0144e0bc…` | `gate-check-20261228-0310.log` FAIL=10，output_hash `91494fa2…`；中间 FAIL17→10 本地实修过程引 `evidence/heartbeat-20261228-0257-fail17-triage.md` |
| 4 | FAIL 逐项卡谁 | 定级/A2/A5/D51/A4/C35/C36/C44/STOP 汇总（笼统） | 按 02:57 分类表写明：等判定方书面认 6（定级交叉+A1/A2/A5/D51+STOP P0 汇总，最晚 07:30）、等手机浏览器回读 3（A4/C35 08:00 开跑、C44 发后双回读）、等号主批 1（C36，批 08:30 前、发 08:59 前） |
| 5 | 新增证据件入包引用 | 无 | 19:58 交接、晚间核查、22:59 处置、00:33 换路线、01:11 防重复、02:10 分类、02:57 实修、本文件共 8 件新 evidence 须在新包证据清单列明 |
| 6 | 不变项（照抄勿改） | 冻结 hash `5c07a39d…`、盲审 75/100 四维、HEAD `404a492`、令牌 0 禁交、请判定方复核三处 | 均未漂移（定版稿与 README 未动，冻结 hash 仍成立）；HEAD 待推仓后更新为新 head 再发包 |

## 剩余外部卡点（不变确认）

gate FAIL=10 全外部，本地可清 0：等判定方书面认 6（定级交叉、A1、A2、A5、D51、STOP/P0 剩余 6 汇总）、等手机浏览器回读 3（A4、C35、C44）、等号主批 1（C36 未发帖）。解挂条件与最晚时刻见 `evidence/heartbeat-20261228-0257-fail17-triage.md` 外部卡点表，本轮无变化。令牌 0，禁交；manifest 已重算，互检包待推仓/发令牌同批按上表重组。
