from qdrant_client import QdrantClient;
from langchain_core.embeddings import Embeddings;
from langchain_core.documents import Document;
from langchain_qdrant import QdrantVectorStore;
from app.config.settings import Settings;
from langchain_voyageai import VoyageAIEmbeddings;
from qdrant_client.http.models import Distance, VectorParams;
from uuid import UUID;
from qdrant_client.models import FieldCondition, Filter, FilterSelector, MatchValue

class VectorRepository :

    def __init__(self, *, client: QdrantClient, collection_name: str,
                 search_k: int = 10, embedding: Embeddings):

        self.client = client;
        self.collection_name = collection_name;
        self.search_k = search_k;
        self.embedding = embedding;

        self.store = QdrantVectorStore(
            client=client,
            collection_name=collection_name,
            embedding=embedding
        );

    @classmethod
    def from_settings(cls, settings: Settings) -> "VectorRepository" :

        return cls(
            client=QdrantClient(url=settings.qdrant_url),
            collection_name=settings.qdrant_collection_name,
            search_k=settings.search_k,
            embedding=VoyageAIEmbeddings(model=settings.embedding_model, api_key=settings.voyage_api_key)
        );

    def _ensure_collection(self) -> None :
        if self.client.collection_exists(self.collection_name) :
            return;

        vector_size = len(self.embedding.aembed_documents(["helloo"])[0]);
        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        );

    def upsert(self, document_id: UUID, docs: list[Document]):
        payload = [];

        for doc in docs :
            metadata = dict(doc.metadata);
            metadata["document_id"] = str(document_id);
            payload.append(
                Document(page_content=doc.page_content, metadata=metadata)
            )

        if payload :
            self.store.add_documents(payload);

    def search(self, query: str) -> list[Document] :
        return self.store.similarity_search(query=query, k=self.search_k);

    def delete_documents(self, document_id: UUID) ->None :
        self.client.delete(
            collection_name=self.collection_name,
            points_selector=FilterSelector(
                filter=Filter(
                    must=[
                        FieldCondition(
                            key="metadata.document_id",
                            match=MatchValue(value=str(document_id))
                        )
                    ]
                )
            ),
            wait=True
        );