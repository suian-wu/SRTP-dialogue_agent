from __future__ import annotations

from .schema import DialogueSample, FeatureSummary, StrategyDecision


def _build_guardrails(features: FeatureSummary) -> list[str]:
    base_rules = [
        "句子尽量短，避免连续提出两个以上问题",
        "优先使用贴近家庭场景的词汇，不引入抽象概念",
        "当儿童表现出犹豫或受挫时，先安抚再追问",
        "涉及现实任务时，鼓励亲子共同参与，不替代家长互动",
    ]
    if features.age_group == "2-3岁":
        base_rules.append("2-3岁阶段优先使用二选一或指向性提示")
    if features.scene == "共同讲述":
        base_rules.append("共同讲述场景优先追问时间、地点、人物和因果")
    return base_rules


def _pick_strategy(features: FeatureSummary) -> tuple[str, str, str]:
    if features.detected_emotion == "需要安抚":
        return (
            "情绪安抚 + 降低难度",
            "安抚式短句",
            "先让儿童恢复参与意愿，再提出简单问题",
        )
    if features.detected_emotion == "犹豫" or features.ability_band == "基础表达期":
        return (
            "指向性提示 + 二选一追问",
            "一步一问",
            "降低回答门槛，帮助儿童先说出来",
        )
    if features.scene == "亲子共读":
        return (
            "扩展复述 + 生活化追问",
            "共读引导",
            "把书中信息与儿童生活经验连接起来",
        )
    if features.scene == "共同讲述":
        return (
            "叙事支架 + 因果追问",
            "故事续讲",
            "帮助儿童把片段经历讲得更完整",
        )
    return (
        "兴趣跟随 + 温和扩展",
        "自然陪伴",
        "围绕儿童感兴趣的话题维持对话",
    )


def _generate_reply(sample: DialogueSample, features: FeatureSummary, main_strategy: str) -> str:
    last_child_text = sample.last_child_text().strip("。！？ ")
    focus = features.interest_words[0] if features.interest_words else "这个事情"

    if main_strategy == "情绪安抚 + 降低难度":
        return f"我听到你刚才有点紧张，我们先慢一点。你是想继续说{focus}，还是想先抱抱妈妈？"
    if main_strategy == "指向性提示 + 二选一追问":
        return f"你刚才说的是“{last_child_text}”。我们来一起选一选，好吗？你更想说{focus}，还是想说别的小东西？"
    if main_strategy == "扩展复述 + 生活化追问":
        return f"原来是“{last_child_text}”。我帮你把它说完整一点：{focus}和故事里的情节连起来了。那在你的生活里，你还见过像这样的地方吗？"
    if main_strategy == "叙事支架 + 因果追问":
        return f"你已经把开头讲出来了。接下来我们按顺序讲：先发生了什么，后来为什么会这样，最后你怎么做的？"
    return f"我听到你在说“{last_child_text}”。你愿意再多告诉我一点关于{focus}的事情吗？"


def select_strategy(sample: DialogueSample, features: FeatureSummary) -> StrategyDecision:
    main_strategy, prompt_style, follow_up_goal = _pick_strategy(features)
    generated_reply = _generate_reply(sample, features, main_strategy)
    guardrails = _build_guardrails(features)
    return StrategyDecision(
        session_id=sample.session_id,
        main_strategy=main_strategy,
        prompt_style=prompt_style,
        follow_up_goal=follow_up_goal,
        generated_reply=generated_reply,
        guardrails=guardrails,
    )


def build_prompt_bundle(features: FeatureSummary, decision: StrategyDecision) -> dict[str, object]:
    return {
        "system_prompt": {
            "role": "儿童语言支持型对话助手",
            "age_group": features.age_group,
            "scene": features.scene,
            "style": decision.prompt_style,
            "rules": decision.guardrails,
        },
        "strategy_prompt": {
            "ability_band": features.ability_band,
            "detected_emotion": features.detected_emotion,
            "interest_words": features.interest_words,
            "follow_up_goal": decision.follow_up_goal,
            "target_strategy": decision.main_strategy,
        },
    }
