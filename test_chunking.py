
from app.services.pdf_service import extract_text_from_pdf
from app.services.chunking_service import split_text_into_chunks


# Step 1: Extract text from PDF using OCR
text = extract_text_from_pdf("uploads/English-Volcabulary.pdf")


# Step 2: Split extracted text into chunks
chunks = split_text_into_chunks(
    text,
    chunk_size=500,
    chunk_overlap=50
)


# Step 3: Display results
print("Total Characters:", len(text))
print("Total Chunks:", len(chunks))


# Step 4: Display each chunk
for i, chunk in enumerate(chunks):

    print(f"\n{'=' * 50}")
    print(f"CHUNK {i + 1}")
    print(f"{'=' * 50}")

    print(chunk)

    print("\nChunk Characters:", len(chunk))

