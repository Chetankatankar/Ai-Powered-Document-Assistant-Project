from app.services.pdf_service import extract_text_from_pdf
from app.services.chunking_service import split_text_into_chunks
from app.services.embedding_service import generate_embeddings
from app.services.vector_db_service import store_embeddings


# Step 1: Extract text using OCR
text = extract_text_from_pdf("uploads/English-Volcabulary.pdf")


# Step 2: Generate chunks
chunks = split_text_into_chunks(
    text,
    chunk_size=500,
    chunk_overlap=50
)


# Step 3: Generate embeddings
embeddings = generate_embeddings(chunks)


# Step 4: Store embeddings in ChromaDB
total_stored = store_embeddings(
    chunks,
    embeddings,
    "English-Volcabulary.pdf"
)


# Step 5: Display results
print("Total Chunks:", len(chunks))
print("Total Embeddings:", len(embeddings))
print("Total Stored in ChromaDB:", total_stored)

print("\nRe-indexing Successful!")
