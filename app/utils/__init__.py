"""
Life Archive — Jieba tokenizer utility

Preprocesses Chinese text for FTS5 indexing by inserting spaces
between jieba-segmented words.  Also provides word-counting.
"""

import jieba


def segment_for_fts(text: str) -> str:
    """
    Segment Chinese text with jieba, join with spaces.

    FTS5's unicode61 tokenizer splits on whitespace, so this
    pre-segmentation ensures each Chinese word becomes a
    separately searchable token.

    Returns empty string for empty/whitespace-only input.
    """
    if not text or not text.strip():
        return ""
    words = jieba.cut(text)
    return " ".join(words)


def count_words(text: str) -> int:
    """
    Count words in text (Chinese-aware via jieba token count).

    For mixed Chinese/English text, jieba handles both reasonably.
    """
    if not text or not text.strip():
        return 0
    return len(list(jieba.cut(text)))