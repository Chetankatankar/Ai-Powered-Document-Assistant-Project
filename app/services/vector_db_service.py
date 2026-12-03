# # import chromadb

# # # Create persistent ChromaDB client
# # client = chromadb.PersistentClient(
# #     path="./chroma_db"
# # )

# # # Create or retrieve collection
# # collection = client.get_or_create_collection(
# #     name="document_embeddings"
# # )


# # def store_embeddings(chunks, embeddings, filename):

# #     ids = [
# #         f"{filename}_{i}"
# #         for i in range(len(chunks))
# #     ]

# #     collection.add(
# #         ids=ids,
# #         documents=chunks,
# #         embeddings=[embedding.tolist() for embedding in embeddings],
# #         metadatas=[
# #             {"filename": filename, "chunk_index": i}
# #             for i in range(len(chunks))
# #         ]
# #     )

# #     return len(ids)




# import chromadb
# import uuid

# # Create persistent ChromaDB client
# client = chromadb.PersistentClient(
#     path="./chroma_db"
# )

# # Create or retrieve collection
# collection = client.get_or_create_collection(
#     name="document_embeddings"
# )


# def store_embeddings(chunks, embeddings, filename):

#     # Delete previously stored chunks of the same PDF
#     collection.delete(
#         where={"filename": filename}
#     )

#     # Generate a unique document ID
#     document_id = str(uuid.uuid4())

#     # Generate unique IDs for chunks
#     ids = [
#         f"{document_id}_{i}"
#         for i in range(len(chunks))
#     ]

#     # Store chunks, embeddings and metadata
#     collection.add(
#         ids=ids,
#         documents=chunks,
#         embeddings=[
#             embedding.tolist()
#             for embedding in embeddings
#         ],
#         metadatas=[
#             {
#                 "filename": filename,
#                 "document_id": document_id,
#                 "chunk_index": i
#             }
#             for i in range(len(chunks))
#         ]
#     )

#     return len(ids)

import chromadb
import uuid

# Create persistent ChromaDB client
client = chromadb.PersistentClient(
    path="./chroma_db"
)

# Create or retrieve collection
# collection = client.get_or_create_collection(
#     name="document_embeddings"
# )

# Keep the original MiniLM collection as backup
minilm_collection = client.get_or_create_collection(
    name="document_embeddings"
)

# Use BGE collection for the application
collection = client.get_or_create_collection(
    name="document_embeddings_bge"
)


def store_embeddings(chunks, embeddings, filename):

    # Prepare documents and metadata
    documents = []
    metadatas = []

    for i, chunk in enumerate(chunks):

        # Support section-aware chunks
        if isinstance(chunk, dict):

            documents.append(chunk["text"])

            metadata = {
                "filename": filename,
                "document_id": None,
                "chunk_index": chunk.get("chunk_index", i),
                "section_number": chunk["section_number"],
                "section_name": chunk["section_name"]
            }

        # Support existing plain-text chunks
        else:

            documents.append(chunk)

            metadata = {
                "filename": filename,
                "document_id": None,
                "chunk_index": i
            }

        metadatas.append(metadata)

    # Generate a unique document ID
    document_id = str(uuid.uuid4())

    # Add document ID to metadata
    for metadata in metadatas:
        metadata["document_id"] = document_id

    # Generate unique IDs for chunks
    ids = [
        f"{document_id}_{i}"
        for i in range(len(documents))
    ]

    # Delete previously stored chunks of the same PDF
    collection.delete(
        where={"filename": filename}
    )

    # Store documents, embeddings and metadata
    collection.add(
        ids=ids,
        documents=documents,
        embeddings=[
            embedding.tolist()
            for embedding in embeddings
        ],
        metadatas=metadatas
    )

    return len(ids)


def get_all_documents():

    results = collection.get(
        include=["metadatas"]
    )

    documents = {}

    for metadata in results["metadatas"]:

        filename = metadata["filename"]
        document_id = metadata["document_id"]

        if filename not in documents:
            documents[filename] = {
                "filename": filename,
                "document_id": document_id,
                "total_chunks": 0
            }

        documents[filename]["total_chunks"] += 1

    return list(documents.values())


def delete_document(filename):

    results = collection.get(
        where={"filename": filename},
        include=[]
    )

    if not results["ids"]:
        return 0

    total_chunks = len(results["ids"])

    collection.delete(
        where={"filename": filename}
    )

    return total_chunks