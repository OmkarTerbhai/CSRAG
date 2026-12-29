from io import BytesIO
from pathlib import Path, PureWindowsPath

from fastapi import File, HTTPException, UploadFile
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from app.services.document_service import DocumentService


class DocumentServiceImpl(DocumentService):
    def __init__(self, upload_dir: str | Path = "uploads") -> None:
        self.upload_dir = Path(upload_dir)

    @staticmethod
    def _validate_file_name(file_name: str | None) -> str:
        if not file_name or file_name in {".", ".."}:
            raise HTTPException(status_code=400, detail="A filename is required")
        if (
            "\x00" in file_name
            or "/" in file_name
            or "\\" in file_name
            or PureWindowsPath(file_name).drive
        ):
            raise HTTPException(status_code=400, detail="Invalid filename")
        if Path(file_name).suffix.lower() != ".pdf":
            raise HTTPException(status_code=415, detail="Only PDF files are supported")
        return file_name

    @staticmethod
    def _validate_pdf_content(content: bytes) -> None:
        if not content or b"%PDF-" not in content[:1024]:
            raise HTTPException(status_code=415, detail="The uploaded file is not a PDF")
        try:
            reader = PdfReader(BytesIO(content))
            len(reader.pages)
        except (PdfReadError, OSError, ValueError) as exc:
            raise HTTPException(status_code=400, detail="The uploaded PDF is invalid or unreadable") from exc

    def upload_file(self, file: UploadFile = File(...)) -> object:
        if file is None:
            raise HTTPException(status_code=400, detail="A file is required")

        file_name = self._validate_file_name(file.filename)
        content = file.file.read()
        self._validate_pdf_content(content)

        self.upload_dir.mkdir(parents=True, exist_ok=True)
        destination = self.upload_dir / file_name
        destination.write_bytes(content)
        return {"file_name": file_name, "file_path": str(destination)}

    def convert_to_markdown(self, file_name: str) -> object:
        file_name = self._validate_file_name(file_name)
        source = self.upload_dir / file_name
        if not source.is_file():
            raise HTTPException(status_code=404, detail=f"PDF file '{file_name}' was not found")

        try:
            with source.open("rb") as pdf_file:
                reader = PdfReader(pdf_file)
                page_count = len(reader.pages)
                markdown = "\n\n".join(
                    f"------Page Number: {page_number}----\n\n Content: \n"
                    f"{reader.pages[page_number - 1].extract_text() or ''}"
                    for page_number in range(1, page_count + 1)
                )
        except (PdfReadError, OSError, ValueError) as exc:
            raise HTTPException(status_code=400, detail="The stored PDF is invalid or unreadable") from exc

        converted_dir = self.upload_dir / "converted"
        converted_dir.mkdir(parents=True, exist_ok=True)
        markdown_path = converted_dir / f"{Path(file_name).stem}.md"
        markdown_path.write_text(markdown, encoding="utf-8")
        return {
            "file_name": file_name,
            "markdown_file": str(markdown_path),
            "page_count": page_count,
        }