from pathlib import Path, PureWindowsPath
from uuid import uuid4

from chonkie import RecursiveChunker
from fastapi import HTTPException
from langchain_core.documents import Document

from app.repositories.vector_repository import VectorRepository
from app.services.ingestion_service import IngestionService


class IngestionServiceImpl(IngestionService):
    def __init__(
        self,
        vector_repo: VectorRepository,
        upload_dir: str | Path = "uploads",
    ) -> None:
        super().__init__(vector_repo)
        self.converted_dir = Path(upload_dir) / "converted"

    @staticmethod
    def _validate_markdown_file_name(file_name: str | None) -> str:
        if not isinstance(file_name, str) or not file_name or file_name in {".", ".."}:
            raise HTTPException(status_code=400, detail="A markdown filename is required")
        if (
            "\x00" in file_name
            or "/" in file_name
            or "\\" in file_name
            or PureWindowsPath(file_name).drive
        ):
            raise HTTPException(status_code=400, detail="Invalid markdown filename")
        if Path(file_name).suffix.lower() != ".md":
            raise HTTPException(status_code=415, detail="Only markdown files can be ingested")
        return file_name

    def ingest_documents(self, markdown_file_name: str) -> object:
        file_name = self._validate_markdown_file_name(markdown_file_name)
        markdown_path = self.converted_dir / file_name
        if not markdown_path.is_file():
            raise HTTPException(
                status_code=404,
                detail=f"Markdown file '{file_name}' was not found",
            )

        try:
            markdown = markdown_path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise HTTPException(
                status_code=400,
                detail="Markdown file must contain valid UTF-8 text",
            ) from exc
        if not markdown.strip():
            raise HTTPException(status_code=400, detail="Markdown file is empty")

        chunker = RecursiveChunker(
            tokenizer="word",
            chunk_size=250,
            min_characters_per_chunk=25,
        )
        chunks = chunker.chunk(markdown)
        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="Markdown file did not produce any ingestible chunks",
            )

        document_id = uuid4()
        documents = [
            Document(
                page_content=chunk.text,
                metadata={
                    "source": file_name,
                    "chunk_index": index,
                },
            )
            for index, chunk in enumerate(chunks)
        ]
        self._vector_repo.upsert(document_id, documents)
        return {
            "document_id": str(document_id),
            "file_name": file_name,
            "chunk_count": len(documents),
        }