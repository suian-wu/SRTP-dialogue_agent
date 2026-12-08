"""家长端 API（骨架）。"""

from __future__ import annotations

from fastapi import FastAPI

app = FastAPI(title="儿童语言成长日记 API")


@app.get("/api/child/{child_id}/overview")
def child_overview(child_id: str):
    return {"child_id": child_id, "message": "TODO: 接入数据库后返回真实数据"}


@app.get("/api/child/{child_id}/mlu_trend")
def mlu_trend(child_id: str, weeks: int = 8):
    return {"child_id": child_id, "weeks": weeks, "data": []}


@app.get("/api/child/{child_id}/weekly_report")
def weekly_report(child_id: str):
    return {"child_id": child_id, "report": "TODO"}
