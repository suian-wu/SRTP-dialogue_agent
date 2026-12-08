"""Analyze CHILDES Mandarin child utterances with jieba tokenization.

Inputs:
    feishu/week1-2/analysis/childes_turns.csv

Outputs:
    feishu/week1-2/analysis/childes_mlu_ttr_by_group.csv
    feishu/week1-2/analysis/childes_mlu_ttr_summary.md
    feishu/week1-2/analysis/childes_top_words_by_group.csv

The computed MLU is a project-oriented proxy:
    MLU = number of Chinese jieba tokens per target-child utterance

This is not a clinical morpheme-level MLU. It is intended for SRTP strategy
calibration: age bands, response length, and question difficulty.

The script keeps two token views:
    all_tokens: used for MLU, because function words still contribute to length.
    lexical_tokens: stopwords removed, used for TTR and top-word inspection.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path
from statistics import mean, median
from typing import Iterable

import jieba


STOPWORDS = {
    "的", "了", "是", "我", "你", "他", "她", "它", "们", "这", "那",
    "在", "不", "也", "就", "都", "和", "与", "把", "被", "让", "给",
    "上", "下", "里", "外", "前", "后", "说", "想", "看", "要", "有",
    "会", "能", "去", "来", "到", "很", "还", "又", "再", "没", "对",
    "吗", "嘛", "呢", "吧", "啊", "呀", "哦", "嗯", "啦", "呢", "么",
    "一个", "一下", "这个", "那个", "什么", "然后",
}

CHILD_SPEAKERS = {"CHI", "CH1", "CH2", "CH3"}
CHINESE_RE = re.compile(r"[\u4e00-\u9fff]")
AGE_RE = re.compile(r"^(?P<years>\d+);(?P<months>\d+)?")


def parse_age_years(age: str) -> float | None:
    """Parse CHILDES age strings such as 2;03.14, 4;11., or 6;."""
    age = (age or "").strip()
    match = AGE_RE.match(age)
    if not match:
        return None
    years = int(match.group("years"))
    months = int(match.group("months") or 0)
    return years + months / 12


def map_project_age_group(age: str) -> str:
    """Map CHILDES age to the project's three age bands."""
    value = parse_age_years(age)
    if value is None:
        return "未知"
    if 2 <= value < 4:
        return "2-3岁"
    if 4 <= value < 5.5:
        return "4-5岁"
    if 5.5 <= value <= 6.9:
        return "5-6岁"
    return "其他"


def clean_for_tokenization(text: str) -> str:
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    return text


def tokenize(text: str, *, remove_stopwords: bool) -> list[str]:
    tokens: list[str] = []
    for token in jieba.cut(clean_for_tokenization(text)):
        token = token.strip()
        if not token:
            continue
        if not CHINESE_RE.search(token):
            continue
        if remove_stopwords and token in STOPWORDS:
            continue
        tokens.append(token)
    return tokens


