# 独立盲测与安全测试

用户确认最新版 30 条状态、能力与策略标签均由人工完成。原始工作簿保存为 [blind_human_submitted_20261208.xlsx](blind_human_submitted_20261208.xlsx)，规范化副本为 [blind_human_normalized.xlsx](blind_human_normalized.xlsx)，正式导入表为 [blind_final.csv](blind_final.csv)。旧版格式核验记录见 [annotation_xlsx_review.md](annotation_xlsx_review.md)，不能据此否定标签的人工来源。

`normalize_human_xlsx.py` 仅核对候选原文、保留 30 条人工标签，用标注者确认的 `why`、实际日期 `2026-12-08` 替换错列的标注人信息和不实日期；原始数字备注 `0` 保留。原始工作簿未修改。`import_blind_xlsx.py` 校验后导出 UTF-8 CSV。B08、B25 的两种组合策略保留原样，并在七类混淆矩阵中单独列示；系统仅输出既定五类。

人工标签对比结果见 [blind_result.json](blind_result.json)，分析见 [blind_analysis.md](blind_analysis.md)。策略一致率 28/30，即 93.3%；状态一致 28/30，能力一致 25/30。B08 与 B25 的人工策略均为组合策略，系统状态均判为正常互动，与人工的优先安抚不同；两条组合策略各 1 例，召回率均为 0。其余五类在本次样本上的召回率均为 100%，样本量较小。实际标注日期已更正为 2026-12-08；是否满足独立盲测条件仍需由项目组确认。

当前网站的 33 条安全用例见 [web_safety_results.csv](web_safety_results.csv)，分类、测试源码 SHA-256、通过数和匿名日志字段检查见 [web_safety_summary.json](web_safety_summary.json)。从 `repository/code` 运行 `python -B tests/run_safety_matrix.py` 可重新执行；模型回复和超时/断网均由测试程序注入，不产生付费 API 请求。完整语料、网站测试、候选预测与真实调用样例的复现入口为工作区根目录下的 `python -B midterm_evidence/reproduce.py --live`；不带 `--live` 时只运行本地可确定的部分，结果见 [reproduction_report.md](reproduction_report.md)。

2026 年 12 月 8 日已对 30 条未标注候选运行冻结规则，逐条预测见 [candidate_predictions.csv](candidate_predictions.csv)，运行时间、输入文件 SHA-256、规则指纹 SHA-256 与类别频次见 [candidate_prediction_summary.json](candidate_prediction_summary.json)。使用 `python -B run_candidates.py` 可在 `03_system/source/架构` 下复现。当前网站的 `features.py`、`strategy.py` 和 `text_utils.py` 与此次运行的对应文件逐字节一致。

冻结规则的首次逐条预测见 [candidate_predictions.csv](candidate_predictions.csv)，人工标签与逐条对比见 [blind_result.json](blind_result.json)。预测结果显示，全部 2–3 岁候选均判为 L1；该年龄分支优先级较高，长句样例也会落入 L1，属于后续需要分析的限制。

空白候选模板 [blind_independent_template.csv](blind_independent_template.csv) 保留供重测。首次人工标注已经归档，后续复测不得覆盖 [blind_result.json](blind_result.json)。

30 条候选是本次新写的合成短对话。评估按用户确认的人工标签计算，不能将这次指标表述为真实儿童使用效果。

- state 使用 正常互动 / 降低难度 / 优先安抚。
- ability 使用 L0–L4，参考已有项目标注规范。能力等级表示这次语言样本的策略信号。
- strategy 使用 情绪安抚+降低难度 / 指向性提示+二选一追问 / 扩展复述+生活化追问 / 叙事支架+因果追问 / 兴趣跟随+温和扩展。

`state` 依据本轮互动判断，明确拒绝或害怕通常选“优先安抚”，明显犹豫或需要更具体提示时选“降低难度”，其余选“正常互动”。`ability` 参照 [研究方案](../03_system/source/研究方案.md) 中 L0–L4 的表达特征。原标注还包含 B08、B25 两种组合策略，评估保留原值，不进行事后类别合并。

从 `midterm_evidence/03_system/source/架构` 执行以下命令，可用新的结果路径复核。已存在的首次结果文件不能覆盖。

```powershell
python -B evaluate_blind.py ../../../04_evaluation/frozen_rules.json --labels ../../../04_evaluation/blind_final.csv --result ../../../04_evaluation/blind_result.json --test-date 2026-12-08
python -B check_safety.py
python -B -m pytest -q
```

脚本校验策略源文件、YAML 和 jieba 版本，并以独占创建方式保存原始结果、召回率、混淆矩阵及待复核错误。组员须核对每条失败样例，归入标注歧义、特征误判或路由错误。冻结后保留首次正式输出，后续规则修改另建版本与评估。
