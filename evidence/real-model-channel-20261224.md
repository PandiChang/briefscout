# BriefScout 真模型通道核实（2026-12-24，批1167）

## 本地现状（只看键名，未读值）
- `.env` 只有 `SENTRY_DSN` 一个键（600 权限、gitignored）；**无任何模型 key**
  （无 GROQ_API_KEY / BRIEFSCOUT_API_KEY / GEMINI / OPENROUTER）。
- 代码此前已是 OpenAI 兼容通用通道（`BRIEFSCOUT_BASE_URL`+`BRIEFSCOUT_MODEL`），
  usage 从响应 `usage.prompt_tokens/completion_tokens` 读、写 gen_ai.chat span；
  无 key 时 mock 且 usage=None，不伪造。
- 本批已接：`BRIEFSCOUT_PROVIDER=groq|gemini|openrouter` 预设 +
  `BRIEFSCOUT_API_KEY`（兼容旧名 GROQ_API_KEY）+ 429 按 Retry-After 退避重试
  （上限 3 次、单次等待封顶 120s，等待留在 span 内如实显示）+
  usage 异名字段（input_tokens/output_tokens）与 content 列表形态兼容。
  测试 51/51 OK（新增 4 个：预设/别名、usage 异名、429 重试、无 Retry-After 不盲重试），
  demo 冒烟正常。**未真调任何模型**（无 key），未花钱未绑卡未提交。

## 免费无绑卡通道（2026-12-24 核实）
| 通道 | 免费口径 | 限额 | 接法 |
|---|---|---|---|
| **Groq（推荐主路）** | Free plan 无需付款方式；官方 rate-limits 页实读（2026-12-23 抓取） | `openai/gpt-oss-20b`：10 RPM / 100 RPD / 8K TPM / 200K TPD（组织级） | 默认预设即是；console.groq.com 登录→API Keys 建 key |
| Gemini（备路1） | AI Studio 建 key 无需绑卡，Flash 系免费档（多源引官方 pricing 页，2026-12-22 前后） | 官方不再公开表、控制台内看；免费档内容会被用于改进产品（只喂自有测试题+公开网页可接受） | `BRIEFSCOUT_PROVIDER=gemini`，OpenAI 兼容端点；模型 id 建 key 时在 AI Studio 再确认 |
| OpenRouter（备路2） | `:free` 模型 $0、无需绑卡（官方 limits/FAQ 多源一致） | 20 RPM / **50 RPD**（累计买过 $10 额度才升 1000/天，不买） | `BRIEFSCOUT_PROVIDER=openrouter`，默认 `openrouter/free` |
| Cerebras | **排除**：现为 $5 试用且须先加付款方式，无永久免费档 | — | 不用 |

注：Groq/Gemini 注册可能撞地区或手机验证（未实测，属浏览器路当场判定）；
撞墙即切下一备路，代码只改 `.env` 两行（PROVIDER+API_KEY），不改代码。

## 16 跑排期账（8 题 × v1/v2）
- 每跑模型调用 ≤10（plan 1 + summarize ≤8 + synthesize 1；源未读/搜索失败更少）。
  16 跑 ≤160 次 + 验收 1 跑 ≤10 次 ≈ **170 次**。
- Groq 100 RPD：**2 天跑完**。Day1 验收 1 跑 + v1 8 跑（≤90，留重试余量）；
  Day2 v2 8 跑（≤80）。8K TPM 是真瓶颈：summarize 单次输入可达 12K 字符
  （≈3K token），并行 2 路必撞 TPM——靠 429+Retry-After 退避自 pacing，
  单跑预计数分钟级，trace 里等待如实可见（可写进帖的限流叙事）。
  内部死线 12-26：key 在 12-24 拿到则 12-24/25 跑完、12-26 成稿提交；
  12-25 才拿到则 12-25/26 跑、帖子并行先写骨架，仍赶得上官方截 12-28 15:59 CST。
- OpenRouter 50 RPD：170 次需 4 天，赶不上内部死线；只作 Groq/Gemini 双撞墙时
  的缩题备路（4 题 × v1/v2 + 验收 ≈90 次，2 天，如实写 4 题集）。
- Gemini：限额建 key 后在 AI Studio 回读再排，不预先承诺天数。

## 卡点（须父路/号主，浏览器活）
唯一缺口 = 一把免费 key。步骤（Groq 主路）：云端浏览器开 console.groq.com →
Google 登录（注册邮箱）→ 可能手机验证号主本人过 → API Keys → Create →
key 只显示一次，父路直接填本地 `.env` 的 `BRIEFSCOUT_API_KEY=`（不进聊天/留言板）→
顺手截图 Settings→Limits 回读组织限额。key 到位后管线自跑：
先 1 题验收（usage 落 span + Sentry UI 回读截图）→ 过了再按上表分日 16 跑。
