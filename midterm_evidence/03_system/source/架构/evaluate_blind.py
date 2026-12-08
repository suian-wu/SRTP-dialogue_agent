"""Freeze rule sources before annotation and evaluate independent labels once."""
import argparse
from collections import Counter
import csv
from datetime import date
import hashlib
import json
from pathlib import Path

import jieba

from srtp_agent.core.features import compute_features
from srtp_agent.core.strategy import select_strategy
from srtp_agent.schema import DialogueSample, DialogueTurn


def fingerprints():
    files = sorted(Path("srtp_agent").rglob("*.py")) + sorted(Path("srtp_agent").rglob("*.yaml"))
    return {**{p.as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
            "jieba": jieba.__version__}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("freeze", type=Path)
    parser.add_argument("--labels", type=Path)
    parser.add_argument("--result", type=Path)
    parser.add_argument("--test-date", type=date.fromisoformat)
    args = parser.parse_args()
    current = fingerprints()
    if not args.labels:
        with args.freeze.open("x", encoding="utf-8") as out:
            json.dump(current, out, ensure_ascii=False, indent=2)
        return
    if not args.result or not args.test_date:
        parser.error("--labels requires --result and --test-date")
    if json.loads(args.freeze.read_text(encoding="utf-8")) != current:
        parser.error("Rule version or tokenizer changed")
    with args.labels.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    if (len(rows) < 30 or len({r["id"] for r in rows}) != len(rows)
            or not all(r[c].strip() for r in rows for c in ("state", "ability", "strategy"))):
        parser.error("Require 30+ unique samples with independent labels before evaluation")
    with (args.freeze.parent / "blind_candidates.csv").open(encoding="utf-8-sig", newline="") as source:
        candidates = list(csv.DictReader(source))
    original_fields = ("id", "age_group", "scene", "text", "latency")
    if len(rows) != len(candidates) or any(
        row[field] != candidate[field]
        for row, candidate in zip(rows, candidates)
        for field in original_fields
    ):
        parser.error("Candidate inputs or row order changed during annotation")
    allowed_states = {"正常互动", "降低难度", "优先安抚"}
    allowed_abilities = {"L0", "L1", "L2", "L3", "L4"}
    allowed_strategies = {
        "情绪安抚+降低难度", "指向性提示+二选一追问", "扩展复述+生活化追问",
        "叙事支架+因果追问", "兴趣跟随+温和扩展",
        "优先安抚+二选一追问", "优先安抚+生活化追问",
    }
    if any(
        row["state"] not in allowed_states
        or row["ability"] not in allowed_abilities
        or row["strategy"] not in allowed_strategies
        for row in rows
    ):
        parser.error("Unknown state, ability, or strategy label")
    if "annotator" in rows[0] and not all(row["annotator"].strip() for row in rows):
        parser.error("Annotator is missing")
    if "annotation_date" in rows[0]:
        try:
            for row in rows:
                date.fromisoformat(row["annotation_date"])
        except ValueError:
            parser.error("Annotation date must be YYYY-MM-DD")
    confusion = Counter()
    outcomes = []
    state_map = {"需要安抚": "优先安抚", "犹豫": "降低难度"}
    for row in rows:
        sample = DialogueSample(row["id"], "synthetic", row["age_group"], row["scene"],
                                [DialogueTurn("child", row["text"], float(row["latency"]))])
        features = compute_features(sample)
        actual = select_strategy(sample, features).main_strategy
        state = state_map.get(features.detected_emotion, "正常互动")
        expected = row["strategy"]
        confusion[expected, actual] += 1
        outcomes.append({**row, "actual_strategy": actual, "actual_state": state,
                         "actual_ability": features.ability_band,
                         "reason_to_review": (None if actual == expected else "特征或标注歧义待复核"
                                              if state != row["state"] or features.ability_band != row["ability"]
                                              else "路由或标注歧义待复核")})
    classes = sorted({v for pair in confusion for v in pair})
    matrix = {a: {b: confusion[a, b] for b in classes} for a in classes}
    score = sum(confusion[a, a] for a in classes) / len(rows)
    with args.result.open("x", encoding="utf-8") as out:
        json.dump({"date": args.test_date.isoformat(), "rules": current, "strategy_agreement": score,
                   "matrix": matrix, "recall": {a: confusion[a, a] / sum(matrix[a].values())
                                                 if sum(matrix[a].values()) else None for a in classes},
                   "failures": [r for r in outcomes if r["reason_to_review"]],
                   "rows": outcomes}, out, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
