# Sentry SDK 就绪证据 · 2026-12-24 05:03 CST

号主已明确同意运行本地 BriefScout 并安装免费 sentry-sdk（不绑卡、不花钱）。

## 已完成

- 建 venv：`~/workspace/bounty/dev-sentry-briefscout/.venv/`（.gitignore 已含 `.venv/` 与 `.env`）
- 安装：`pip install 'sentry-sdk>=3.0,<4'` → **sentry-sdk 3.1.0**（urllib3 2.8.1、certifi 2026.11.20），Python 3.12.3。只装了 sentry-sdk，未装 ddgs/trafilatura。
- 测试：`.venv/bin/python -m unittest discover -s tests` → **Ran 47 tests, OK（47/47）**，装 SDK 后复跑仍全过。
- 最小发 trace 脚本：`send_real_trace.py`（仓根目录）
  - 从同目录本地 `.env` 读 `SENTRY_DSN`，DSN 值永不打印/不入聊天/留言板/记忆。
  - mock LLM 调用 + `gen_ai.invoke_agent`（invoke_agent briefscout-research）+ `gen_ai.chat`（chat mock-llm）双 span，复用 `briefscout/tracing.py` 的 Tracer。
  - usage 如实标注：`briefscout.mock_llm=true`、`briefscout.usage_source=mock-estimate`，input/output tokens 为字符数估算，非真实模型用量，DEV 帖不得冒充真 usage。
  - flush 10s 后打印 conversation_id 与回读指引；明示 flush ≠ 服务器确认，须 Sentry Explore → Agents/Traces 回读。
  - 退出码：0 已发+flush / 2 无 DSN / 3 tracer 禁用。
- 脚本验证（未发真事件）：
  - `--dry-run` exit 0：本地双 span 形状正确（chat mock-llm，usage 13/30/43 mock-estimate，conversation_id 已生成），明确 NOTHING sent。
  - 无 DSN 直跑 exit 2：守卫拦截，未发送，提示先填本地 `.env`。
  - `py_compile send_real_trace.py` 通过。

## 未完成 / 等父路

- 本地 `.env` 尚不存在（2026-12-24 05:03 实查）。等父路活浏览器登录 Sentry（组织 pandichang、项目 briefscout，2026-12-11 已注册建项目）→ Settings → Client Keys (DSN)，把 DSN 直接填入本地 `.env` 的 `SENTRY_DSN=`，只报「已填」。
- DSN 到位后一条命令即发：`.venv/bin/python send_real_trace.py`，随后在 Sentry 后台回读 briefscout-research / chat mock-llm / conversation_id，截图不含 DSN，回读成立才算真 trace 成立。
- Groq 仍未注册（云端被拦），真模型 usage 待后续免费无卡通道补；本探针只证 trace 投递与形状。

## 边界

未提交 DEV 帖、未花钱、未绑卡、未暴露 DSN/key、未推仓（仓内另有既存未提交改动，未擅自提交）。
