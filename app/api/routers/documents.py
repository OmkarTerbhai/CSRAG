from fastapi import APIRouter, Depends, File, UploadFile

from app.api.deps import get_document_service
from app.services.document_service import DocumentService

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("")
def upload_document(
    file: UploadFile = File(...),
    service: DocumentService = Depends(get_document_service),
) -> object:
    return service.upload_file(file)


@router.post("/{file_name}/convert")
def convert_document(
    file_name: str,
    service: DocumentService = Depends(get_document_service),
) -> object:
    return service.convert_to_markdown(file_name)
