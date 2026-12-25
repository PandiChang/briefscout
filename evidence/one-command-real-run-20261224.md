# BriefScout 一键真跑脚本 + DEV 帖定版（2026-12-24 外部实活4）

赛：DEV Sentry Agent Tracing Challenge，$3,000.00 USD（3×$1,000.00 USD），
官方截 2026-12-28 15:59 CST，内部死线 2026-12-26。仓
github.com/PandiChang/briefscout。未发帖、未花钱、未绑卡；无真数字，
mock 数字零引用；整件完美 0、gate 未过、令牌 0，禁交不变。

## 1. 一键脚本 `run_real.py`（仓根，500 行，stdlib only）

Groq（或 Gemini/OpenRouter）key 填入本地 `.env` 的
`BRIEFSCOUT_API_KEY` 后，一条命令：

```bash
cd ~/workspace/bounty/dev-sentry-briefscout
.venv/bin/python run_real.py
```

行为：预检（只报键存在布尔值，永不打印 key/DSN 值）→ 验收 1 跑
（v2、Q2，不计入 16）→ v1×8 → v2×8（samples/questions.txt 固定
8 题）。每跑新子进程（清 v2 缓存保可比），写
`evidence/real-runs/<id>.json`（span 级记录，消息体/查询/全 URL
不入证据文件）+ 自动汇总 `SUMMARY.md`/`summary.json`（每题
v1/v2 token、墙钟、fetch 失败/总、源读/总）+
`DEV-PLACEHOLDERS.md`（帖占位 #1–#10 对应真值或 PENDING）。
数字只来自服务商回传 usage 与 span 记录；缺跑标 PENDING，不估算。

诚实闸（脚本内硬编码）：无 key 或无 DSN 或无 sentry-sdk 直接拒绝
（exit 2，不降级 mock）；验收不过（mock/usage 缺失/tracing 关）
整批不启动（exit 1，不烧配额）；已完成真跑自动跳过，同一条命令
次日续跑（Groq 免费档 100 RPD 分日，`--max-runs N` 可限当日跑数，
未跑完 exit 3）；`--summarize-only` 只重建汇总；`--force` 才重跑
已完成件。真跑自动开 `BRIEFSCOUT_RECORD_MESSAGES=1`（仅自有测试题，
Conversations 回放用），跑完提示移除。

## 2. 亲测 dry-run（2026-12-24 本路实跑）

`.venv/bin/python run_real.py --dry-run` → exit 0，`DRY-RUN OK`：
17 跑计划（1 验收+16 对照）逐条列出；env 存在性
SENTRY_DSN=True、模型 key 缺失→明示真跑会 REFUSE；离线 mock
1 跑走同一子进程→JSON→汇总路径落 `evidence/dry-run/`（横幅
NOT REAL DO NOT CITE），mock token=None、验收闸正确拦截
（mock/无 tracing/usage 缺失/无真模型四条），汇总 0/16 全
PENDING。随后无 key 直跑真模式 → exit 2 拒绝（符合预期）。
`--summarize-only` 已生成 `evidence/real-runs/SUMMARY.md`
（0/16 全 PENDING，真跑后自动填真数）。单测 51/51 OK。

## 3. DEV 帖定版 `DEV-POST-FINAL-20261224.md`（339 行）

英文正文+中文对照逐段对应，结构定版，取代 FULL/DRAFT 两旧版报批。
真数字占位 29 处全标「待真跑」，编号 #1–#10 与文末
「占位编号→填数来源」表一一对应（唯一来源：real-runs 汇总+
Sentry UI 截图 S1–S5）；token/时长对照表壳已入英文正文；
mock 数字零引用、$0.00 USD 自付未预写（真跑后控制台复核）。
发布前 grep「待真跑」须清零，仍须号主批准+gate/盲审/放行令牌。

## 4. 剩余外部卡点（不变）

唯一缺口=免费模型 key（Groq 主路登录卡，父路/号主浏览器活）；
key 到位→一条命令真跑→Sentry UI 截图 S1–S5→填占位→报批。
本地多文件未推仓（远端落后，推仓待父路统一处理，避免与并行路冲突）。
