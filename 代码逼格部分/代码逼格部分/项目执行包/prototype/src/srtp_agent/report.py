from __future__ import annotations

from .schema import DialogueSample, FeatureSummary, ParentReport, StrategyDecision


def build_parent_report(
    sample: DialogueSample,
    features: FeatureSummary,
    decision: StrategyDecision,
) -> ParentReport:
    strengths: list[str] = []
    concerns: list[str] = []
    next_steps: list[str] = []

    if features.avg_mlu >= 3:
        strengths.append("孩子能够说出较完整的短句，已经具备继续扩展表达的基础。")
    else:
        strengths.append("孩子愿意参与互动，只是当前更适合低门槛的提示式表达。")

    if features.interest_words:
        strengths.append(f"孩子对“{'、'.join(features.interest_words)}”表现出明显兴趣，可作为后续互动切入口。")
    else:
        strengths.append("本次互动中已有稳定关注对象，可继续通过熟悉物体维持参与。")

    if features.detected_emotion == "需要安抚":
        concerns.append("本次互动中出现了紧张或害怕线索，建议下次先从熟悉话题进入。")
    if features.detected_emotion == "犹豫":
        concerns.append("回答前等待时间偏长，说明提问难度可能偏高。")
    if features.avg_mlu < 2:
        concerns.append("当前平均表达长度偏短，暂不适合连续追问。")
    if not concerns:
        concerns.append("本次没有明显风险信号，后续重点观察表达丰富度是否稳定提升。")

    if sample.scene == "亲子共读":
        next_steps.append("继续使用共读场景，每次围绕图片或角色只追问一个问题。")
        next_steps.append("家长可优先使用“你觉得呢”“后来呢”这类短促提示。")
    elif sample.scene == "共同讲述":
        next_steps.append("鼓励孩子按“先发生什么-后来怎样-最后如何”顺序复述经历。")
        next_steps.append("家长在孩子卡住时只补一个线索，不要一次替孩子讲完整。")
    else:
        next_steps.append("优先选择孩子当前熟悉的玩具或人物，使用二选一问题降低难度。")
        next_steps.append("每轮互动控制在 5 分钟左右，重在愿意开口而不是回答很多。")

    next_steps.append(f"系统当前建议策略为“{decision.main_strategy}”，后续可继续沿这个方向迭代。")

    summary = (
        f"本次会话属于“{sample.scene}”场景，儿童年龄段为{sample.age_group}。"
        f"系统检测到平均表达长度约为 {features.avg_mlu}，词汇丰富度约为 {features.ttr}，"
        f"当前状态判断为“{features.detected_emotion}”，因此本轮采用“{decision.main_strategy}”作为主要回应策略。"
    )

    return ParentReport(
        session_id=sample.session_id,
        title=f"{sample.session_id} 家长反馈报告",
        summary=summary,
        strengths=strengths,
        concerns=concerns,
        next_steps=next_steps,
    )
