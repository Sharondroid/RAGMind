from classifier.page_type import classify_page
from processor.chunk import chunk_text
from utils.dedupe import content_hash

import re
from collections import Counter

PAGE_SCORES = {
    "faq": 10,
    "support": 10,
    "docs": 9,
    "pricing": 8,
    "product": 7,
    "about": 4,
    "blog": 2,
    "general": 5
}

def extract_keywords(
    text,
    top_n=10
):

    words = re.findall(
        r"\b[a-zA-Z]{4,}\b",
        text.lower()
    )

    stopwords = {
        "that",
        "this",
        "with",
        "from",
        "your",
        "have",
        "will",
        "they",
        "their",
        "about",
        "there",
        "where",
        "which"
    }

    filtered = [

        word

        for word in words

        if word not in stopwords

    ]

    counts = Counter(filtered)

    return [

        word

        for word, _

        in counts.most_common(top_n)

    ]

def build_dataset(pages):

    seen_content_hashes = set()

    dataset = []

    chunk_id = 0

    for page in pages:

        content = page.get("content", "")

        if not content:
            continue

        page_type = classify_page(
            page.get("url", ""),
            page.get("title", ""),
            content
        )

        chunks = chunk_text(content)

        for index, chunk in enumerate(chunks):

            chunk_id_hash = content_hash(chunk)

            # skip duplicate chunks
            if chunk_id_hash in seen_content_hashes:
                continue

            seen_content_hashes.add(chunk_id_hash)

            dataset.append({

                "id": chunk_id,

                "url": page.get("url"),

                "title": page.get("title"),

                "page_type": page_type,

                "importance_score":
                    PAGE_SCORES.get(
                        page_type,
                        5
                    ),

                "chunk_index": index,

                "chunk": chunk,

                "keywords": extract_keywords(
                    chunk
                ),

                "chunk_length": len(chunk),

                "content_length":
                    page.get(
                        "content_length",
                        0
                    ),

                "used_playwright":
                    page.get(
                        "used_playwright",
                        False
                    )
            })

            chunk_id += 1

    return dataset
    