# SRTP 中期答辩 P0 证据包

核验日期为 2026 年 12 月 8 日。P0 以准备指南第 4.1 节及第 11.1 节必带材料为准。

| 必做项 | 本地证据 | 尚需完成 |
| --- | --- | --- |
| P0-1 文本端到端和演示 | [68 秒浏览器演示](05_demo/website_demo.mp4)、[演示步骤及固定样例](05_demo/README.md)、[同句对照](05_demo/strategy_contrast.txt)、[真实百炼调用样例](05_demo/live_llm_sample.json)、[单次报告](06_parent_report/main_report.md) | 组员在答辩电脑上复核视频播放与现场操作 |
| P0-2 独立盲测 | [30 条人工标注原件](04_evaluation/blind_human_submitted_20261208.xlsx)、[规范化标签表](04_evaluation/blind_final.csv)、[冻结指纹](04_evaluation/frozen_rules.json)、[人工标签对比结果](04_evaluation/blind_result.json)、[分析及日期更正](04_evaluation/blind_analysis.md) | 策略一致 28/30（93.3%）；实际标注日期已更正为 2026-12-08，独立标注条件仍待项目组确认 |
| P0-3 安全护栏 | [当前网站安全测试逐条结果](04_evaluation/web_safety_results.csv) 33/33；[汇总与源码指纹](04_evaluation/web_safety_summary.json)；网站回归测试 3/3 | 这些结果来自模拟回复与故障注入，真实模型样例见 P0-1 |
| P0-4 可复现归档 | [复现脚本](reproduce.py)、[复现报告](04_evaluation/reproduction_report.md)、[72 条工程样例](02_corpus/corpus72.jsonl)、[CHILDES 摘要](03_system/source/架构/data/corpus/childes_stats/childes_summary.json)、[标注规范](03_system/source/架构/docs/childes/child_dialogue_annotation_guideline.md) | 补交历史回归的基线、逐条输出及统计脚本；外部介质双备份待组员确认 |
| P0-5 答辩材料 | [填报稿](08_defense/中期检查填报稿.md)、[PPT](08_defense/中期答辩.pptx)、[PDF](08_defense/中期答辩.pdf)、[逐页讲稿](08_defense/逐页讲稿.md)、[15 个追问](08_defense/答辩问答.md) | 如学院另有表格或系统期限，由负责人按正式通知核对 |

## 数据来源

- Git 本地已有的 `origin/douyuhao/week1-2-childes` 分支，提交 `0d4b80a`。分支包含 CHILDES 汇总、60 条扩展语料、12 条种子样例、配置和研究资料。合并时只修复扩展语料的 4 处 JSON 引号，保留原有标注，见 [整理脚本](02_corpus/prepare_corpus.py)。
- CHILDES 摘要核对为 472 个文件、129,433 总话轮、42,728 个目标儿童话轮。72 条工程样例覆盖三个年龄段，各 24 条，四类场景各 19、17、18、18 条（共读、共同讲述、日常、现实任务）。
- 历史记录中的能力 90.3%、决策状态 93.1%、策略 97.2% 属同集回归。当前恢复的文档和语料不足以重算该指标。冻结指纹对应本次恢复的路由版本，YAML 为原有参考配置，当前路由逻辑仍在代码中。
- 当前网站安全结果使用模拟模型回复与故障注入。真实百炼接口已用固定合成样例调用一次并归档，完整响应状态为 `llm`。30 条人工标注已归档，与冻结规则的策略对比一致率为 93.3%；实际标注日期为 2026-12-08，独立盲测资格待核实。
