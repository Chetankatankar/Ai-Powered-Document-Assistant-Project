from app.services.vector_db_service import collection
from app.services.embedding_service import generate_embeddings


questions = [
    "What is the Hindi meaning of Definitely?",
    "What is the meaning of Certainly?",
    "Explain database management."
]

for question in questions:

    print("\nQuestion:", question)

    embedding = generate_embeddings([question])

    results = collection.query(
        query_embeddings=[embedding[0].tolist()],
        n_results=collection.count()
    )

    for i, document in enumerate(results["documents"][0]):

        if (
            "definitely" in document.lower()
            or "certainly" in document.lower()
            or "database management" in document.lower()
        ):
            print("\nMatching document:")
            print("Distance:", results["distances"][0][i])
            print("Content:", document[:200])