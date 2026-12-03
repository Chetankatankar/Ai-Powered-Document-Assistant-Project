
from app.services.pdf_service import extract_text_from_pdf
from app.services.chunking_service import split_text_into_chunks
from app.services.embedding_service import generate_embeddings


# Step 1: Extract text from PDF
text = extract_text_from_pdf("uploads/English-Volcabulary.pdf")


# Step 2: Generate chunks
chunks = split_text_into_chunks(
    text,
    chunk_size=500,
    chunk_overlap=50
)


# Step 3: Generate embeddings
embeddings = generate_embeddings(chunks)


# Step 4: Display results
print("Total Chunks:", len(chunks))
print("Total Embeddings:", len(embeddings))

print("Embedding Dimension:", len(embeddings[0]))

print("\nFirst Chunk:")
print(chunks[0])

print("\nFirst Embedding:")
print(embeddings[0])

print("\nEmbedding Test Successful!")
