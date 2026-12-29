from abc import ABC, abstractmethod;
from app.repositories.vector_repository import VectorRepository;

class IngestionService(ABC) :
    """
    This interface specifies operations to ingest converted markdown
    in the vector database after chunking properly.
    """

    def __init__(
            self,
            vector_repo: VectorRepository
    ):
        self._vector_repo = vector_repo;

    @abstractmethod
    def ingest_documents(self, markdown_file_name: str) -> object :
        """
        This method should load the file with the name `markdown_file_name`
        from `uploads/converted` and chunk it using `chonkie`. Use tokenizer as
        `word` and not `token`, then convert each chunk into langchain `Document`
        and ingest them in the vector repository using its `upsert` method. All generated
        documents from one file should have a unique generated UUID.
        """