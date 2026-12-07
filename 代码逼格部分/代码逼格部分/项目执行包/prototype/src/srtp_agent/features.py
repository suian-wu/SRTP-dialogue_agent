from __future__ import annotations

from statistics import mean

from .schema import DialogueSample, FeatureSummary
from .text_utils import STOPWORDS, extract_interest_words, normalize_text, tokenize_text


POSITIVE_WORDS = {"喜欢", "开心", "高兴", "想", "真", "好玩", "不错", "一起"}
NEGATIVE_WORDS = {"不想", "不要", "害怕", "难过", "生气", "不会", "哭", "怕"}
HESITATION_WORDS = {"这个", "那个", "嗯", "啊", "不知道", "…"}


def _estimate_emotion(texts: list[str], avg_mlu: float, avg_latency_sec: float) -> str:
    joined = "".join(texts)
    if any(word in joined for word in NEGATIVE_WORDS):
        return "需要安抚"
    if any(word in joined for word in HESITATION_WORDS) or (avg_mlu <= 1.5 and avg_latency_sec >= 2.5):
        return "犹豫"
    if any(word in joined for word in POSITIVE_WORDS):
        return "积极"
    return "平稳"


def _estimate_ability_band(age_group: str, avg_mlu: float) -> str:
    if age_group == "2-3岁" or avg_mlu < 2.0:
        return "基础表达期"
    if age_group == "4-5岁" or avg_mlu < 4.0:
        return "扩展表达期"
    return "叙事表达期"


def _build_risk_flags(emotion: str, avg_mlu: float, avg_latency_sec: float) -> list[str]:
    risk_flags: list[str] = []
    if emotion == "需要安抚":
        risk_flags.append("检测到负向情绪，优先降低难度并给予安抚")
    if avg_mlu < 1.5:
        risk_flags.append("表达长度偏短，问题应控制在一句内")
    if avg_latency_sec >= 2.5:
        risk_flags.append("应答时延偏高，建议使用二选一提示")
    return risk_flags


def compute_session_features(sample: DialogueSample) -> FeatureSummary:
    child_turns = sample.child_turns()
    child_texts = [normalize_text(turn.text) for turn in child_turns]
    tokenized = [tokenize_text(text) for text in child_texts]

    token_count = sum(len(tokens) for tokens in tokenized)
    unique_tokens = {
        token for tokens in tokenized for token in tokens if token not in STOPWORDS
    }
    avg_mlu = round(token_count / max(len(tokenized), 1), 2)
    ttr = round(len(unique_tokens) / max(token_count, 1), 2)

    latencies = [
        turn.response_latency_sec
        for turn in child_turns
        if turn.response_latency_sec is not None
    ]
    avg_latency_sec = round(mean(latencies), 2) if latencies else 0.0

    emotion = _estimate_emotion(child_texts, avg_mlu, avg_latency_sec)
    ability_band = _estimate_ability_band(sample.age_group, avg_mlu)
    risk_flags = _build_risk_flags(emotion, avg_mlu, avg_latency_sec)
    interest_words = extract_interest_words(child_texts)

    return FeatureSummary(
        session_id=sample.session_id,
        age_group=sample.age_group,
        scene=sample.scene,
        child_turn_count=len(child_turns),
        avg_mlu=avg_mlu,
        ttr=ttr,
        avg_latency_sec=avg_latency_sec,
        detected_emotion=emotion,
        interest_words=interest_words,
        ability_band=ability_band,
        risk_flags=risk_flags,
    )
