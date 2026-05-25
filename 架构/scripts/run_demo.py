"""最小闭环 demo：语料 → 特征 → 策略 → 报告。"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from srtp_agent.schema import DialogueSample
from srtp_agent.core.pipeline import run_pipeline
from srtp_agent.config.settings import DATA_DIR, OUTPUT_DIR


def main() -> int:
    parser = argparse.ArgumentParser(description="SRTP 对话引擎 Demo")
    parser.add_argument("--data", default=str(DATA_DIR / "corpus" / "sample.jsonl"))
    parser.add_argument("--session-id", default="story_reading_001")
    parser.add_argument("--output-dir", default=str(OUTPUT_DIR))
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 加载语料
    data_path = Path(args.data)
    if not data_path.exists():
        print(f"[ERROR] 数据文件不存在: {data_path}")
        return 1

    samples: list[DialogueSample] = []
    for line in data_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        samples.append(DialogueSample.from_dict(json.loads(line)))

    sample = next((s for s in samples if s.session_id == args.session_id), None)
    if sample is None:
        available = ", ".join(s.session_id for s in samples)
        print(f"[ERROR] 未知 session_id: {args.session_id}。可用: {available}")
        return 1

    # 跑链路
    result = run_pipeline(sample)

    # 输出
    (output_dir / "features.json").write_text(
        json.dumps(result["features"], ensure_ascii=False, indent=2), encoding="utf-8")
    (output_dir / "strategy.json").write_text(
        json.dumps(result["decision"], ensure_ascii=False, indent=2), encoding="utf-8")
    (output_dir / "report.md").write_text(
        result["report_text"], encoding="utf-8")

    print(json.dumps(result["features"], ensure_ascii=False, indent=2))
    print(json.dumps(result["decision"], ensure_ascii=False, indent=2))
    print(result["report_text"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
