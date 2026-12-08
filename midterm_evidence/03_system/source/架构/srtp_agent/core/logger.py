from __future__ import annotations

from ..schema import SessionLog
from ..schema import FeatureSummary as FS
from ..schema import StrategyDecision as SD
from ..schema import ParentReport as PR


def build_session_log(
    sample_id: str,
    child_id: str,
    age_group: str,
    scene: str,
    turns: list[dict],
    features: FS,
    decision: SD,
    report: PR,
    task_generated: str | None = None,
    task_completed: bool | None = None,
) -> SessionLog:
    from datetime import datetime

    return SessionLog(
        session_id=sample_id,
        child_id=child_id,
        timestamp=datetime.now().isoformat(),
        age_group=age_group,
        scene=scene,
        turns=turns,
        features=features.to_dict(),
        strategy=decision.to_dict(),
        task_generated=task_generated,
        task_completed=task_completed,
    )
