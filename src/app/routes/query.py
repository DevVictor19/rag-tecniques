from fastapi import APIRouter, HTTPException
from langchain_classic.schema import Document

from app.core.langfuse import langfuse
from app.schemas.query import QueryRequest
from app.services.advanced_rag_store import advanced_rag_store
from app.services.chat import chat
from app.services.naive_rag_store import naive_rag_store

router = APIRouter()


@router.post("/query")
async def query(req: QueryRequest):
    with langfuse.start_as_current_observation(
        as_type="span",
        name="query",
        input={"query": req.query, "rag_type": req.rag_type},
    ) as root_span:

        documents: list[Document] = []

        if req.rag_type == "naive_rag":
            documents = await naive_rag_store.query_documents(
                query=req.query,
            )
        elif req.rag_type == "advanced_rag":
            documents = await advanced_rag_store.query_documents(
                query=req.query,
            )
        else:
            raise HTTPException(
                status_code=400, detail=f"Unknown rag_type: {req.rag_type}"
            )

        llm_response = await chat.query_llm(req.query, documents)

        response = {
            "response": llm_response,
            "references": [
                {"content": doc.page_content, "metadata": doc.metadata}
                for doc in documents
            ],
        }

        root_span.update(output=response)

    return response
