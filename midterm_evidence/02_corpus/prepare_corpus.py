import json
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parents[1]
repo = root / "03_system/source"
expanded = (repo / "data/corpus/expanded_corpus.jsonl").read_text(encoding="utf-8").splitlines()
repairs = {
    32: ('一样"， "response_latency_sec"', '一样", "response_latency_sec"'),
    38: ('"今天帮助了几个人？"', '“今天帮助了几个人？”'),
    56: ('"如果可以去任何一个星球旅行，你最想去哪个？带着什么？"', '“如果可以去任何一个星球旅行，你最想去哪个？带着什么？”'),
    60: ('"我今天跑步得了第四名，但我学到了一个战术，下次会更好"', '“我今天跑步得了第四名，但我学到了一个战术，下次会更好”'),
}
for number, (before, after) in repairs.items():
    assert expanded[number - 1].count(before) == 1
    expanded[number - 1] = expanded[number - 1].replace(before, after)

seed = (repo / "架构/data/corpus/dou_seed_dialogues.jsonl").read_text(encoding="utf-8").splitlines()
rows = [json.loads(line) for line in expanded + seed]
assert len(rows) == len({row["session_id"] for row in rows}) == 72
out = Path(__file__).with_name("corpus72.jsonl")
out.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
print(Counter(row["age_group"] for row in rows))
print(Counter(row["scene"] for row in rows))
