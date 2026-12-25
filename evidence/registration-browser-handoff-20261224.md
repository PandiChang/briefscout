# Sentry + Groq 注册浏览器交接包（2026-12-24，批1054）

项目：DEV Sentry BriefScout，$3,000 USD（3 名各 $1,000 USD），官方截止 **2026-12-28 15:59 CST**，内部死线 **2026-12-26**。
现状（2026-12-24 实查）：仓已推（github.com/PandiChang/briefscout）、47 测（既有记录）、本机 sentry-sdk/ddgs/trafilatura **均未装**、无 `.env`、未注册 Sentry/Groq。本地 span 形状已实证 25/25（`evidence/local-trace-capture-20261224.md`），但那是假 SDK，**不等于真 trace**。

> **执行方限定**：通用子代理不能操作活浏览器。本包须由**父路活浏览器 + 号主本人 Google 验证**执行；号主只做登录/验证/点确认，管线逐步念。注册邮箱由父路用一键复制卡单独给号主（本文不写邮箱原文，防推仓泄漏）。任一步页面与下述对不上：停下截图，不猜页面、不连点、不重复注册。出现填卡/付费页立刻停下——两站免费档都不应要卡。

## 铁律（全程）

- DSN / API key **只进本地 `.env`**（仓根 `~/workspace/bounty/dev-sentry-briefscout/.env`，已在 .gitignore），不进聊天、不进留言板、不进仓、不截图入镜、不进 RECHECK/证据文件。汇报只说「已填」不报值。
- 不花钱、不绑卡、不开付费试用；推销升级一律 Skip。
- 装包（下载）须批准：注册同批请号主批准 `pip install -r requirements.txt`（sentry-sdk 3.x + ddgs + trafilatura），未批不装。

## A. Sentry（sentry.io/signup，免费 Developer 计划）

| 步 | 点什么/填什么 | 完成后发生什么 |
|---|---|---|
| A1 | 打开 `https://sentry.io/signup`，点 Google 登录，选号主注册邮箱账号 | 跳 Google 验证，可能弹手机验证，号主本人过 |
| A2 | 若问组织名：填 `briefscout`（被占用加后缀如 `briefscout-2026`） | 建组织，进入选数据存储地 |
| A3 | 数据存储地选 **United States**（选后不可改，别选错） | 进入建项目/选平台 |
| A4 | 平台选 **Python**，项目名填 `briefscout`，点 Create Project | 显示安装说明页，内含 DSN |
| A5 | 在安装页或项目 Settings → Client Keys (DSN) 找到 DSN，**不要发聊天**；管线当场填进本地 `.env` 的 `SENTRY_DSN=` 后 | DSN 落盘；之后随时可在 Client Keys 页再看，不怕丢 |
| A6 | 推销付费/试用：一律 Skip，选免费 Developer | 不产生费用 |

**验收 A**：能进 Sentry 后台、左侧有 briefscout 项目、`.env` 里 SENTRY_DSN 已填（只报「已填」）。

## B. Groq（console.groq.com，免费档，无需信用卡）

| 步 | 点什么/填什么 | 完成后发生什么 |
|---|---|---|
| B1 | 打开 `https://console.groq.com`，点 Google 登录，选同一注册邮箱 | 可能弹手机验证，号主本人过；进控制台 |
| B2 | 进 **Settings → Limits**，限额页截图给管线（请求/分钟、请求/天、token/天；截图不含 key） | 管线按实查限额定跑批题量；决定 8 题还是缩题 |
| B3 | 进 **API Keys → Create API Key**，名字填 `briefscout`，点创建 | key **只显示一次** |
| B4 | key 显示后立刻由管线填进本地 `.env` 的 `GROQ_API_KEY=` 后，**不发聊天、不截图** | key 落盘；关页前确认已填 |
| B5 | 在控制台模型列表确认免费模型 id（骨架默认 `openai/gpt-oss-20b`）；列表没有就把实际免费模型名报管线改 `.env` 的 `BRIEFSCOUT_MODEL=` | 避免第一跑 404 |
| B6 | 若要求绑卡/付费：立刻停下报管线，不填卡 | 免费档不应要卡，要卡=走错入口 |

