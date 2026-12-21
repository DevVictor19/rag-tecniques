from fastapi import APIRouter

from app.schemas.query import QueryRequest
from app.services.chat import chat
from app.services.knowledge import knowledge

router = APIRouter()


@router.post("/query")
async def query(req: QueryRequest):
    documents = knowledge.query_documents(req.query)

    response = chat.query_llm(req.query, documents)

    references = [
        {"content": doc.page_content, "metadata": doc.metadata} for doc in documents
    ]

    return {"response": response, "references": references}
