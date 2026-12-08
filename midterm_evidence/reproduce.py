"""Reproduce the midterm evidence available in this workspace."""

import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parent
SOURCE = ROOT / "03_system" / "source"
PROTOTYPE = SOURCE / "架构"
SITE = WORKSPACE / "repository" / "code"
EVALUATION = ROOT / "04_evaluation"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def execute(args, cwd):
    child_env = os.environ.copy()
    child_env["PYTHONIOENCODING"] = "utf-8"
    result = subprocess.run(
        args, cwd=cwd, env=child_env, capture_output=True, text=True, encoding="utf-8"
    )
    if result.returncode:
        raise RuntimeError(f"命令失败：{' '.join(args)}\n{result.stderr[-1500:]}")
    return result.stdout.strip()


def live_sample():
    if not os.environ.get("DASHSCOPE_API_KEY"):
        raise RuntimeError("--live 需要当前进程的 DASHSCOPE_API_KEY 环境变量")
    sys.path.insert(0, str(SITE))
    import app
    from fastapi.testclient import TestClient

    real_generate = app.generate
    request_record = {}

    def capture(system, dialogue):
        request_record["prompt"] = system
        request_record["dialogue"] = dialogue
        return real_generate(system, dialogue)

    with tempfile.TemporaryDirectory() as folder:
        with patch.object(app, "DATABASE", Path(folder) / "sample.sqlite3"):
            with patch.object(app, "generate", side_effect=capture):
                response = TestClient(app.app).post(
                    "/api/chat",
                    json={"age_group": "2-3岁", "scene": "亲子共读",
                          "text": "嗯……小猫，睡觉", "latency_sec": 3.1},
                )
    response.raise_for_status()
    result = response.json()
    result.pop("session_id", None)
    evidence = {
        "run_at": datetime.now(timezone(timedelta(hours=8))).isoformat(),
        "model": os.environ.get("SRTP_LLM_MODEL", "qwen-plus"),
        "base_url": os.environ.get(
            "SRTP_LLM_BASE_URL",
            "https://llm-oy79u61ppi0rizvo.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
        ),
        "request": request_record,
        "result": result,
        "api_key_saved": False,
        "sample_type": "固定合成输入的一次真实模型调用",
    }
    target = ROOT / "05_demo" / "live_llm_sample.json"
    target.write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"status": result["status"], "file": str(target.relative_to(ROOT))}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="额外调用一次真实百炼 API")
    args = parser.parse_args()

    execute([sys.executable, "-B", str(ROOT / "02_corpus" / "prepare_corpus.py")], WORKSPACE)
    execute([sys.executable, "-B", "run_candidates.py"], PROTOTYPE)
    execute([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"], SITE)
    execute([sys.executable, "-B", "tests/run_safety_matrix.py"], SITE)

    childes = json.loads((PROTOTYPE / "data/corpus/childes_stats/childes_summary.json").read_text(encoding="utf-8"))
    source_counts = {
        "files": sum(row["files"] for row in childes.values()),
        "total_turns": sum(row["turns_total"] for row in childes.values()),
        "child_turns": sum(row["child_turns"] for row in childes.values()),
    }
    assert source_counts == {"files": 472, "total_turns": 129433, "child_turns": 42728}

    corpus_path = ROOT / "02_corpus" / "corpus72.jsonl"
    corpus = [json.loads(line) for line in corpus_path.read_text(encoding="utf-8").splitlines()]
    assert len(corpus) == len({row["session_id"] for row in corpus}) == 72
    age_counts = Counter(row["age_group"] for row in corpus)
    scene_counts = Counter(row["scene"] for row in corpus)

    prediction_path = EVALUATION / "candidate_predictions.csv"
    with prediction_path.open(encoding="utf-8-sig", newline="") as file:
        predictions = list(csv.DictReader(file))
    assert len(predictions) == len({row["id"] for row in predictions}) == 30
    assert all(all(row.values()) for row in predictions)
    safety = json.loads((EVALUATION / "web_safety_summary.json").read_text(encoding="utf-8"))
    assert safety["passed"] == safety["cases"] and safety["storage_minimization_check"]

    report = {
        "run_at": datetime.now(timezone(timedelta(hours=8))).isoformat(),
        "python": sys.version.split()[0],
        "childes": source_counts,
        "corpus72": {
            "samples": len(corpus), "age_groups": dict(age_counts), "scenes": dict(scene_counts),
            "sha256": digest(corpus_path),
        },
        "candidate_predictions": {
            "samples": len(predictions), "sha256": digest(prediction_path),
            "agreement": None, "reason": "独立人工标签尚未提供",
        },
        "website_tests": {"regression": "3/3", "safety": f"{safety['passed']}/{safety['cases']}"},
        "safety_matrix": str((EVALUATION / "web_safety_results.csv").relative_to(ROOT)),
        "source_sha256": {
            str(path.relative_to(WORKSPACE)).replace("\\", "/"): digest(path)
            for path in [
                SITE / "app.py", SITE / "srtp_agent/core/live.py",
                SITE / "srtp_agent/core/features.py", SITE / "srtp_agent/core/strategy.py",
                SITE / "tests/run_safety_matrix.py", PROTOTYPE / "run_candidates.py",
                ROOT / "02_corpus/prepare_corpus.py",
            ]
        },
        "historical_same_set_metrics": {
            "reported_strategy_agreement": "97.2%",
            "reproduced": False,
            "reason": "缺历史逐条预测及原始统计脚本",
        },
    }
    if args.live:
        report["live_llm"] = live_sample()
    else:
        previous_live = ROOT / "05_demo" / "live_llm_sample.json"
        if previous_live.exists():
            saved = json.loads(previous_live.read_text(encoding="utf-8"))
            report["live_llm"] = {
                "status": saved["result"]["status"],
                "file": str(previous_live.relative_to(ROOT)),
                "recorded_at": saved["run_at"],
                "reused_previous_sample": True,
            }

    (EVALUATION / "reproduction_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    lines = [
        "# 中期证据复现记录", "",
        f"执行时间：{report['run_at']}。Python：{report['python']}。", "",
        f"- CHILDES 汇总：{source_counts['files']} 个文件，{source_counts['total_turns']} 个总话轮，{source_counts['child_turns']} 个目标儿童话轮。",
        f"- 结构化语料：{len(corpus)} 条，年龄段分布 {dict(age_counts)}，场景分布 {dict(scene_counts)}。",
        f"- 冻结规则候选预测：{len(predictions)} 条，独立人工标签尚未提供，因此一致率、召回率和混淆矩阵留空。",
        f"- 网站回归测试：3/3；模拟回复及故障注入安全测试：{safety['passed']}/{safety['cases']}，日志最小化检查通过。",
        "- 历史同集回归 97.2% 仅来自原填报材料。缺历史逐条预测和统计脚本，本次未复现该指标。",
    ]
    if "live_llm" in report:
        lines.append(f"- 真实百炼样例：{report['live_llm']['status']}，见 `../05_demo/live_llm_sample.json`。该回复是一次实际调用结果，重复运行本地复现脚本时沿用已记录样例。")
    lines.extend(["", "## 重复运行", "", "从工作区根目录执行 `python -B midterm_evidence/reproduce.py`。如需补一条真实模型调用，先在当前 PowerShell 加载 `DASHSCOPE_API_KEY`，再执行 `python -B midterm_evidence/reproduce.py --live`。真实生成回复可能因模型采样而变化。", "", "逐条安全测试见 `web_safety_results.csv`。运行时间和源码指纹见 `reproduction_report.json` 与 `web_safety_summary.json`。"])
    (EVALUATION / "reproduction_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("已写入复现报告：", EVALUATION / "reproduction_report.md")


if __name__ == "__main__":
    main()
