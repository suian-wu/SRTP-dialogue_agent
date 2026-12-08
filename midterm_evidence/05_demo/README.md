# 现场演示与录屏流程

已归档 [website_demo.mp4](website_demo.mp4)，时长约 68 秒。该视频由自动化浏览器录制，依次展示低龄共读的真实模型回复、家长观察、5–6 岁共同讲述和儿童拒绝继续后的停止追问。用户原始录屏保留在 `../04_evaluation/屏幕录制 2026-12-08 190449.mp4`，时长约 148 秒。答辩时优先使用 68 秒版本。

在 `midterm_evidence/03_system/source/架构` 下执行。原型依赖 Python 3.10+ 和 jieba，核心测试也可以用 pytest 运行。全程只使用固定的合成输入。

```powershell
python -B run_midterm.py --case main --output ../../../05_demo
python -B run_midterm.py --case contrast
python -B run_midterm.py --case stop --output ../../../05_demo
```

现场验收时在 Windows 用户环境变量中配置 `DASHSCOPE_API_KEY`，客户端默认使用北京业务空间地址 `https://llm-oy79u61ppi0rizvo.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` 和 `qwen-plus`。可用 `SRTP_LLM_BASE_URL`、`SRTP_LLM_MODEL` 覆盖地址与模型。API Key 应属于该北京业务空间，并具有调用所选模型的权限。不要把密钥写进文件、终端录屏或共享材料。带 `--require-live` 的主案例仅在真实模型成功生成且输出通过过滤时返回成功。保留这次匿名日志及对应报告。

录屏控制在约 75 秒。前 15 秒展示固定共读输入；接下来 20 秒展示特征、策略和理由；接下来 15 秒展示过滤后的回复及日志状态；后 15 秒打开家长报告；最后 10 秒展示儿童拒绝后停止追问。录屏前清除环境变量配置的命令历史视图。
