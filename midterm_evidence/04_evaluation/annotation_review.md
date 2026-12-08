# 独立标注文件核验

核验对象为 `blind_labeled.csv`，原文件已保留。本次未运行正式盲测，也未生成 `blind_result.json`。

- 文件有 30 行，实际编码为 GB18030；现有评估脚本读取 UTF-8 CSV。
- `state` 与系统预测 30/30 相同，`strategy` 与系统预测 30/30 相同，`ability` 与系统预测 26/30 相同。相同本身不能证明标注来源，但需要可追溯的独立标注记录。
- `annotator` 全列是系统的“策略理由”，不是标注者姓名或代号；`annotation_date` 全列是数字形式的 MLU 值，不是日期；`notes` 全列是 TTR 值。这些列与预测输出的列位置对应，表明文件混入了预测数据或发生了列错位。

请把 `blind_independent_template.csv` 交给未参与规则修改、且未看过 `candidate_predictions.csv` 的成员重新独立填写 `state`、`ability`、`strategy`、`annotator` 和 `annotation_date`。标注完成后保存为 UTF-8 CSV，再以该文件运行 `evaluate_blind.py`。原文件不应直接用于声称独立盲测结果。
