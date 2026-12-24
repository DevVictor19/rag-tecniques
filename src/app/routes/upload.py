from asyncio import gather

from fastapi import APIRouter, HTTPException, UploadFile

from app.services.advanced_rag_store import advanced_rag_store
from app.services.chunking import chunking
from app.services.naive_rag_store import naive_rag_store

router = APIRouter()


@router.post("/upload")
async def upload_file(file: UploadFile):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    chunks = await chunking.with_recursive_char_text_split(file)

    await gather(
        advanced_rag_store.add_documents(chunks), naive_rag_store.add_documents(chunks)
    )

    return {
        "filename": file.filename,
        "total_chunks": len(chunks),
        "chunks": [
            {"content": chunk.page_content, "metadata": chunk.metadata}
            for chunk in chunks
        ],
    }
