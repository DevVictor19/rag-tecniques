from uuid import uuid4

from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams

from app.core.langfuse import langfuse
from app.core.settings import Settings, settings


class NaiveRagStoreService:
    __vector_name = "embedding"
    __collection_name = "naive_rag"
    __vector_dimensionality = 768

    def __init__(self, settings: Settings):
        self.__embeddings = GoogleGenerativeAIEmbeddings(
            model="gemini-embedding-001",
            google_api_key=settings.google_api_key,
            output_dimensionality=self.__vector_dimensionality,
        )

        self.__qdrant = QdrantClient(url=settings.qdrant_url)

        self.__initialize_collection()

        self.__vector_store = QdrantVectorStore(
            client=self.__qdrant,
            collection_name=self.__collection_name,
            vector_name=self.__vector_name,
            embedding=self.__embeddings,
        )

    def __initialize_collection(self):
        if not self.__qdrant.collection_exists(self.__collection_name):
            self.__qdrant.create_collection(
                collection_name=self.__collection_name,
                vectors_config={
                    self.__vector_name: VectorParams(
                        size=self.__vector_dimensionality,
                        distance=Distance.COSINE,
                    )
                },
            )

    async def add_documents(self, documents: list[Document]):
        if len(documents) == 0:
            return

        ids = [str(uuid4()) for _ in documents]

        await self.__vector_store.aadd_documents(
            documents=documents,
            ids=ids,
        )

    async def query_documents(self, query: str, top_k: int = 5) -> list[Document]:
        with langfuse.start_as_current_observation(
            as_type="retriever",
            name="naive_rag_query_documents",
            input={"user_query": query, "top_k": top_k},
        ) as retriever_trace:

            docs = await self.__vector_store.asimilarity_search(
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


naive_rag_store = NaiveRagStoreService(settings)
