from uuid import uuid4

from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_qdrant import FastEmbedSparse, QdrantVectorStore, RetrievalMode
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
            name="query_documents",
            input={"user_query": query, "top_k": top_k},
        ) as retriever_trace:

            docs = self.__vector_store.similarity_search(
                query=query,
                k=top_k,
            )

            retriever_trace.update(
                output={
                    "documents_count": len(docs),
                    "documents": [doc.page_content for doc in docs],
                }
            )

        return docs


advanced_rag_store = AdvancedRagStoreService(settings)
