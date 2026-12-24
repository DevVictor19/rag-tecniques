from fastapi import APIRouter

from app.core.langfuse import langfuse
from app.schemas.query import QueryRequest
from app.services.advanced_rag_store import advanced_rag_store
from app.services.chat import chat

router = APIRouter()


@router.post("/query")
async def query(req: QueryRequest):
    with langfuse.start_as_current_observation(
        as_type="span",
        name="query",
        input={"user_query": req.query},
    ) as root_span:

        documents = await advanced_rag_store.query_documents(
            query=req.query,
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
