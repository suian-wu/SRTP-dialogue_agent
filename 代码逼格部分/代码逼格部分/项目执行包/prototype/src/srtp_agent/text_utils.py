from __future__ import annotations

import re
from collections import Counter


TOPIC_LEXICON = [
    "小兔子",
    "树",
    "被子",
    "小熊",
    "小汽车",
    "妈妈",
    "公园",
    "狗",
    "故事",
    "睡觉",
    "打招呼",
    "读书",
    "积木",
]

STOPWORDS = {
    "",
    "的",
    "了",
    "呢",
    "呀",
    "啊",
    "哦",
    "吗",
    "我",
    "你",
    "他",
    "她",
    "它",
    "在",
    "有",
    "和",
    "就",
    "先",
    "再",
    "这个",
    "那个",
}

CHINESE_OR_WORD = re.compile(r"[A-Za-z0-9]+|[\u4e00-\u9fff]")
MULTISPACE = re.compile(r"\s+")


def normalize_text(text: str) -> str:
    normalized = text.strip()
    normalized = normalized.replace("...", "…")
    normalized = normalized.replace("。", "。 ")
    normalized = normalized.replace("，", "， ")
    normalized = normalized.replace("！", "！ ")
    normalized = normalized.replace("？", "？ ")
    normalized = MULTISPACE.sub(" ", normalized)
    return normalized.strip()


def tokenize_text(text: str) -> list[str]:
    normalized = normalize_text(text)
    return CHINESE_OR_WORD.findall(normalized)


def extract_interest_words(texts: list[str], top_k: int = 3) -> list[str]:
    joined = " ".join(texts)
    explicit_hits = [word for word in TOPIC_LEXICON if word in joined]
    if explicit_hits:
        return explicit_hits[:top_k]

    fallback_counter: Counter[str] = Counter()
    for text in texts:
        clean = "".join(token for token in tokenize_text(text) if token not in STOPWORDS)
        if len(clean) < 2:
            continue
        for idx in range(len(clean) - 1):
            gram = clean[idx : idx + 2]
            if gram not in STOPWORDS:
                fallback_counter[gram] += 1
    return [word for word, _ in fallback_counter.most_common(top_k)]
