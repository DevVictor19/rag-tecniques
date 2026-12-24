from uuid import uuid4

from langchain_classic.retrievers.contextual_compression import (
    ContextualCompressionRetriever,
)
from langchain_classic.retrievers.document_compressors import CrossEncoderReranker
from langchain_community.cross_encoders import HuggingFaceCrossEncoder
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_qdrant import FastEmbedSparse, QdrantVectorStore, RetrievalMode
from langfuse.langchain import CallbackHandler
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, SparseVectorParams, VectorParams
from qdrant_client.models import SparseIndexParams

from app.core.langfuse import langfuse
from app.core.settings import Settings, settings


class AdvancedRagStoreService:
    __sparse_vector_name = "sparse"
    __dense_vector_name = "dense"
    __collection_name = "advanced_rag_store"
    __vector_dimensionality = 3072

    def __init__(self, settings: Settings):
        self.__query_rewriter = ChatGoogleGenerativeAI(
            model="gemini-3.1-flash-lite",
            google_api_key=settings.google_api_key,
            max_tokens=None,
            timeout=None,
            max_retries=2,
        )

        self.__dense_embeddings = GoogleGenerativeAIEmbeddings(
            model="gemini-embedding-001",
            google_api_key=settings.google_api_key,
            output_dimensionality=self.__vector_dimensionality,
        )

        self.__sparse_embeddings = FastEmbedSparse(model_name="Qdrant/bm25")

        self.__qdrant = QdrantClient(url=settings.qdrant_url)

        self.__initialize_collection()

        self.__vector_store = QdrantVectorStore(
            client=self.__qdrant,
            collection_name=self.__collection_name,
            embedding=self.__dense_embeddings,
            sparse_embedding=self.__sparse_embeddings,
            retrieval_mode=RetrievalMode.HYBRID,
            vector_name=self.__dense_vector_name,
            sparse_vector_name=self.__sparse_vector_name,
        )

        self.__cross_encoder = HuggingFaceCrossEncoder(
            model_name="BAAI/bge-reranker-v2-m3"
        )

    def __initialize_collection(self):
        if not self.__qdrant.collection_exists(self.__collection_name):
            self.__qdrant.create_collection(
                collection_name=self.__collection_name,
                vectors_config={
                    "dense": VectorParams(
                        size=self.__vector_dimensionality, distance=Distance.COSINE
                    )
                },
                sparse_vectors_config={
                    "sparse": SparseVectorParams(index=SparseIndexParams(on_disk=False))
                },
            )

    async def __rewrite_query(self, query: str) -> str:
        system_prompt = """
          You are a query rewriting component in an Advanced RAG pipeline.

          Your task is to rewrite the user's query to improve document retrieval.

          Follow these rules:
          - Preserve the original intent and meaning.
          - Identify and resolve ambiguities when possible using the provided context.
          - Replace vague references with explicit terms when possible.
          - Expand acronyms or abbreviations when their meaning is clear.
          - Include relevant keywords and technical terminology.
          - Remove conversational expressions and unnecessary words.
          - Do not answer the question.
          - Do not introduce assumptions or information not present in the query.
          - Do not make the query unnecessarily verbose.

          **When the query is not ambiguous, you can leave it mostly unchanged.**

          Output only the rewritten query, without explanations,
          quotes, labels, or additional formatting."""

        messages = [
            SystemMessage(content=system_prompt.strip()),
            HumanMessage(content=query.strip()),
        ]

        ai_msg = await self.__query_rewriter.ainvoke(
            input=messages,
            config={
                "callbacks": [CallbackHandler()],
                "run_name": "query_rewriter_agent",
            },
        )

        return f"{ai_msg.text}"

    async def add_documents(self, documents: list[Document]):
        if len(documents) == 0:
            return

        ids = [str(uuid4()) for _ in documents]

        await self.__vector_store.aadd_documents(
            documents=documents,
            ids=ids,
        )

    async def query_documents(
        self, query: str, top_n_reranker: int = 5, top_k_retriever: int = 20
    ) -> list[Document]:
        with langfuse.start_as_current_observation(
            as_type="retriever",
            name="advanced_rag_query_documents",
            input={
                "user_query": query,
                "top_n_reranker": top_n_reranker,
                "top_k_retriever": top_k_retriever,
            },
        ) as retriever_trace:

            # Query Rewriting
            rewritten_query = await self.__rewrite_query(query)

            reranker = CrossEncoderReranker(
                model=self.__cross_encoder, top_n=top_n_reranker
            )
            compression_retriever = ContextualCompressionRetriever(
                base_compressor=reranker,
                base_retriever=self.__vector_store.as_retriever(
                    search_kwargs={"k": top_k_retriever}
                ),
            )

            # Hybrid Search + Reranking
            docs = await compression_retriever.ainvoke(
                input=rewritten_query,
                config={
                    "callbacks": [CallbackHandler()],
                    "run_name": "compression_retriever",
                },
            )

            retriever_trace.update(
                output={
                    "documents_count": len(docs),
                    "documents": [doc.page_content for doc in docs],
                }
            )

        return docs


advanced_rag_store = AdvancedRagStoreService(settings)
