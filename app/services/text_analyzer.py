"""
ImageInsight — Text Analyzer

Provides lightweight NLP utilities that run entirely in-process:
word frequency counting and keyword position finding for the UI
highlight feature.
"""

import re
from collections import Counter
from typing import TypedDict


class FrequencyItem(TypedDict):
    word: str
    count: int


# Common English stop-words to exclude from frequency counts
_STOP_WORDS = frozenset(
    "the a an and or but in on at to for of is it this that with as by from "
    "be are was were been not no nor so if do did has had have its i me my we "
    "you your he she they them their our us".split()
)


def word_frequency(text: str, top_n: int = 10) -> list[FrequencyItem]:
    """
    Return the *top_n* most common meaningful words in *text*,
    each as ``{"word": ..., "count": ...}``.
    """
    words = re.findall(r"[a-zA-Z]{2,}", text.lower())
    filtered = [w for w in words if w not in _STOP_WORDS]
    counts = Counter(filtered).most_common(top_n)
    return [{"word": w, "count": c} for w, c in counts]


def find_keywords(text: str, keywords: list[str]) -> list[dict]:
    """
    For each keyword, return every occurrence's start and end
    character offset inside *text*.  Used by the frontend to
    render highlighted spans.
    """
    results: list[dict] = []
    lower_text = text.lower()
    for kw in keywords:
        kw_lower = kw.lower().strip()
        if not kw_lower:
            continue
        start = 0
        while True:
            idx = lower_text.find(kw_lower, start)
            if idx == -1:
                break
            results.append({"keyword": kw, "start": idx, "end": idx + len(kw_lower)})
            start = idx + 1
    return results
