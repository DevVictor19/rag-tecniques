from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.chunking import chunking
from app.services.knowledge import knowledge

router = APIRouter()


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    chunks = await chunking.simple_text_split(file)

    knowledge.add_documents(chunks)

    return {
        "filename": file.filename,
        "total_chunks": len(chunks),
        "chunks": [
            {"content": chunk.page_content, "metadata": chunk.metadata}
            for chunk in chunks
        ],
    }
