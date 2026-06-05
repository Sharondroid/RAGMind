def rerank_results(
    query,
    results
):

    query_words = set(
        query.lower().split()
    )

    for result in results:

        score = (
            result.get(
                "importance_score",
                5
            )
        )

        chunk_words = set(
            result["chunk"]
            .lower()
            .split()
        )

        matches = len(
            query_words &
            chunk_words
        )

        score += matches

        result["rerank_score"] = score

    return sorted(
        results,
        key=lambda x:
            x["rerank_score"],
        reverse=True
    )