import re

import jieba

STOPWORDS = {
    "的", "了", "是", "我", "你", "他", "她", "它", "们", "这", "那",
    "在", "不", "也", "就", "都", "和", "与", "把", "被", "让", "给",
    "上", "下", "里", "外", "前", "后", "说", "想", "看", "要", "有",
    "会", "能", "去", "来", "到", "很", "还", "又", "再", "没", "对",
    "吗", "嘛", "呢", "吧", "啊", "呀", "哦", "嗯", "…",
}

INTEREST_PATTERN = re.compile(r"[一-鿿]{2,}")


def normalize_text(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"[「」『』“”\"'…\.\,\!\?\;\:\-\—\+\(\)\[\]【】\s]+", " ", text)
    return re.sub(r"\s{2,}", " ", text).strip()


def tokenize_text(text: str) -> list[str]:
    return [w for w in jieba.cut(text) if w.strip()]


def extract_interest_words(texts: list[str]) -> list[str]:
    counter: dict[str, int] = {}
    for text in texts:
        for match in INTEREST_PATTERN.findall(text):
            if match not in STOPWORDS and len(match) >= 2:
                counter[match] = counter.get(match, 0) + 1
    return [w for w, _ in sorted(counter.items(), key=lambda x: -x[1])[:3]]
