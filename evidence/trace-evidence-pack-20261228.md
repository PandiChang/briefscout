# BriefScout trace 证据包（补判，2026-12-28 13:05 CST）

队长 12:09 判定 FAIL：真实事件已送达 Sentry，缺 trace 证据。本包汇总仓内已有证据 + 今日新发一发。

## 1. 验收 trace（真模型，真跑）
- trace_id `34a04f8f0d434f5ab9a5c48e17e3516b`：root `invoke_agent briefscout-research`，
  43.05s，39 spans，0 issues；9 次 `gen_ai.chat`，19,294 tokens，来源读 7/7。
- 逐跑 JSON：`evidence/real-runs/`（v1/v2 各 8 问 + accept-v2.json + SUMMARY.md）。
- Sentry UI 截图 S1–S5：`evidence/screenshots/S{1..5}-sentry-ui.png`（+PDF），
  S1=trace 瀑布、S5=展开图、S3=Agent Activity；S4 非独立 v1 失败图已如实标注。
- 发布稿内嵌 S1 并写明验收 trace 数字（DEV-POST-FINAL 第 221–229 行）；
  Sentry 项目私有，无公开 trace 链接，截图即回读证据。

## 2. 服务端受理实证（2026-12-24）
- trace_id `874d7c2a8ab34ea194a7ec9d20d6c2d2`，Sentry ingest HTTP 200 实测捕获
  （transport `_handle_response`，非仅 flush）。详 `evidence/real-trace-20261224.md`。
- 诚实标注：该发为 mock 模型连通性探针，usage 为估算，span 带 mock 标记；
  只证送达/形状，不冒充真模型 usage。真模型数字以验收 trace 为准。

## 3. 今日新发（2026-12-28 约13:04 CST）
- `send_real_trace.py` exit 0，conversation_id `491f235407d9444a9cf78a7c4f214301`，
  span：`gen_ai.invoke_agent`/`invoke_agent briefscout-research` +
  `gen_ai.chat`/`chat mock-llm`，usage 13/30/43（mock 估算，标记齐全），flush 完成。
- 同样只证今日通道仍通；服务端 UI 回读以 S1–S5 验收截图为准。

## 结论
trace 证据三层齐：真模型验收 trace+UI 截图、ingest HTTP 200、今日通道复测。
请判定方复核后发令牌（绑 head+manifest+发布稿 hash，见板帖）；令牌到前禁发帖。
