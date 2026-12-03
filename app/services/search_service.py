# from app.services.vector_db_service import collection
# from app.services.embedding_service import generate_embeddings


# def search_similar_chunks(question: str, top_k: int = 3):

#     # Step 1: Generate embedding for user question
#     question_embedding = generate_embeddings([question])

#     # Step 2: Search similar vectors in ChromaDB
#     results = collection.query(
#         query_embeddings=[
#             question_embedding[0].tolist()
#         ],
#         n_results=top_k
#     )

#     # Step 3: Return relevant documents
#     return results


import re

# from app.services.vector_db_service import collection
# from app.services.embedding_service import generate_embeddings


from app.services.vector_db_service import client
from app.services.embedding_service import generate_embeddings

# Connect to the BGE collection
collection = client.get_collection(
    name="document_embeddings_bge"
)

STOP_WORDS = {
    "what", "is", "the", "a", "an",
    "of", "in", "on", "for", "to",
    "and", "or", "how", "can", "i",
    "me", "my", "this", "that",
    "please", "tell", "give", "meaning",
    "hindi", "word", "explain"
}

SYNONYMS = {
    "certainly": ["definitely"],
    "definitely": ["certainly"],

    "integration": ["integrate", "connect", "connection"],
    "integrate": ["integration", "connect", "connection"],
    "connect": ["integration", "integrate", "connection"],
    "connection": ["integration", "integrate", "connect"]
}

def search_similar_chunks(question: str, top_k: int = 3):

    # Step 1: Generate question embedding
    question_embedding = generate_embeddings([question])

    # Step 2: Check collection
    total_records = collection.count()

    # Handle empty collection
    if total_records == 0:
        return {
            "ids": [[]],
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]],
            "keyword_scores": [[]]
        }

    # Step 3: Retrieve candidate chunks
    candidate_k = min(total_records, max(top_k * 10, 30))

    results = collection.query(
        query_embeddings=[
            question_embedding[0].tolist()
        ],
        n_results=candidate_k
    )

    documents = results["documents"][0]
    distances = results["distances"][0]
    ids = results["ids"][0]
    metadatas = results["metadatas"][0]

    # Step 4: Extract important keywords
    words = re.findall(r"\w+", question.lower())

    keywords = [
        word for word in words
        if word not in STOP_WORDS and len(word) > 1
    ]

    # Expand keywords using synonyms
    expanded_keywords = set(keywords)

    for word in keywords:
        expanded_keywords.update(SYNONYMS.get(word, []))

    keywords = list(expanded_keywords)

    # Step 5: Calculate keyword matching scores
    ranked_results = []

    for i, document in enumerate(documents):

        # document_words = set(
        #     re.findall(r"\w+", document.lower())
        # )

        document_words = set(re.findall(r"\w+", document.lower()))

        # Normalize common word variations
        document_words = {
            "objective" if word == "objectives" else word
            for word in document_words
        }

        keyword_score = sum(
            1 for word in keywords
            if word in document_words
        )

        matched_keywords = [
            word for word in keywords
            if word in document_words
        ]

        print({
            "matched_keywords": matched_keywords,
            "keyword_score": keyword_score
        })

        ranked_results.append({
            "id": ids[i],
            "document": document,
            "metadata": metadatas[i],
            "distance": distances[i],
            "keyword_score": keyword_score
        })

    # Step 6: Calculate hybrid relevance score
    for item in ranked_results:

        # Convert vector distance into semantic score
        semantic_score = 1 / (1 + max(item["distance"], 0))

        # Calculate keyword coverage
        keyword_score = (
            item["keyword_score"] / len(keywords)
            if keywords else 0
        )

        # Combine semantic and keyword scores
        item["hybrid_score"] = (
            0.75 * semantic_score +
            0.25 * keyword_score
        )

    # Rank by highest hybrid score
    ranked_results.sort(
        key=lambda item: item["hybrid_score"],
        reverse=True
    )

    # Step 7: Remove duplicate chunks
    unique_results = []
    seen_documents = set()

    for item in ranked_results:

        normalized_text = " ".join(
            item["document"].lower().split()
        )

        if normalized_text not in seen_documents:
            seen_documents.add(normalized_text)
            unique_results.append(item)

    ranked_results = unique_results

    # Step 8: Select relevant results
    # relevant_results = [
    #     item for item in ranked_results
    #     if item["keyword_score"] > 0
    # ]

    # # Step 9: Use vector search as fallback
    # if relevant_results:
    #     final_results = relevant_results[:top_k]
    # else:
    #     final_results = ranked_results[:top_k]

    relevant_results = [
        item for item in ranked_results
        if item["keyword_score"] >= 2
    ]

    if relevant_results:
        final_results = relevant_results[:top_k]
    else:
        final_results = ranked_results[:top_k]

    # Step 10: Return search results
    return {
        "ids": [[item["id"] for item in final_results]],
        "documents": [[item["document"] for item in final_results]],
        "metadatas": [[item["metadata"] for item in final_results]],
        "distances": [[item["distance"] for item in final_results]],
        "keyword_scores": [[item["keyword_score"] for item in final_results]],
        "hybrid_scores": [[item["hybrid_score"] for item in final_results]]
    }