"""Normalize a confirmed human-label workbook without changing its labels."""

import argparse
import csv
from datetime import date
from pathlib import Path

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parent
INPUT_FIELDS = ("id", "age_group", "scene", "text", "latency")
LABEL_FIELDS = ("state", "ability", "strategy")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--annotator", required=True)
    parser.add_argument("--annotation-date", required=True, type=date.fromisoformat)
    args = parser.parse_args()
    if args.output.exists():
        parser.error(f"输出文件已存在：{args.output}")
    workbook = load_workbook(args.source)
    sheet = workbook["标注"] if "标注" in workbook else workbook.active
    headers = [cell.value for cell in sheet[1]]
    expected = (*INPUT_FIELDS, *LABEL_FIELDS, "annotator", "annotation_date", "notes")
    if tuple(headers[:len(expected)]) != expected:
        parser.error("工作表列名或顺序与标注模板不同")
    with (ROOT / "blind_candidates.csv").open(encoding="utf-8-sig", newline="") as file:
        candidates = list(csv.DictReader(file))
    if sheet.max_row != len(candidates) + 1:
        parser.error("候选行数不一致")
    for row_no, candidate in enumerate(candidates, start=2):
        values = {field: sheet.cell(row_no, i).value for i, field in enumerate(expected, start=1)}
        for field in INPUT_FIELDS:
            if str(values[field]).strip() != candidate[field]:
                parser.error(f"{candidate['id']} 原始字段 {field} 被改动")
        if any(not str(values[field] or "").strip() for field in LABEL_FIELDS):
            parser.error(f"{candidate['id']} 标签未完成")
        sheet.cell(row_no, 9, args.annotator.strip())
        sheet.cell(row_no, 10, args.annotation_date.isoformat())
        # Preserve the source notes verbatim; the raw workbook remains available.
    workbook.save(args.output)
    print(f"已保留 {len(candidates)} 条原始人工标签并规范化元数据：{args.output}")


if __name__ == "__main__":
    main()
