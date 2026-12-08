"""Validate an independently labeled workbook and export UTF-8 CSV."""

import argparse
import csv
import hashlib
from datetime import date, datetime
from pathlib import Path

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parent
SOURCE_FIELDS = ("id", "age_group", "scene", "text", "latency")
FIELDS = (*SOURCE_FIELDS, "state", "ability", "strategy", "annotator", "annotation_date", "notes")
STATES = {"正常互动", "降低难度", "优先安抚"}
ABILITIES = {"L0", "L1", "L2", "L3", "L4"}
STRATEGIES = {
    "情绪安抚+降低难度", "指向性提示+二选一追问", "扩展复述+生活化追问",
    "叙事支架+因果追问", "兴趣跟随+温和扩展",
    "优先安抚+二选一追问", "优先安抚+生活化追问",
}


def cell_text(value):
    if value is None:
        return ""
    if isinstance(value, (datetime, date)):
        return value.strftime("%Y-%m-%d")
    return str(value).strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    workbook = load_workbook(args.source, read_only=True, data_only=True)
    sheet = workbook["标注"] if "标注" in workbook else workbook.active
    values = sheet.values
    header = tuple(cell_text(value) for value in next(values))
    if header[:len(FIELDS)] != FIELDS:
        parser.error("工作表列名或顺序与标注模板不同")
    rows = [dict(zip(header, map(cell_text, row))) for row in values if any(value is not None for value in row)]
    with (ROOT / "blind_candidates.csv").open(encoding="utf-8-sig", newline="") as file:
        candidates = list(csv.DictReader(file))
    with (ROOT / "candidate_predictions.csv").open(encoding="utf-8-sig", newline="") as file:
        predictions = list(csv.DictReader(file))
    if len(rows) != len(candidates):
        parser.error(f"需要 {len(candidates)} 行候选，当前为 {len(rows)} 行")

    errors = []
    for row, candidate, prediction in zip(rows, candidates, predictions):
        row_id = row["id"]
        for field in SOURCE_FIELDS:
            if row[field] != candidate[field]:
                errors.append(f"{row_id} 原始字段 {field} 被改动")
        if row["state"] not in STATES:
            errors.append(f"{row_id} state 无效")
        if row["ability"] not in ABILITIES:
            errors.append(f"{row_id} ability 无效")
        if row["strategy"] not in STRATEGIES:
            errors.append(f"{row_id} strategy 无效：{row['strategy']}")
        if not row["annotator"]:
            errors.append(f"{row_id} 缺 annotator")
        elif row["annotator"] == prediction["strategy_reason"]:
            errors.append(f"{row_id} annotator 填入了系统策略理由")
        try:
            date.fromisoformat(row["annotation_date"])
        except ValueError:
            errors.append(f"{row_id} annotation_date 应为 YYYY-MM-DD")

    if errors:
        for error in errors[:18]:
            print(error)
        raise SystemExit(f"校验未通过，共 {len(errors)} 处；未写入 CSV")
    if args.output.exists():
        raise SystemExit(f"输出文件已存在：{args.output}")

    with args.output.open("x", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows({field: row[field] for field in FIELDS} for row in rows)
    print(f"已导出 {len(rows)} 行：{args.output}")
    print(f"原 XLSX SHA-256：{hashlib.sha256(args.source.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
