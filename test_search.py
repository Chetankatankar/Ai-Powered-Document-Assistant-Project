from app.services.search_service import search_similar_chunks

# question = "What is the Hindi meaning of Definitely?"
# question = "Definitely"
# question = "Explain the word Definitely"
question = "Explain the word Certainly"
results = search_similar_chunks(question, top_k=5)

print("\nUser Question:", question)
print("\nRelevant Results:")

for i, document in enumerate(results["documents"][0]):

    print(f"\nResult {i + 1}:")
    print(document)

    print("Distance:", results["distances"][0][i])