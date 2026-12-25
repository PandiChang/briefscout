# 本地 span 形状捕获证据（2026-12-24，批1054）

项目：DEV Sentry BriefScout，$3,000 USD，官方截止 2026-12-28 15:59 CST，内部死线 2026-12-26。
**本文件不是真 trace、不是注册证据**：本机未装 sentry-sdk、无 `.env`、未注册 Sentry/Groq。以下只是假 SDK + 假 DSN + stub 模型回复驱动真代码路径的本地形状实证。

## 1) 本机包检查（只查版本，未下载未安装）

2026-12-24 实查（python 3.12.3，`importlib.metadata.version`）：

| 包 | requirements.txt 要求 | 本机状态 |
|---|---|---|
| sentry-sdk | `>=3.0,<4`（2.x 不可用） | **未装**（PackageNotFoundError） |
| ddgs | `>=9.0` | **未装** |
| trafilatura | `>=2.0` | **未装** |
| duckduckgo-search（旧名，顺带查） | — | 未装 |

pip 本体存在（pip 24.0）。**装包=下载，须号主/父路批准后**再 `pip install -r requirements.txt`，本轮未装。`.env` 不存在（ls 实查）。

负向实证（真环境、假 DSN、无 SDK）：`Tracer()` → `enabled=False`，`disabled_reason="SENTRY_DSN is set but sentry-sdk is not installed (pip install -r requirements.txt); NO traces will be sent"`，退出码 0。即：只填 DSN 不装 SDK 会被明示拦截，不会假装有 trace。

## 2) 本地捕获脚本与实跑结果

脚本：`evidence/local-trace-capture-20261224.py`（新写）。做法：注入假 `sentry_sdk` 模块（记录 init/start_span/set_attribute/ai.set_conversation_id/flush）+ 假 DSN，驱动真 `BriefScout._chat("plan_queries", ...)`，stub 回复带 usage（input 123 / output 45 / finish stop / response id），RECORD_MESSAGES 关闭。

实跑：`python3 evidence/local-trace-capture-20261224.py` → **退出码 0，25/25 断言 PASS**。捕获到的 gen_ai.chat span 最终属性（摘要）：

- name=`chat openai/gpt-oss-20b`，`sentry.op=gen_ai.chat`，`gen_ai.operation.name=chat`
- `briefscout.step=plan_queries`，`briefscout.version=v2`，`gen_ai.agent.name=briefscout-research`，`gen_ai.provider.name=groq`
- `gen_ai.request.model` / `gen_ai.response.model` 均为 `openai/gpt-oss-20b`，`gen_ai.response.id` 在位
- `gen_ai.response.finish_reasons=["stop"]`（JSON 字符串）
- `gen_ai.usage.input_tokens=123`，`output_tokens=45`，`total_tokens=168`
- `gen_ai.conversation.id` 与 tracer 一致且经 `sentry_sdk.ai.set_conversation_id` 推送
- init：`traces_sample_rate=1.0`，`data_collection={"gen_ai":{"inputs":False,"outputs":False}}`；flush 以 timeout=5.0 调用
- 隐私门（RECORD_MESSAGES 关）：`gen_ai.input.messages` / `output.messages` / `system_instructions` 均未进 span 属性
- span 起始属性已带 step + request model（head sampling 可见）；本地 record status=ok

## 3) 仍未证（卡点，勿冒充）

- 真 sentry-sdk 3.x 是否接受上述属性形状、`sentry_sdk.ai.set_conversation_id` 真签名、Conversations/Agents 视图是否分组：**未证**，须装包 + 真 DSN 后 1 题验（见 `registration-browser-handoff-20261224.md`）。
- Groq 真回复是否回 usage（prompt_tokens/completion_tokens）：**未证**，须真 key 1 题验；llm.py 已按该字段读、缺失时 usage 为 None 且 span 属性会被过滤（不会写假 0）。
- ddgs/trafilatura 真搜索/抽取：未装未证；tools.py 有离线/降级路径，投稿跑批前须装包实测。
