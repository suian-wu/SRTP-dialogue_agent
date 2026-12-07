from __future__ import annotations

import argparse
import json
from pathlib import Path

from .features import compute_session_features
from .report import build_parent_report
from .schema import DialogueSample
from .strategy import build_prompt_bundle, select_strategy


def load_samples(data_path: Path) -> list[DialogueSample]:
    samples: list[DialogueSample] = []
    for line in data_path.read_text(encoding="utf-8").splitlines():
        clean_line = line.strip()
        if not clean_line:
            continue
        samples.append(DialogueSample.from_dict(json.loads(clean_line)))
    return samples


def run_pipeline(sample: DialogueSample, output_dir: Path) -> dict[str, object]:
    features = compute_session_features(sample)
    decision = select_strategy(sample, features)
    prompt_bundle = build_prompt_bundle(features, decision)
    report = build_parent_report(sample, features, decision)

    output_dir.mkdir(parents=True, exist_ok=True)

    (output_dir / "demo_features.json").write_text(
        json.dumps(features.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (output_dir / "demo_strategy.json").write_text(
        json.dumps(decision.to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (output_dir / "demo_prompt_bundle.json").write_text(
        json.dumps(prompt_bundle, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (output_dir / "demo_parent_report.md").write_text(
        report.to_markdown(),
        encoding="utf-8",
    )
    (output_dir / "demo_session_log.jsonl").write_text(
        json.dumps(
            {
                "session": sample.to_dict(),
                "features": features.to_dict(),
                "decision": decision.to_dict(),
                "report": report.to_dict(),
            },
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    return {
        "features": features.to_dict(),
        "decision": decision.to_dict(),
        "prompt_bundle": prompt_bundle,
        "report_markdown": report.to_markdown(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the SRTP child-dialogue prototype.")
    parser.add_argument(
        "--data",
        default="data/sample_dialogues.jsonl",
        help="Path to the demo JSONL dataset.",
    )
    parser.add_argument(
        "--session-id",
        default="story_reading_001",
        help="Which session to run through the pipeline.",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs",
        help="Where to write demo outputs.",
    )
    args = parser.parse_args()

    root = Path.cwd()
    samples = load_samples(root / args.data)
    selected = next(
        (sample for sample in samples if sample.session_id == args.session_id),
        None,
    )
    if selected is None:
        available = ", ".join(sample.session_id for sample in samples)
        raise SystemExit(f"Unknown session_id: {args.session_id}. Available: {available}")

    result = run_pipeline(selected, root / args.output_dir)
    print(json.dumps(result["features"], ensure_ascii=False, indent=2))
    print(json.dumps(result["decision"], ensure_ascii=False, indent=2))
    return 0
