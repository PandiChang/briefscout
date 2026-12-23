# BriefScout 真 trace 证据（2026-12-24）

- 号主同意运行本地 BriefScout 并安装免费 sentry-sdk；DSN 由父路填入本地 `.env`（600 权限，gitignored，值未记录于本文/聊天/留言板）。
- sentry-sdk 版本：3.1.0（`.venv`）。
- 第 1 发：2026-12-24 05:03:49–05:03:51 CST，`send_real_trace.py` exit 0，
  conversation_id `0f9621cbbc9847bd98569215d3b03a42`，flush 完成。
- 第 2 发（服务端受理验证）：2026-12-24 05:04:01 CST，
  trace_id `874d7c2a8ab34ea194a7ec9d20d6c2d2`，
  conversation_id `76a1ef870a664c5bbe22272ff4d55ad2`，
  Sentry ingest HTTP 响应 **200**（transport `_handle_response` 实测捕获，非仅 flush）。
- Span 形状：`gen_ai.invoke_agent` / `invoke_agent briefscout-research` 父 span +
  `gen_ai.chat` / `chat mock-llm` 子 span，`gen_ai.agent.name=briefscout-research`，
  usage input 13 / output 30 / total 43。
- 诚实标注：模型调用为本地 mock（Groq 尚无 key），usage 为字符估算，
  span 带 `briefscout.mock_llm=true`、`briefscout.usage_source=mock-estimate`。
  本证据只证明真事件已送达 Sentry 项目并被服务端受理，不证明真实模型 usage；
  DEV 帖不得把 mock usage 写成真模型数据。Sentry UI（Explore → Agents/Traces）
  回读截图仍待父路活浏览器补。
- 本地测试：unittest 47/47 OK（2026-12-24 复跑）。
- 未提交 DEV 帖、未花钱、未绑卡；整件完美 0、gate 未过、令牌 0，禁交不变。
