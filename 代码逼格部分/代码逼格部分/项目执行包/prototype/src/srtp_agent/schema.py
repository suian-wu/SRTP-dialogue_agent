from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class DialogueTurn:
    speaker: str
    text: str
    response_latency_sec: float | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DialogueTurn":
        return cls(
            speaker=str(data["speaker"]),
            text=str(data["text"]),
            response_latency_sec=(
                float(data["response_latency_sec"])
                if data.get("response_latency_sec") is not None
                else None
            ),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class DialogueSample:
    session_id: str
    child_id: str
    age_group: str
    scene: str
    turns: list[DialogueTurn]
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DialogueSample":
        turns = [DialogueTurn.from_dict(item) for item in data["turns"]]
        return cls(
            session_id=str(data["session_id"]),
            child_id=str(data["child_id"]),
            age_group=str(data["age_group"]),
            scene=str(data["scene"]),
            turns=turns,
            metadata=dict(data.get("metadata", {})),
        )

    def child_turns(self) -> list[DialogueTurn]:
        return [turn for turn in self.turns if turn.speaker == "child"]

    def last_child_text(self) -> str:
        child_turns = self.child_turns()
        return child_turns[-1].text if child_turns else ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "session_id": self.session_id,
            "child_id": self.child_id,
            "age_group": self.age_group,
            "scene": self.scene,
            "turns": [turn.to_dict() for turn in self.turns],
            "metadata": self.metadata,
        }


@dataclass(slots=True)
class FeatureSummary:
    session_id: str
    age_group: str
    scene: str
    child_turn_count: int
    avg_mlu: float
    ttr: float
    avg_latency_sec: float
    detected_emotion: str
    interest_words: list[str]
    ability_band: str
    risk_flags: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class StrategyDecision:
    session_id: str
    main_strategy: str
    prompt_style: str
    follow_up_goal: str
    generated_reply: str
    guardrails: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class ParentReport:
    session_id: str
    title: str
    summary: str
    strengths: list[str]
    concerns: list[str]
    next_steps: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_markdown(self) -> str:
        lines = [
            f"# {self.title}",
            "",
            "## 本次互动概览",
            self.summary,
            "",
            "## 观察到的积极表现",
        ]
        lines.extend(f"- {item}" for item in self.strengths)
        lines.append("")
        lines.append("## 需要继续关注")
        lines.extend(f"- {item}" for item in self.concerns)
        lines.append("")
        lines.append("## 建议家长下一步配合")
        lines.extend(f"- {item}" for item in self.next_steps)
        lines.append("")
        return "\n".join(lines)
