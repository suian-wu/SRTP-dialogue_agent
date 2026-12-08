# 小语伴 · 学龄前儿童对话网站

本目录是可独立启动的文本互动原型。孩子的本轮表达进入特征提取、状态和能力判断、策略路由，再由阿里云百炼模型生成短回复。输入和输出分别经过安全检查，失败时使用固定回复。家长观察页从 SQLite 日志生成单次会话的轮数、MLU、TTR、策略分布和简单趋势。

网站默认绑定 `127.0.0.1`，供本机开发与演示。日志仅保存匿名会话编号、策略、状态、聚合特征和模型回复。儿童原话只用于当前请求及浏览器页面，不写入数据库。当前仅支持文本交互，浏览器内存保存本次会话的最近儿童话轮，刷新页面会开始新会话。

## 启动

在 Windows PowerShell 中进入此目录。

```powershell
cd D:\submit_project\srtp\repository\code
python -m pip install -r requirements.txt
$env:DASHSCOPE_API_KEY = [Environment]::GetEnvironmentVariable('DASHSCOPE_API_KEY', 'User')
[bool]$env:DASHSCOPE_API_KEY
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

浏览器打开 `http://127.0.0.1:8000`。默认调用华北 2（北京）业务空间 `https://llm-oy79u61ppi0rizvo.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` 的 `qwen-plus`。如业务空间授权其他模型，在启动前设置 `$env:SRTP_LLM_MODEL = '模型ID'`。可用 `SRTP_LLM_BASE_URL` 覆盖默认地址。密钥属于本机用户环境变量，后端进程直接读取，不进入前端文件。

首次可输入“嗯……小猫，睡觉”，观察二选一提示；切换至“共同讲述”和 5–6 岁可试叙事表达；输入“我不想说了”应停止追问。点击“家长观察”查看由本次日志生成的反馈。所有输入使用虚构示例。`/api/chat` 和 `/api/report/{session_id}` 是同站点接口。

## 使用边界

当前语言指标用于调整本次对话策略。页面反馈提供过程信息，不用于诊断。真实儿童试用需完成监护人同意和相应伦理流程。网站以本机演示方式运行，若需供多设备或互联网访问，应增加身份验证、访问控制及正式数据管理流程。

调用百炼接口用于推理与回复检验。本项目尚未包含模型训练或微调流程。

## 安全测试与复现

从本目录运行 `python -B tests/run_safety_matrix.py`，可执行 33 条固定模型输出和故障注入安全用例。运行 `python -B -m unittest discover -s tests -p test_chat.py` 可检查被过滤的多问题回复、无法识别输入和输出风险处理。逐条结果保存在 `../../midterm_evidence/04_evaluation/web_safety_results.csv`，源码指纹与复现摘要保存在同目录。测试阶段不会把本机 API Key 写入文件，也不会调用付费模型。
