import numpy as np

from vectorstore.embeddings import generate_embeddings

from vectorstore.reranker import rerank_results


def semantic_search(query, index, dataset, top_k=5):

    query_embedding = generate_embeddings([query])

    query_embedding = np.array(query_embedding).astype("float32")

    distances, indices = index.search(query_embedding, top_k)

    results = []

    for idx in indices[0]:

        if idx < len(dataset):

            results.append(dataset[idx])

    reranked = rerank_results(
        query,
        results
    )

    return reranked[:5]