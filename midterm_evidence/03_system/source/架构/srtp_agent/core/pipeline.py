from __future__ import annotations

from .features import compute_features
from .strategy import select_strategy
from ..report.generator import build_parent_report
from ..schema import DialogueSample, ParentReport


def run_pipeline(sample: DialogueSample) -> dict:
    """跑完整链路：特征 → 策略 → 报告。"""
    features = compute_features(sample)
    decision = select_strategy(sample, features)
    report = build_parent_report(sample, features, decision)

    return {
        "features": features.to_dict(),
        "decision": decision.to_dict(),
        "report_text": report.to_markdown(),
        "report": report.to_dict(),
    }
