from enum import StrEnum

from pydantic import BaseModel


class RagType(StrEnum):
    NAIVE_RAG = "naive_rag"
    ADVANCED_RAG = "advanced_rag"


class QueryRequest(BaseModel):
    query: str
    rag_type: RagType
