# BriefScout 证据包（2026-12-25，互检驳回P0修复）

赛：DEV Sentry Agent Tracing Challenge，$3,000.00 USD（3×$1,000.00 USD），
官方截2026-12-28 15:59 CST，内部死线12-26。未发DEV帖、未提交、未花钱。

## 直链（仓 https://github.com/PandiChang/briefscout ）
- README：https://github.com/PandiChang/briefscout/blob/main/README.md
- DEV草稿（英+中）：https://github.com/PandiChang/briefscout/blob/main/DEV-POST-FINAL-20261224.md
- DEV发布稿（纯英文抽取，汉字0，published:false待批准翻）：https://github.com/PandiChang/briefscout/blob/main/DEV-POST-PUBLISH-ONLY.md
- 真跑汇总：https://github.com/PandiChang/briefscout/blob/main/evidence/real-runs/SUMMARY.md
- 逐跑原始JSON（usage可复算）：https://github.com/PandiChang/briefscout/tree/main/evidence/real-runs
- 截图S1-S5：https://github.com/PandiChang/briefscout/tree/main/evidence/screenshots
- demo录屏36秒：https://github.com/PandiChang/briefscout/blob/main/evidence/demo/briefscout-demo.mp4
- demo运行日志：https://github.com/PandiChang/briefscout/blob/main/evidence/demo/demo-run-20261225.txt
- 盲审包：https://github.com/PandiChang/briefscout/blob/main/evidence/blind-review-pack-20261225.md
- 盲审67修复：https://github.com/PandiChang/briefscout/blob/main/evidence/blind67-fix-20261225.md
- 夜备（C39/C44/DEV换路）：https://github.com/PandiChang/briefscout/blob/main/evidence/night-prep-20261225.md
- 明日重审准备（P0逐项/今晚真修/DEV公开回读/重审清单）：https://github.com/PandiChang/briefscout/blob/main/evidence/rereview-prep-20261225-night.md
- RECHECK：https://github.com/PandiChang/briefscout/blob/main/RECHECK.md
- gate日志（夜跑FAIL=10）：https://github.com/PandiChang/briefscout/blob/main/evidence/gate-check-20261225-night.log

## 真模型16/16复算（2026-12-25亲算逐跑JSON usage求和）
- v1：165,963 tokens，墙钟452.0s（8跑）
- v2：156,610 tokens，墙钟312.1s（8跑）
- token少5.64%（约6%），墙钟快30.96%（约31%），与帖内口径一致
- 模型 upstage/solar-mini-4-5-free（Kilo匿名免费档），自付$0.00 USD

## NI四项等价检查（gate NOT-IMPLEMENTED，2026-12-25亲跑）
- B15 fresh-clone：git clone本地仓到/tmp/fc，python3 main.py --demo exit0，
  输出mock模式简报+本地span log。等价通过。
- B18 链接标题对版：仓直链逐项列上，README/DEV标题与内容对版；
  无痕异地视角未做，标降级。
- B25 密钥OCR：git grep密钥模式（sk-/ghp_/AKIA/私钥头）0命中；
  截图PDF未做OCR，靠人工归档时查，标降级。
- B22 依赖漏洞与许可证：依赖 sentry-sdk>=3.0,<4 / ddgs>=9.0 /
  trafilatura>=2.0（均宽松许可）；自有代码补MIT LICENSE；
  漏洞库在线扫描未做，标降级。

## 单测
51/51 OK（2026-12-25亲跑，1.676s）。
