# 《燕云十六声》中译英研究证据库

本库公开整理《燕云十六声》中译英研究的语料索引、实验数据、复算代码与科研图。v6.1 的原始主图和补充诊断图可按研究问题浏览。[v6.1 证据与复算入口](evaluation/v6.1/README.md) · [中文科研图册](evaluation/v6.1/figures/figure-atlas-CN.pdf) · [English figure atlas](evaluation/v6.1/figures/figure-atlas-EN.pdf)

首批人工整句判断的截止时间是北京时间 2026 年 11 月 25 日 22:27:49。第一次合并取得 296 条已保存观察，保守数字分析集为 284 条。该批统计使用截止时保存的记录。[首批口径与审计](human-ratings/WWM-HUMAN-B01-20261125/README.md)

| 需要的材料 | 入口 |
|---|---|
| 查一篇文献、DOI、出版页或已有 PDF | [文献目录](literature/catalog.csv) · [BibTeX 总库](literature/references.bib) · [全文来源](literature/fulltext_manifest.csv) |
| 取当前 HSSC 文献库 | [写作文献库](literature/current_hssc.bib) · [引用登记](literature/current_register.tsv) |
| 核对实机证据和中文来源 | [N100 原始图片与机器可读包](corpus/N100-source-package.zip) · [原始工作表](corpus/N100-source-workbook.xlsx) · [逐条来源及证据分层](corpus/sources.csv) |
| 复查模型到底收到了什么 | [1,433 个冻结任务](protocol/translation_prompts.jsonl.gz) · [六席配置](protocol/deployments.json) · [237 项核查准则](protocol/criteria.csv) · [裁判双轨量表](protocol/judge_rubrics.json) |
| 取生成译文与已有机器评分 | [8,598 条主实验及对照译文](generation/translations.jsonl.gz) · [首轮候选索引](generation/first_draw_index.csv) · [有文字版本标记的 Opus 评分](evaluation/opus_historical.jsonl.gz) |
| 对照 Kimi 和智谱对同一译文的判断 | [474 份译文的双轨评分、原始答复与引文复核表](evaluation/WWM-PANEL474-20261126-v1.zip) |
| 复查新版完整主评和三裁判分析 | [Opus 增量原始回包、2,844 份主评、474 份三裁判对照及 238 份人工同文对照](evaluation/WWM-J1-DELTA-20261122-v1_验收与三裁判分析.zip) |
| 取人工评分 | [保守数字分析集](human-ratings/WWM-HUMAN-B01-20261125/conservative_numeric.csv) · [完整去标识化观察](human-ratings/WWM-HUMAN-B01-20261125/all_observations.csv) · [质控决定](human-ratings/WWM-HUMAN-B01-20261125/audit_decisions.csv) |
| 查算题、门禁、句法和混合模型的分母 | [工程与统计表](evaluation/engineering) · [总体清单](inventory.json) |
| 阅读本批采集前的论文 | [英文 v3.1](manuscript/2026-11-22-v3.1-en.pdf) · [中文对照 v3.1](manuscript/2026-11-22-v3.1-zh.pdf) |
| 阅读完成三裁判与人工校准后的论文 | [英文 v3.2](manuscript/2026-11-27-v3.2-en.pdf) · [中文对照 v3.2](manuscript/2026-11-27-v3.2-zh.pdf) · [两种语言的排版源与矢量图](manuscript/2026-11-27-v3.2-sources.zip) |
| 阅读 v4.1 统计精修及复算 | [英文主稿](manuscript/2026-11-27-v4.1-en.pdf) · [中文主稿](manuscript/2026-11-27-v4.1-zh.pdf) · [双语统计补充、六幅图及可复现数据代码](evaluation/WWM-V41-20261127_统计与复现.zip) · [仅含空表和说明的 40 项盲审分发包](evaluation/WWM-V41-20261127_40项盲审.zip) |
| 查看作者对 40 份算题译文的逐条判断与 v4.2 论文 | [原始回传、抽样设计、统计补充与复现代码](evaluation/WWM-MATH40-20261127_作者算题复核与复现.zip) · [中文主稿](manuscript/2026-11-27-v4.2-zh.pdf) · [英文主稿](manuscript/2026-11-27-v4.2-en.pdf) |
| 查看 HSSC v4.3 初投稿及待作者确认事项 | [英文可编辑稿、双语审阅 PDF、独立图件、判据复核工作台及审稿数表](manuscript/2026-11-27-v4.3-author-package.zip) |
| 阅读 v4.4 中英文正文定稿 | [英文可编辑正文与中英文带图 PDF](manuscript/2026-11-27-v4.4-main-text.zip) |
| 复算《名存而主隐》v6.1 | [17 份输入](evaluation/v6.1/inputs) · [11 份实证输出](evaluation/v6.1/results) · [分析与独立检查](evaluation/v6.1/README.md#reproduce-the-analysis) · [中英文图件](evaluation/v6.1/figures) · [离线整包](evaluation/WWM-V61-20261129-public-evidence.zip) |

## 连接数据

人工表的 `observation` 标识一次判断，`candidate` 标识一个首轮生成候选。不同评阅人可以对同一个候选作答。用 `candidate` 查首轮索引取得 `seat` 和 `task`，以二者共同定位生成译文；用 `source` 取原中文、题族和场景。同一中文同一条件下的三轮采样在生成表中另有 `replicate`。

Kimi、智谱的同文评测包内有冻结方案、匿名候选和验收摘要。两张评分表按 `盲号` 和 `轨道` 配对，`内部对照.csv` 将盲号接回首轮候选。每席的逐字引文待核表并列给出裁判引文和对应的候选英文。

六个生成席当前共有 8,532 份主实验译文及 66 份全表术语对照。M4 使用 Google 官方 Gemini API 重跑结果。历史 Opus 表保留原被评英文，`applicable_to_current_text=1` 的 2,370 条才可直接连接到本版同文译文。M4 网页历史译文的评分限于该行的旧英文。

新版主评在这 2,370 条上加入 474 条 API 英文的 Opus 配对。三裁判校准另外取六席各 79 份，共 474 份译文。主评表的候选编号、席位、生成任务接回首轮索引，三裁判表按候选编号和裁判取数。聚合到同一候选的 238 个人工均分可全部连接主评，35 份也在校准样本中。

人工表中 `H_sealed=0` 表示批次截止时为已保存进度；`B_observed=0` 表示尚无人工三项核验。机器的 A/B 与人工的 H／逐项标签来自不同的判断过程。论文 v3.1 为 11 月 22 日的审阅稿，实际团队评阅和本次质控口径以批次说明为准。

## 验证

v4.1 的术语差使用同源同席首轮配对，REML 交互线性对比作交叉验证。人工一致性以 42 份至少有两次评分的候选为单位。误放行率的分母为相应范围内人工均分不高于 2.5 的候选。

v4.2 回收了 356 份未成式输出中的 40 份分层盲样。一名论文作者给出结论并记录英文依据与算式，Codex 仅协助文件整理。统计补充 S2 列出各层实际计数、加权比例与逐类保守区间。复现包可在解压后独立复核本次接收及排版。

v4.3 增加了判据来源、直接画面来源、三裁判共同全过子集以及作者均分的敏感性分析。作者确认整句盲评由作者团队各自评分，提交前不讨论。报告的 16 个评阅编号不对应已经核实的人数。作者交接包内有独立可运行的数字复算包，伦理与数据共享等声明仍待作者补实。

在仓库根目录运行 `python verify.py`。脚本使用 Python 标准库检查候选映射、生成与裁判覆盖、线上线下计数、时序筛查、分析集、文献附件及原始图片包。CSV 可用 UTF-8 打开；`.jsonl.gz` 用 gzip 解压，每行一个 JSON 对象。

仓库采用公开可见性。早期问卷目录使用批次内评阅代号和相对保存间隔，v6.1 的公开作者评分表只含候选编号、分数或候选内均值及评分次数。研究主工作区另存原始快照等材料。
