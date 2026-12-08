from __future__ import annotations

from ..schema import DialogueSample, FeatureSummary, StrategyDecision


def select_strategy(sample: DialogueSample, features: FeatureSummary) -> StrategyDecision:
    """根据特征选择回应策略，返回策略决策对象。"""

    # 1) 安全优先
    if features.detected_emotion == "需要安抚":
        main = "情绪安抚+降低难度"
        max_len = 5
        qtype = "二选一"
        expansion = 0.1
        prompt_style = "安抚式短句"
        follow_up = "先恢复儿童参与意愿"
    elif features.detected_emotion == "犹豫" or features.ability_band in ("L1", "L2"):
        main = "指向性提示+二选一追问"
        max_len = 5
        qtype = "二选一"
        expansion = 0.1
        prompt_style = "一步一问"
        follow_up = "降低回答门槛，帮儿童先说出来"
    elif sample.scene == "亲子共读":
        main = "扩展复述+生活化追问"
        max_len = 8
        qtype = "是什么"
        expansion = 0.3
        prompt_style = "共读引导"
        follow_up = "把书中信息与儿童生活经验连接"
    elif sample.scene == "共同讲述":
        main = "叙事支架+因果追问"
        max_len = 12
        qtype = "为什么"
        expansion = 0.5
        prompt_style = "故事续讲"
        follow_up = "帮助儿童把片段经历讲得更完整"
    else:
        main = "兴趣跟随+温和扩展"
        max_len = 8
        qtype = "是什么"
        expansion = 0.3
        prompt_style = "自然陪伴"
        follow_up = "围绕儿童感兴趣的话题维持对话"

    guardrails = _build_guardrails(features)
    reply = _generate_reply(sample, features, main)

    return StrategyDecision(
        session_id=sample.session_id,
        main_strategy=main,
        max_sentence_length=max_len,
        question_type=qtype,
        expansion_ratio=expansion,
        prompt_style=prompt_style,
        follow_up_goal=follow_up,
        guardrails=guardrails,
        generated_reply=reply,
    )


def _build_guardrails(features: FeatureSummary) -> list[str]:
    rules = [
        "句子尽量短，避免连续提出两个以上问题",
        "优先使用贴近家庭场景的词汇，不引入抽象概念",
        "当儿童表现出犹豫或受挫时，先安抚再追问",
        "涉及现实任务时，鼓励亲子共同参与，不替代家长互动",
    ]
    if features.age_group == "2-3岁":
        rules.append("2-3岁阶段优先使用二选一或指向性提示")
    if features.scene == "共同讲述":
        rules.append("共同讲述场景优先追问时间、地点、人物和因果")
    return rules


def _generate_reply(sample: DialogueSample, features: FeatureSummary, main: str) -> str:
    last = sample.last_child_text().strip("。！？ ")
    focus = features.interest_words[0] if features.interest_words else "这个事情"

    if main == "情绪安抚+降低难度":
        return f"没关系，我们慢慢来。你是想说{focus}，还是想先抱抱妈妈？"
    if main == "指向性提示+二选一追问":
        return f"你刚才说的是“{last}”。我们来选一选：你更想说{focus}，还是别的小东西？"
    if main == "扩展复述+生活化追问":
        return f"原来是“{last}”。你家里有没有见过像这样的东西？"
    if main == "叙事支架+因果追问":
        return f"你已经讲出来了。接着发生了什么？为什么会这样？"
    return f"我听到你在说“{last}”。你愿意再多告诉我一点关于{focus}的事情吗？"
