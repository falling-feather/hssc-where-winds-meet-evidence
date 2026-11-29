《名存而主隐》v6.1 实证复算
2026-11-29

从本目录运行下列命令。分析、独立核对及单元测试只需要 Python 3.10 以上和 NumPy。作图另需 Matplotlib 和可用的中文无衬线字体。此次分析实际采用 Python 3.14、NumPy 2.4.0、Matplotlib 3.10.8。输出文件均使用 UTF-8。

python -B -X utf8 analysis.py inputs results
python -B -X utf8 test_analysis.py
python -B -X utf8 validate.py .
python -B -X utf8 figures.py inputs results vectors previews

一、观测记录
first_draws.csv 存放 2,844 份冻结首轮评分，candidate 为候选编号。source、seat、prompt 分别是源题、部署、提示档，family 是题族。a 为整句功能分，b1–b3 为三个原始核查判断，within_cap 为对原句预算的实际字符达标结果。M1 至 M6 依次为 GPT-6.2 Sol、GPT-6.2 Astra、DeepSeek Flash、Gemini 4 Neon、Qwen3-4B 和 Gemma 4 E4B。panel.csv 是同一批 474 个候选的三裁判判断；Opus 读数是延用同一英译上的原始同文判断。
form_pairs.csv 的每行是同一源文、部署和重复序号的 P4/P5 配对，合计 1,422 行。两档是从源文分别生成。字符数与限额已逐条接回原英译核对。三轮均有形式测量，只有首轮有全量主评。mdd 和 entropy 是冻结的平均依存词距、等词数期望熵，不用于自动判定语用损失。
author_ratings.csv 有 284 条保守数字分，author_means.csv 有 238 个候选均分。人工读数来自作者先独立提交、再讨论的整句评分。未包含身份、联系方式、原始时间或语用判断理由。数值审计文件包括 1,296 份算题的分席统计、40 条作者复核的类别与抽样设计，以及逐类加权汇总。
其余冻结汇总给出术语分层、原提示模型、三裁判等权条件差和一致性。gemini_glossary_token_pairs.csv 只含 11 对有可比接口用量的 Gemini 对照。

二、本次新增分析
cap_transitions.csv 使用同一组 474 个首轮配对，背景 P4 使用相同上限回测。paired_length_fidelity_model.csv 中 10_char_shorter 表示每缩短十个字符对应的 ΔA；10_pct_shorter 表示相对 P4 长度每缩短十个百分点；adjusted 另控制 P4 起始长度和评分；binary 使用两档“整句分至少为 4”的状态差为因变量，系数为比例点，乘 100 后为百分点。估计以源文与部署为固定效应，每次抽题族后重新拟合。另存逐一省去一个题族后的系数范围。
pareto_all.csv 与 pareto_screen.csv 各列出 P4/P5 × 六个部署。within_cap 与 a4 是各自统计的边际计数，含义为字符达标、或 A≥4。主模型同时最大化这两率，敏感性模型使用同样的横轴，纵轴改为 A 均分。两个轴分别由同一批输出测得。bootstrap_front 是 10,000 次共同题族重抽中入选非支配集的经验频率，mean_bootstrap_front 对应均分定义。入选频率不等同于在其他游戏上最优的概率。只看直接画面时，对其实际出现的题族重抽。新计算统一使用随机种子 20261129。原图表沿用的统计量保留原有估计方法。
historical_source_screen.csv 列出全部 20 道历史对白及入选依据。事后个案组限定在国号或朝廷承担意向、记忆、等待或行动的源句。军号、时代标签、纯地点、受事及个人行动分别注明。四条入选源句的全部 P4/P5 谱系及英文在 political_outputs.csv，每条 36 份。textual_evidence_144.csv 保留每份候选的英文、命中词段和三个标记。原始生成任务可用 seat 和 task 定位。判定用大小写无关形式，弯引号和换行仅为匹配正规化；原始英文保留。
BM-021 检查 Tang、带否定的 forget/或正向 remember 与 us。after all 和 I knew it 是另列的显式印证线索。BM-022 检查 Tang 对受话人的 wait/await 及 Dynasty/Empire 词形。BM-030 分查两侧名称、否定意愿及其生存对象、主语位置的 ruler/court/government，用 care if 表达的态度另列。Southern State 等写法只在名称词形项中缺少指定锚点，不据此断定错译。BM-031 区分作为检验者的朝廷（含 by 短语）与仅作为受赠者出现的朝廷。分源题列出双向变化，不将四种表达混成统一的文化损失率。BM030_stable_names.csv 的分母是两档都保有双侧名称锚点的 14 对。unique_wordings_sensitivity.csv 在每个源题、每个提示档内按英文逐字去重，改变的是计数单位。
case_evidence.json 含主文例句、原标签、可取得的原裁判理由以及 BM-030 的两条实际首轮提示。U02 和 U24 属于一名作者复核的未成式算题，24 升由作者复算。二者没有被写成程序自动判对的例子。same_p5_decisions.csv 固定同一组 70 份 P5 作者候选，5 份低分、56 份高分、9 份介于两者之间。全门禁遇不可用项按正式规约记缺测，在此 70 份中没有缺测。

三、独立检查
validate.py 从去标识观测出发，用逐点支配枚举复算两种目标、两种样本及每个方案的重抽入选频率。固定效应经与双向去均值实现不同的显式虚拟变量最小二乘解核对。检查还包括配对索引、回包评分、原句字符数、144 份英文的证据定位、同名保留子集、作者均分、判据门槛、单句 α、六席 W、40 项分层审计的超几何区间以及珠宝题两个最小解。test_analysis.py 覆盖并列不支配、受赠者与被动施事，以及带重复题族权重时的斜率。
