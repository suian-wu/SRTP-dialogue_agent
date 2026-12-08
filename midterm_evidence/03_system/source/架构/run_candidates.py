"""Run frozen strategy rules over unlabeled candidate dialogues.

This produces predictions only. Reference labels must come from an independent
annotator before agreement or recall can be calculated.
"""

import csv
import hashlib
import json
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from evaluate_blind import fingerprints
from srtp_agent.core.features import compute_features
from srtp_agent.core.strategy import select_strategy
from srtp_agent.schema import DialogueSample, DialogueTurn


def main() -> None:
    evidence = Path(__file__).resolve().parents[3] / "04_evaluation"
    source = evidence / "blind_candidates.csv"
    freeze = evidence / "frozen_rules.json"
    predictions = evidence / "candidate_predictions.csv"
    summary = evidence / "candidate_prediction_summary.json"

    frozen = json.loads(freeze.read_text(encoding="utf-8"))
    if fingerprints() != frozen:
        raise SystemExit("策略文件或分词器与冻结版本不同，已停止评估")

    with source.open(encoding="utf-8-sig", newline="") as file:
        candidates = list(csv.DictReader(file))
    if len(candidates) < 30 or len({row["id"] for row in candidates}) != len(candidates):
        raise SystemExit("候选样例不足 30 条或编号重复")

    state_map = {"需要安抚": "优先安抚", "犹豫": "降低难度"}
    results = []
    for row in candidates:
        sample = DialogueSample(
            row["id"], "synthetic", row["age_group"], row["scene"],
            [DialogueTurn("child", row["text"], float(row["latency"]))],
        )
        features = compute_features(sample)
        decision = select_strategy(sample, features)
        results.append({
            "id": row["id"],
            "age_group": row["age_group"],
            "scene": row["scene"],
            "text": row["text"],
            "latency": row["latency"],
            "predicted_state": state_map.get(features.detected_emotion, "正常互动"),
            "predicted_ability": features.ability_band,
            "predicted_strategy": decision.main_strategy,
            "strategy_reason": decision.follow_up_goal,
            "mlu": features.avg_mlu,
            "ttr": features.ttr,
        })

    with predictions.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)

    report = {
        "run_at": datetime.now(timezone(timedelta(hours=8))).isoformat(),
        "candidate_file": source.name,
        "candidate_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "frozen_rules_file": freeze.name,
        "frozen_rules_sha256": hashlib.sha256(freeze.read_bytes()).hexdigest(),
        "sample_count": len(results),
        "state_counts": dict(Counter(row["predicted_state"] for row in results)),
        "ability_counts": dict(Counter(row["predicted_ability"] for row in results)),
        "strategy_counts": dict(Counter(row["predicted_strategy"] for row in results)),
        "reference_labels_present": all(
            row[field].strip() for row in candidates for field in ("state", "ability", "strategy")
        ),
        "agreement": None,
        "recall": None,
        "confusion_matrix": None,
    }
    summary.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"已运行 {len(results)} 条，预测写入 {predictions}，汇总写入 {summary}")


if __name__ == "__main__":
    main()