def percentile(values: list[int], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = round((len(ordered) - 1) * pct)
    return float(ordered[idx])


def safe_mean(values: Iterable[int]) -> float:
    values = list(values)
    return float(mean(values)) if values else 0.0


def is_child_row(row: dict[str, str]) -> bool:
    return row.get("role") == "Target_Child" or row.get("speaker") in CHILD_SPEAKERS


def analyze(input_csv: Path, output_dir: Path) -> list[dict[str, object]]:
    groups: dict[tuple[str, str], dict[str, object]] = {}

    with input_csv.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not is_child_row(row):
                continue

            text = (row.get("clean_text") or "").strip()
            if not text:
                continue

            all_tokens = tokenize(text, remove_stopwords=False)
            lexical_tokens = tokenize(text, remove_stopwords=True)
            if not all_tokens:
                continue

            corpus = row.get("corpus") or "unknown"
            age_group = map_project_age_group(row.get("age") or "")
            key = (corpus, age_group)
            bucket = groups.setdefault(
                key,
                {
                    "utterance_count": 0,
                    "mlu_counts": [],
                    "content_mlu_counts": [],
                    "all_tokens": [],
                    "lexical_tokens": [],
                    "age_values": set(),
                    "files": set(),
                },
            )
            bucket["utterance_count"] = int(bucket["utterance_count"]) + 1
            bucket["mlu_counts"].append(len(all_tokens))
            bucket["content_mlu_counts"].append(len(lexical_tokens))
            bucket["all_tokens"].extend(all_tokens)
            bucket["lexical_tokens"].extend(lexical_tokens)
            if row.get("age"):
                bucket["age_values"].add(row["age"])
            if row.get("file"):
                bucket["files"].add(row["file"])

    rows: list[dict[str, object]] = []
    top_word_rows: list[dict[str, object]] = []

    for (corpus, age_group), data in sorted(groups.items()):
        mlu_counts = list(data["mlu_counts"])
        content_mlu_counts = list(data["content_mlu_counts"])
        all_tokens = list(data["all_tokens"])
        lexical_tokens = list(data["lexical_tokens"])
        unique_lexical_tokens = set(lexical_tokens)
        token_counter = Counter(lexical_tokens)

        result = {
            "corpus": corpus,
            "age_group": age_group,
            "file_count": len(data["files"]),
            "utterance_count": data["utterance_count"],
            "avg_mlu": round(safe_mean(mlu_counts), 2),
            "median_mlu": round(float(median(mlu_counts)), 2),
            "mlu_p25": round(percentile(mlu_counts, 0.25), 2),
            "mlu_p75": round(percentile(mlu_counts, 0.75), 2),
            "mlu_p90": round(percentile(mlu_counts, 0.90), 2),
            "avg_content_mlu": round(safe_mean(content_mlu_counts), 2),
            "median_content_mlu": round(float(median(content_mlu_counts)), 2),
            "total_tokens": len(all_tokens),
            "lexical_tokens": len(lexical_tokens),
            "unique_lexical_tokens": len(unique_lexical_tokens),
            "lexical_ttr": round(len(unique_lexical_tokens) / max(len(lexical_tokens), 1), 4),
            "age_examples": "; ".join(sorted(data["age_values"])[:10]),
            "top_words": "、".join(word for word, _ in token_counter.most_common(12)),
        }
        rows.append(result)

        for rank, (word, count) in enumerate(token_counter.most_common(30), start=1):
            top_word_rows.append(
                {
                    "corpus": corpus,
                    "age_group": age_group,
                    "rank": rank,
                    "word": word,
                    "count": count,
                }
            )

    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_dir / "childes_mlu_ttr_by_group.csv", rows)
    write_csv(output_dir / "childes_top_words_by_group.csv", top_word_rows)
    write_markdown(output_dir / "childes_mlu_ttr_summary.md", rows)
    (output_dir / "childes_mlu_ttr_by_group.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return rows


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_markdown(path: Path, rows: list[dict[str, object]]) -> None:
    lines = [
        "# CHILDES MLU/TTR 统计摘要",
        "",
        "负责人：窦宇浩",
        "",
        "## 统计口径",
        "",
        "- 输入：`feishu/week1-2/analysis/childes_turns.csv`。",
        "- 范围：只统计 `Target_Child` 或 `CHI/CH1/CH2/CH3` 说话人。",
        "- 分词：使用 `jieba` 中文分词。",
        "- MLU：使用全中文 token 计算，因为功能词也会贡献话轮长度。",
        "- 内容词 MLU：移除常见停用词后计算，便于观察实词表达量。",
        "- 词汇 TTR：不重复内容词 token 数 / 内容词总 token 数。不同语料规模差异较大，TTR 只能横向参考，不能直接当作能力高低结论。",
        "- 本结果属于项目策略校准用近似值，不是临床严格语素 MLU。",
        "",
        "## 分组统计",
        "",
        "| 语料库 | 年龄段 | 文件数 | 儿童话轮 | 平均MLU | 中位MLU | P25 | P75 | P90 | 内容词MLU | 总词数 | 内容词数 | 不重复内容词 | 词汇TTR | 高频内容词 |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for row in rows:
        lines.append(
            f"| {row['corpus']} | {row['age_group']} | {row['file_count']} | "
            f"{row['utterance_count']} | {row['avg_mlu']} | {row['median_mlu']} | "
            f"{row['mlu_p25']} | {row['mlu_p75']} | {row['mlu_p90']} | "
            f"{row['avg_content_mlu']} | {row['total_tokens']} | {row['lexical_tokens']} | "
            f"{row['unique_lexical_tokens']} | {row['lexical_ttr']} | "
            f"{row['top_words']} |"
        )

    lines.extend(
        [
            "",
            "## 初步解释",
            "",
            "- `Tong` 的 2-3 岁组最接近低龄自然互动，可作为低龄短句和二选一提示的主要依据。",
            "- `LiReading` 覆盖阅读任务，能支撑亲子共读场景的扩展复述和生活化追问设计。",
            "- `ZhouNarratives` 覆盖 3-6 岁叙事任务，MLU 和 P90 明显更高，适合支撑共同讲述场景的叙事支架。",
            "- 如果某组 TTR 偏低，优先检查语料规模和任务重复性，不直接解释为儿童词汇能力弱。",
            "",
            "## 对策略参数的启发",
            "",
            "- 2-3 岁：AI 回复应继续限制在短句，优先二选一或指向性提示。",
            "- 4-5 岁：可以使用复述 + 一个轻量追问，避免连续开放问题。",
            "- 5-6 岁：共同讲述可使用时间顺序和因果追问，但每轮仍只问一个核心问题。",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input",
        default="feishu/week1-2/analysis/childes_turns.csv",
        help="CSV generated from CHILDES CHAT files",
    )
    parser.add_argument(
        "--out-dir",
        default="feishu/week1-2/analysis",
        help="Directory for MLU/TTR outputs",
    )
    parser.add_argument(
        "--keep-stopwords",
        action="store_true",
        help="Deprecated; MLU always keeps stopwords, TTR always removes them.",
    )
    args = parser.parse_args()

    rows = analyze(
        input_csv=Path(args.input),
        output_dir=Path(args.out_dir),
    )
    print(f"wrote {len(rows)} grouped rows to {Path(args.out_dir).resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
