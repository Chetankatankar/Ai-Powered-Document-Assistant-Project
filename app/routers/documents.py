import os

from fastapi import APIRouter, UploadFile, File, HTTPException

from pathlib import Path
from fastapi import Request, HTTPException
from fastapi.responses import FileResponse
from urllib.parse import quote

from app.services.pdf_service import extract_text_from_pdf
# from app.services.chunking_service import split_text_into_chunks
from app.services.chunking_service import split_text_into_section_chunks
from app.services.embedding_service import generate_embeddings
# from app.services.vector_db_service import store_embeddings
from app.services.vector_db_service import (
    store_embeddings,
    get_all_documents,
    delete_document
)

from app.schemas import QuestionRequest
from app.services.search_service import search_similar_chunks
from app.services.llm_service import generate_answer

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# @router.post("/upload_pdf")
# async def upload_pdf(upload_file: UploadFile = File(...)):

#     if not upload_file.filename.lower().endswith(".pdf"):
#         raise HTTPException(
#             status_code=400,
#             detail="Only PDF files are allowed"
#         )

#     file_path = os.path.join(UPLOAD_DIR, upload_file.filename)

#     try:
#         content = await upload_file.read()

#         with open(file_path, "wb") as disk_file:
#             disk_file.write(content)

#         # Step 1: Extract text
#         extracted_text = extract_text_from_pdf(file_path)

#         # # Step 2: Split text into chunks
#         # chunks = split_text_into_chunks(
#         #     extracted_text,
#         #     chunk_size=200,
#         #     chunk_overlap=30
#         # )

#         # # Step 3: Generate embeddings
#         # embeddings = generate_embeddings(chunks)
#         # Step 2: Split text into section-aware chunks
#         chunks = split_text_into_section_chunks(
#             extracted_text,
#             chunk_size=500,
#             chunk_overlap=50
#         )

#         # Step 3: Extract text from section-aware chunks
#         chunk_texts = [
#             chunk["text"]
#             for chunk in chunks
#         ]

#         # Step 4: Generate embeddings
#         embeddings = generate_embeddings(chunk_texts)

#         total_stored = store_embeddings(
#             chunks,
#             embeddings,
#             upload_file.filename
#         )

#         return {
#             "status": "1",
#             "message": "PDF uploaded and processed successfully",
#             "filename": upload_file.filename,
#             "total_characters": len(extracted_text),
#             "total_chunks": len(chunks),
#             "total_embeddings": len(embeddings),
#             "vector_dimensions": len(embeddings[0]) if embeddings else 0,
#             "chunks": chunks,
#             "total_stored": total_stored,
#         }

#     except HTTPException:
#         raise

#     except Exception as e:
#         raise HTTPException(
#             status_code=500,
#             detail=str(e)
#         )

#     finally:
#         await upload_file.close()



@router.post("/upload_pdf")
async def upload_pdf(upload_file: UploadFile = File(...)):

    if not upload_file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    file_path = os.path.join(UPLOAD_DIR, upload_file.filename)

    try:
        content = await upload_file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded PDF is empty"
            )

        with open(file_path, "wb") as disk_file:
            disk_file.write(content)

        # Step 1: Extract text
        extracted_text = extract_text_from_pdf(file_path)

        if not extracted_text or not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No readable text found in PDF"
            )

        # Step 2: Generate section-aware chunks
        chunks = split_text_into_section_chunks(
            extracted_text,
            chunk_size=500,
            chunk_overlap=50
        )

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No text chunks generated from PDF"
            )

        # Step 3: Extract chunk text
        chunk_texts = [
            chunk["text"]
            for chunk in chunks
        ]

        # Step 4: Generate embeddings
        embeddings = generate_embeddings(chunk_texts)

        if len(embeddings) != len(chunks):
            raise HTTPException(
                status_code=500,
                detail="Embedding generation failed"
            )

        # Step 5: Store in ChromaDB
        total_stored = store_embeddings(
            chunks,
            embeddings,
            upload_file.filename
        )

        return {
            "status": "success",
            "message": "PDF uploaded and processed successfully",
            "filename": upload_file.filename,
            "total_characters": len(extracted_text),
            "total_chunks": len(chunks),
            "total_embeddings": len(embeddings),
            "vector_dimensions": len(embeddings[0]),
            "total_stored": total_stored
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        await upload_file.close()




@router.post("/ask_question")
async def ask_question(request: QuestionRequest):

    question = request.question

    # Step 1: Search relevant document chunks
    results = search_similar_chunks(question, top_k=3)

    print("\n========== SEARCH SCORES ==========")

    for i in range(len(results["documents"][0])):

        print({
            "filename": results["metadatas"][0][i].get("filename"),
            "section": results["metadatas"][0][i].get("section_name"),
            "distance": results["distances"][0][i],
            "keyword_score": results["keyword_scores"][0][i],
            "hybrid_score": results["hybrid_scores"][0][i]
        })

    print("===================================\n")

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    if not documents:
        raise HTTPException(
            status_code=404,
            detail="No relevant information found in documents"
        )

    # Step 2: Combine retrieved chunks
    context = "\n\n".join(documents)

    # Handle known synonyms explicitly
    if "certainly" in question.lower() and "definitely" in context.lower():
        context += "\n\nNote: In this document, 'Definitely' represents the synonym 'Certainly'."

    print("\n========== RETRIEVED CONTEXT ==========")
    print(context)
    print("=======================================\n")

    # Step 3: Generate answer using Gemini
    answer = generate_answer(question, context)

    print("\n========== GEMINI ANSWER ==========")
    print(repr(answer))
    print("===================================\n")

    # Step 4: Extract source information
    sources = []
    seen_sources = set()

    for metadata in metadatas:

        filename = metadata.get("filename")
        section_name = metadata.get("section_name")
        chunk_index = metadata.get("chunk_index")

        source_key = (filename, section_name)

        if source_key not in seen_sources:
            seen_sources.add(source_key)

            sources.append({
                "filename": filename,
                "section_name": section_name,
                "chunk_index": chunk_index
            })

    # Step 5: Return answer with sources
    return {
        "status": "success",
        "question": question,
        "answer": answer,
        "retrieved_chunks": len(documents),
        "sources": sources
    }


@router.get("/view_document/{filename}", name="view_document")
async def view_document(filename: str):

    # Prevent directory traversal
    if Path(filename).name != filename:
        raise HTTPException(status_code=400, detail="Invalid filename")

    file_path = (Path(UPLOAD_DIR) / filename).resolve()
    upload_path = Path(UPLOAD_DIR).resolve()

    if file_path.parent != upload_path:
        raise HTTPException(status_code=400, detail="Invalid file path")

    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(status_code=404, detail="Document not found")

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=filename,
        content_disposition_type="inline"
    )



@router.get("/get_documents")
async def list_documents(request: Request):

    documents = get_all_documents()

    for document in documents:

        filename = document["filename"]

        document["file_url"] = str(
            request.url_for(
                "view_document",
                filename=filename
            )
        )

    return {
        "status": "success",
        "total_documents": len(documents),
        "documents": documents
    }




@router.delete("/delete_documents/{filename}")
async def remove_document(filename: str):

    total_deleted = delete_document(filename)

    if total_deleted == 0:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return {
        "status": "success",
        "message": "Document deleted successfully",
        "filename": filename,
        "deleted_chunks": total_deleted
    }