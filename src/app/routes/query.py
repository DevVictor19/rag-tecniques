from fastapi import APIRouter
from app.services.chat import chat
from app.schemas.query import QueryRequest

router = APIRouter()


@router.post("/query")
async def query(req: QueryRequest):
    res, refs = chat.query_llm(req.query)
    return {"response": res, "references": refs}
