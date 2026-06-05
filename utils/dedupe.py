import hashlib
import re
from difflib import SequenceMatcher


def content_hash(content: str) -> str:
    """
    Fast exact hash (for perfect duplicates)
    """
    return hashlib.md5(
        content.encode("utf-8")
    ).hexdigest()


def normalize_text(content: str) -> str:
    """
    Removes noise before comparison
    """

    content = content.lower()

    # remove extra whitespace
    content = re.sub(r"\s+", " ", content)

    # remove punctuation noise
    content = re.sub(r"[^\w\s]", "", content)

    return content.strip()


def similarity(a: str, b: str) -> float:
    """
    Lightweight similarity check (no ML needed)
    """

    return SequenceMatcher(
        None,
        a,
        b
    ).ratio()


def is_near_duplicate(
    new_content: str,
    existing_contents: list,
    threshold: float = 0.92
) -> bool:
    """
    Detects near-duplicate pages (important for RAG quality)
    """

    new_norm = normalize_text(new_content)

    for content in existing_contents:

        existing_norm = normalize_text(content)

        if similarity(new_norm, existing_norm) >= threshold:
            return True

    return False


def chunk_hash(chunk: str) -> str:
    """
    Separate fingerprint for chunks (VERY important for dataset_builder)
    """

    normalized = normalize_text(chunk)

    return hashlib.md5(
        normalized.encode("utf-8")
    ).hexdigest()