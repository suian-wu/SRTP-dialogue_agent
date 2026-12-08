import argparse
import json
from pathlib import Path

from srtp_agent.core.live import run_live
from srtp_agent.schema import DialogueSample, DialogueTurn

CASES = {
    "main": ("2-3岁", "亲子共读", "嗯……小猫，睡觉", 3.1),
    "contrast": ("2-3岁", "亲子共读", "嗯……小猫，睡觉", 3.1),
    "story": ("5-6岁", "共同讲述", "小鸟飞到了树上，后来就跟着妈妈回家了", 1.0),
    "stop": ("4-5岁", "日常问答", "我不想说了", 1.0),
    "task": ("4-5岁", "现实任务", "我把玩具放回盒子里了", 1.0),
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=CASES, default="main")
    parser.add_argument("--output", type=Path, default=Path("midterm-output"))
    parser.add_argument("--require-live", action="store_true")
    args = parser.parse_args()
    age, scene, utterance, latency = CASES[args.case]
    turns = [DialogueTurn("child", utterance, latency)]
    if args.case == "contrast":
        age = "5-6岁"
        turns = [DialogueTurn("child", "我在绘本里看见一只小猫，它在篮子里睡觉")] + turns
        # Keep the current utterance identical and compare the same scene under altered
        # simulated session features through the explicit comparison below.
        from srtp_agent.core.features import compute_features
        from srtp_agent.core.strategy import select_strategy
        from dataclasses import replace
        sample = DialogueSample("comparison", "synthetic", age, scene, turns)
        features = compute_features(sample)
        print("同一句输入的策略对照")
        for ability, state in [("L1", "犹豫"), ("L4", "平稳"), ("L4", "需要安抚")]:
            decision = select_strategy(sample, replace(features, ability_band=ability, detected_emotion=state))
            print(ability, state, decision.main_strategy, decision.follow_up_goal)
        return 0

    result = run_live(DialogueSample("synthetic", "synthetic", age, scene, turns))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / f"{args.case}_report.md").write_text(result.pop("report"), encoding="utf-8")
    record = json.dumps(result, ensure_ascii=False)
    with (args.output / f"{args.case}_session.jsonl").open("a", encoding="utf-8") as file:
        file.write(record + "\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(args.require_live and result["status"] != "llm")


if __name__ == "__main__":
    raise SystemExit(main())
