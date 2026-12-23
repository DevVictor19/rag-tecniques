from fastapi import APIRouter

from app.core.langfuse import langfuse
from app.schemas.query import QueryRequest
from app.services.chat import chat
from app.services.naive_rag_store import naive_rag_store

router = APIRouter()


@router.post("/query")
async def query(req: QueryRequest):
    with langfuse.start_as_current_observation(
        as_type="span",
        name="query",
        input={"user_query": req.query},
    ) as root_span:

        documents = naive_rag_store.query_documents(req.query)
        llm_response = chat.query_llm(req.query, documents)

        response = {
            "response": llm_response,
            "references": [
                {"content": doc.page_content, "metadata": doc.metadata}
                for doc in documents
            ],
        }

        root_span.update(output=response)

    return response
