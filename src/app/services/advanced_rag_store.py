from uuid import uuid4

from langchain_classic.retrievers.contextual_compression import (
    ContextualCompressionRetriever,
)
from langchain_classic.retrievers.document_compressors import CrossEncoderReranker
from langchain_community.cross_encoders import HuggingFaceCrossEncoder
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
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

        cross_encoder = HuggingFaceCrossEncoder(model_name="BAAI/bge-reranker-v2-m3")
        self.__reranker = CrossEncoderReranker(model=cross_encoder, top_n=5)
        self.__callback_handler = CallbackHandler()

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

    def add_documents(self, documents: list[Document]):
        if len(documents) == 0:
            return

        ids = [str(uuid4()) for _ in documents]

        self.__vector_store.add_documents(
            documents=documents,
            ids=ids,
        )

    def query_documents(self, query: str, top_k: int = 5) -> list[Document]:
        with langfuse.start_as_current_observation(
            as_type="retriever",
            name="advanced_rag_query_documents",
            input={"user_query": query, "top_k": top_k},
        ) as retriever_trace:

            compression_retriever = ContextualCompressionRetriever(
                base_compressor=self.__reranker,
                base_retriever=self.__vector_store.as_retriever(
                    search_kwargs={"k": top_k}
                ),
            )

            docs = compression_retriever.invoke(
                input=query,
                config={"callbacks": [self.__callback_handler]},
            )

            retriever_trace.update(
                output={
                    "documents_count": len(docs),
                    "documents": [doc.page_content for doc in docs],
                }
            )

        return docs


advanced_rag_store = AdvancedRagStoreService(settings)
