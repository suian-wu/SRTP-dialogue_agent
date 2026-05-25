"""测试特征提取 + 策略路由。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from srtp_agent.schema import DialogueSample, DialogueTurn
from srtp_agent.core.features import compute_features
from srtp_agent.core.strategy import select_strategy
from srtp_agent.report.generator import build_parent_report


def _make_sample(age: str, scene: str, texts: list[str]) -> DialogueSample:
    turns = []
    for i, text in enumerate(texts):
        turns.append(DialogueTurn(speaker="child" if i % 2 == 0 else "ai", text=text))
    return DialogueSample(
        session_id="test_001",
        child_id="C00",
        age_group=age,
        scene=scene,
        turns=turns,
    )


def test_features_output():
    sample = _make_sample("4-5岁", "亲子共读", [
        "小猫", "你在说什么呀？", "小猫睡觉了", "对呀小猫睡觉了，它在哪里睡的呢？"
    ])
    features = compute_features(sample)
    assert features.age_group == "4-5岁"
    assert features.avg_mlu > 0
    assert 0 <= features.ttr <= 1
    assert len(features.interest_words) >= 0


def test_strategy_soothing():
    sample = _make_sample("2-3岁", "日常问答", ["害怕", "怕", "不要"])
    features = compute_features(sample)
    decision = select_strategy(sample, features)
    assert "安抚" in decision.main_strategy


def test_report_generation():
    sample = _make_sample("4-5岁", "亲子共读", [
        "小猫", "你在说什么呀？", "小猫睡觉了", "对呀小猫睡觉了"
    ])
    features = compute_features(sample)
    decision = select_strategy(sample, features)
    report = build_parent_report(sample, features, decision)
    md = report.to_markdown()
    assert "家长反馈报告" in md
    assert "互动概览" in md
