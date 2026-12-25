# BriefScout 真模型 usage 打通（2026-12-25，Kilo keyless 免费路）

赛：DEV Sentry Agent Tracing Challenge，$3,000.00 USD（3×$1,000.00 USD），
官方截 2026-12-28 15:59 CST，内部死线 2026-12-26。未提交、未发帖、
未花钱（自付 $0.00 USD）；整件完美 0、gate 未过、令牌 0，禁交不变。

## 通道（绕开 Groq key 卡点）
- Groq key 曾建未安全保存、明文不落盘；改走 Kilo AI Gateway 匿名
  免费档：无账号、无 API key，`POST https://ai-gateway.kilo.ai/api/v1/chat/completions`，
  免费模型须不带 Authorization 头（带假 key 反被 401，实测口径）。
- 固定模型 `upstage/solar-mini-4-5-free`（上下文 524,288，免费目录
  2026-12-25 实读；kilo-auto/free 会换模型不利于 v1/v2 对照，
  nemotron-3.5-lightning:free 实测两次 60s 超时弃用）。
- 探针实测 usage 回传：solar-mini prompt 54/completion 2/total 56，
  `cost: 0`。免费模型 mayTrainOnYourPrompts=true——只喂自有测试题
  +公开 URL，无私人数据。
- 代码：`briefscout/llm.py` 加 kilo 预设+KEYLESS（无 key 也 live、
  无 key 不发 Authorization 头）；`run_real.py` 放行 provider=kilo
  无 key 真跑；`.env` 只加 `BRIEFSCOUT_PROVIDER=kilo` 一行（无密钥）。
- 搜索路同批修复：ddgs 未装→装 requirements（sentry-sdk 3.1.0/
  ddgs/trafilatura）；ddgs 后端实测 auto/yahoo/duckduckgo 报错、
  bing 回相对跳转链，改加 DuckDuckGo Lite HTML 兜底（uddg 真实
  URL 实测 5/5 对位）；trafilatura 装后 nav 噪声回归已修
  （先剥 nav/header/footer/aside 再抽取）。单测 51/51 OK。

## 真跑结果（evidence/real-runs/，数字只来自服务商 usage）
- 验收 accept-v2：conversation `7cb2a52b5891468697ea90278f758ea0`，
  9 次 chat、19,294 tokens（入 15,997/出 3,297）、usage 缺失 0、
  来源读 7/7、墙钟 43.1s，验收闸 PASSED，Sentry tracing 开。
- 16/16 对照跑完成（2026-12-25，v1 先 v2 后，8 题×2 版）：
  - v1：71 chat、165,963 tokens（入 138,323/出 27,640）、墙钟
    452.0s、fetch 失败 5/60（全「no text extracted」）、读 55/60。
  - v2：74 chat、156,610 tokens（入 129,121/出 27,489，约少 6%）、
    墙钟 312.1s（约快 31%）、fetch 失败 5/63（HTTP 403×4、
    429×1，带原因）、读 58/63。
  - 合计 17 跑 154 chat、341,867 tokens，自付 $0.00 USD。
- DEV 帖真数字已填 `DEV-POST-FINAL-20261224.md` 中英双版
  （服务商/题集/失败构成/token 表/时长/成本/下一步）；剩余占位
  仅 demo 链接+Sentry UI 截图 S1–S5（须浏览器登录 Sentry 截，
  conversation_id 在各 run JSON）。

## 卡点/下一步
1. Sentry UI 截图 S1–S5 + demo（浏览器活，父路派）。
2. 推仓同步（远端 dc6e3fa 落后本地多文件，父路统一推）。
3. 盲审（M 底线≥75，一天一轮）→gate exit0→放行令牌→号主批准
   才许发 DEV 帖；禁提交不变。
