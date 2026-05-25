"""Extract simple utterance rows from CHILDES CHAT (.cha) files.

Usage:
    python scripts/extract_childes_chat.py data/raw_childes/Tong --out outputs/childes_rows.jsonl

This script is intentionally conservative. It keeps only speaker code and raw
utterance text so the team can inspect patterns before any dataset conversion.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


TURN_RE = re.compile(r"^\*(?P<speaker>[A-Z0-9_]+):\s*(?P<text>.*)$")
AGE_RE = re.compile(r"@ID:\s*[^|]*\|[^|]*\|(?P<speaker>[^|]*)\|(?P<age>[^|]*)\|")


def parse_chat(path: Path) -> list[dict]:
    speaker_age: dict[str, str] = {}
    rows: list[dict] = []
    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        age_match = AGE_RE.match(raw)
        if age_match:
            speaker = age_match.group("speaker").strip()
            age = age_match.group("age").strip()
            if speaker and age:
                speaker_age[speaker] = age
            continue

        turn_match = TURN_RE.match(raw)
        if not turn_match:
            continue
        speaker = turn_match.group("speaker")
        text = turn_match.group("text").strip()
        rows.append(
            {
                "source_file": str(path),
                "speaker": speaker,
                "age": speaker_age.get(speaker, ""),
                "text": text,
            }
        )
    return rows


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="A .cha file or directory containing .cha files")
    parser.add_argument("--out", default="outputs/childes_rows.jsonl")
    args = parser.parse_args()

    src = Path(args.input)
    files = [src] if src.is_file() else sorted(src.rglob("*.cha"))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    total = 0
    with out.open("w", encoding="utf-8") as f:
        for path in files:
            for row in parse_chat(path):
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                total += 1
    print(f"wrote {total} rows to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
