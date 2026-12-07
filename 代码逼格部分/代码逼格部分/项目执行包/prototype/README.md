# 前五周原型代码

这套代码不是正式产品，而是为了把“前五周已经做了什么”落到一个可以运行、可以截图、可以继续扩展的最小原型上。

覆盖内容：

- `data/sample_dialogues.jsonl`
  - 低龄儿童对话样例语料。
- `src/srtp_agent/`
  - 文本清洗、特征提取、策略路由、家长报告生成。
- `run_demo.py`
  - 运行整条 demo 链路。
- `outputs/`
  - 运行后生成的特征、策略、提示词和报告结果。
- `tests/test_pipeline.py`
  - 简单的单元测试，验证特征和策略链路能跑通。

## 运行方式

```powershell
cd D:\desk\SRTP\项目执行包\prototype
python .\run_demo.py
python -m unittest discover -s tests -p "test_pipeline.py"
```

## 这套代码对应的周次

- 第2周：样例语料与 schema
- 第3周：特征提取
- 第4周：策略路由与 prompt 束缚
- 第5周：家长报告与 demo 输出

## 适合截图的文件

- `outputs/demo_features.json`
- `outputs/demo_strategy.json`
- `outputs/demo_prompt_bundle.json`
- `outputs/demo_parent_report.md`
