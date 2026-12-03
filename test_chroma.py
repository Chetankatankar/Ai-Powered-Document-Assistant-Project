# from app.services.vector_db_service import collection

# # Get total stored records
# total_records = collection.count()

# print("Total records:", total_records)

# # Retrieve one stored record
# results = collection.get(
#     limit=1,
#     include=["documents", "metadatas"]
# )

# print("\nStored document:")
# print(results["documents"][0])

# print("\nMetadata:")
# print(results["metadatas"][0])


from app.services.vector_db_service import collection

# Get total records
print("Total Records:", collection.count())

# Fetch stored records
results = collection.get(
    limit=3,
    include=["documents", "metadatas"]
)

# Display first 3 records
for i in range(len(results["ids"])):

    print("\nRecord:", i + 1)
    print("ID:", results["ids"][i])
    print("Document:", results["documents"][i])
    print("Metadata:", results["metadatas"][i])