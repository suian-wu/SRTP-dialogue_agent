# SRTP 中期答辩资料导航

本目录是“基于 LLM 的支持学龄前儿童早期语言发展的具身对话 Agent 构建与自适应策略研究”的工作区。**中期答辩请以 [`midterm_evidence/08_defense`](midterm_evidence/08_defense/) 中的最新版材料为准**；根目录下名称相近的旧稿、旧 PPT 和 PDF 不作为本次答辩版本。

## 答辩时先打开

| 用途 | 文件 |
| --- | --- |
| 幻灯片 | [中期答辩.pptx](midterm_evidence/08_defense/中期答辩.pptx) |
| 幻灯片 PDF 备份 | [中期答辩.pdf](midterm_evidence/08_defense/中期答辩.pdf) |
| 逐页讲稿 | [逐页讲稿.md](midterm_evidence/08_defense/逐页讲稿.md) |
| 中期检查系统填报文字 | [中期检查填报稿.md](midterm_evidence/08_defense/中期检查填报稿.md) |
| 常见追问及回答 | [答辩问答.md](midterm_evidence/08_defense/答辩问答.md) |
| 68 秒网站演示录屏 | [website_demo.mp4](midterm_evidence/05_demo/website_demo.mp4) |
| 现场演示步骤 | [演示说明](midterm_evidence/05_demo/README.md) |

## 支撑材料

| 内容 | 位置 |
| --- | --- |
| 中期必做项和证据包总览 | [midterm_evidence/README.md](midterm_evidence/README.md) |
| 研究方案与文献资料 | [01_research](midterm_evidence/01_research/) |
| 72 条结构化样例、语料整理脚本 | [02_corpus](midterm_evidence/02_corpus/) |
| 系统架构、策略代码及配置 | [03_system](midterm_evidence/03_system/) |
| 30 条人工标签、评估结果、混淆矩阵、安全测试 | [04_evaluation](midterm_evidence/04_evaluation/README.md) |
| 真实模型调用样例与演示输出 | [05_demo](midterm_evidence/05_demo/) |
| 家长单次反馈示例 | [06_parent_report](midterm_evidence/06_parent_report/main_report.md) |
| 文本对话网站的前后端代码及启动方法 | [repository/code/README.md](repository/code/README.md) |
| 原始中期准备要求 | [中期答辩完成事项与准备指南](why看这里-----中期答辩完成事项与准备指南.md) |

## 当前数字的使用口径

- 历史 **97.2%** 是 72 条样例上的同集回归记录，缺少可重算的逐条原始预测；不要表述为独立泛化效果。
- 30 条人工标签与冻结规则的策略对比为 **28/30（93.3%）**，逐条结果见 [blind_result.json](midterm_evidence/04_evaluation/blind_result.json)。标注独立性尚待项目组确认，因此目前称为“人工标签对比”。
- 网站回归测试 **3/3**，安全模拟及故障注入测试 **33/33**；真实百炼接口有一次已归档的调用样例。安全测试中的模型回复和故障由测试程序注入。
- 所有语料及演示输入均为研究和工程用样例；现阶段没有真实儿童使用效果或诊断结论。

现场启动网站时，在 `repository/code` 目录按其 [README](repository/code/README.md) 操作。API 密钥只从本机环境变量读取，不放入仓库或答辩材料。