**验收 B**：控制台能登录、Limits 截图已给管线、`.env` 里 GROQ_API_KEY 已填（只报「已填」）、模型 id 已实查。

## C. 注册后管线当场做（号主不用管，顺序锁死）

1. `cp .env.example .env`（若 A5/B4 时已建则核对），填 DSN/key/实查模型名；投稿跑批设 `BRIEFSCOUT_RECORD_MESSAGES=1`（仅自有测试问题，换 Conversations 回放；跑完改回空），`BRIEFSCOUT_ENV=briefscout-dev`，`BRIEFSCOUT_BASE_URL=https://api.groq.com/openai/v1`。
2. 经批准后装依赖：`pip install -r requirements.txt`，记录三包实际版本（sentry-sdk 须 3.x；勿装 2.x、勿加 openai 包——手工 gen_ai.chat span 口径，防双 span）。
3. 先离线冒烟确认无回归：`python3 main.py --demo` 退出码 0。
4. 跑下面 1 题验收；**不过不进跑批**，先修埋点。

## D. 注册后 1 题命令与 usage 验收清单

选题：`samples/questions.txt` 第 2 题（与投稿叙事贴合）。命令（仓根执行，main.py 自动读 `.env`）：

```bash
python3 main.py --version v2 --show-spans "How does Sentry Agent Tracing record token usage for LLM calls?"
```

验收（逐项打勾，全过才放行跑批）：

- [ ] 退出码 0；简报有已读源引用、未读源标注原因
- [ ] stderr **无** `[mock mode...]`、**无** `[tracing local only...]`（出现任一=key/DSN/SDK 没生效，停下修，不许当真跑计数）
- [ ] 本地 span log 有 `gen_ai.chat` 行且带 `gen_ai.usage.input_tokens/output_tokens` 为正整数（核心项；为 None/缺失=Groq usage 未回传，查 llm.py 字段映射，修好重跑 1 题）
- [ ] chat span 带 `briefscout.step`（plan_queries/summarize_page/synthesize）、provider、请求/响应模型、`gen_ai.response.finish_reasons`
- [ ] Sentry → Explore → Agents 出现 `briefscout-research` 运行（等 1–2 分钟刷新；没有查 DSN 项目对不对、flush 是否执行）
- [ ] 点开 trace：1 个 `invoke_agent briefscout-research` 父 span，下挂 `chat {model}` 与 `execute_tool {tool}` 子 span；agent span usage 总量=子 span 求和
- [ ] Conversations 视图有该 run 可回放（RECORD_MESSAGES=1 生效证据；没有查 conversation id）
- [ ] 隐私抽查：span 无完整 query、无完整源 URL（只 host+长度）、无 DSN/key、无个人信息；截图不含 key/DSN
- [ ] fetch 失败源的工具 span 标 error 带原因，不是假 ok
- [ ] 撞 Groq 429：等 1 分钟再试、不连点；记录实际限额回填跑批排期（每题约 10 次模型调用）
- [ ] 结论记 PROGRESS/RECHECK：日期、模型、三包版本、usage 落点截图编号、是否放行跑批（不记 DSN/key 值）

## E. 时间账（2026-12-24 起）

内部死线 12-26、官方截止 12-28 15:59 CST。注册+装包+1 题验收须在 **12-25 内**完成，12-26 前留给 v1/v2 对照跑批（按 Limits 实查定题量，100 请求/天口径下约 4 题对照）+ 英文帖报批（附中文对照）+ 复检。注册再拖过 12-25 必须缩题并报号主，不许半成品交（v34/v27 口径：缺真 trace 不交）。
