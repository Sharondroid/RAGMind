import json
import csv
from pathlib import Path
from datetime import datetime


# -------------------------
# VALIDATION
# -------------------------
def validate_item(item):
    return item.get("chunk") and item.get("url")


# -------------------------
# SAFE OUTPUT PATH
# -------------------------
def generate_output_path(base_name, extension):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return Path(f"output/{base_name}_{timestamp}.{extension}")


# -------------------------
# JSONL FORMAT (RAG / LLM READY)
# -------------------------
def to_jsonl_format(dataset):

    formatted = []

    for item in dataset:

        if not validate_item(item):
            continue

        formatted.append({
            "id": item.get("id"),

            # CORE CONTENT
            "content": item.get("chunk", ""),

            "content_stats": {
                "length": item.get("chunk_length", 0),
                "total_page_length": item.get("content_length", 0)
            },

            # SOURCE
            "source": {
                "url": item.get("url"),
                "title": item.get("title"),
                "page_type": item.get("page_type")
            },

            # CHUNK INFO
            "chunk": {
                "index": item.get("chunk_index", 0)
            },

            # CRAWL INFO
            "crawl": {
                "used_playwright": item.get("used_playwright", False),
                "priority_score": item.get("priority_score", None),
                "depth": item.get("depth", None),
                "is_duplicate": item.get("is_duplicate", False)
            },

            # ENRICHMENT
            "enrichment": {
                "keywords": item.get("keywords", []),
                "importance_score": item.get("importance_score", 5)
            }
        })

    return formatted


# -------------------------
# JSONL EXPORT 
# -------------------------
def export_to_jsonl(dataset, output_path=None):

    Path("output").mkdir(parents=True, exist_ok=True)

    if output_path is None:
        output_path = generate_output_path("dataset", "jsonl")

    records = to_jsonl_format(dataset)

    with open(output_path, "w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"[EXPORT COMPLETE] JSONL saved → {output_path}")

    return str(output_path)


# -------------------------
# CSV EXPORT
# -------------------------
def export_to_csv(dataset, output_path=None):

    Path("output").mkdir(parents=True, exist_ok=True)

    if output_path is None:
        output_path = generate_output_path("dataset", "csv")

    fieldnames = [
        "id",
        "url",
        "title",
        "page_type",
        "chunk_index",
        "importance_score",
        "chunk",
        "chunk_length",
        "content_length",
        "used_playwright"
    ]

    with open(output_path, "w", newline="", encoding="utf-8") as f:

        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for item in dataset:

            if not validate_item(item):
                continue

            writer.writerow({
                "id": item.get("id"),
                "url": item.get("url"),
                "title": item.get("title"),
                "page_type": item.get("page_type"),
                "chunk_index": item.get("chunk_index"),
                "importance_score": item.get("importance_score"),
                "chunk": item.get("chunk"),
                "chunk_length": item.get("chunk_length"),
                "content_length": item.get("content_length"),
                "used_playwright": item.get("used_playwright")
            })

    print(f"[EXPORT COMPLETE] CSV saved → {output_path}")

    return str(output_path)


# -------------------------
# REPORT EXPORT
# -------------------------
def export_report(dataset, crawl_metadata=None, output_path=None):

    Path("output").mkdir(parents=True, exist_ok=True)

    if output_path is None:
        output_path = generate_output_path("crawl_report", "json")

    report = {
        "timestamp": datetime.now().isoformat(),
        "total_items": len(dataset),
        "total_chars": sum(len(i.get("chunk", "")) for i in dataset),
        "pages": len(set(i.get("url") for i in dataset)),
        "metadata": crawl_metadata or {}
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"[REPORT SAVED] → {output_path}")

    return str(output_path)