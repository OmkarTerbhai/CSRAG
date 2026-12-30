from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.api.deps import get_ingestion_service
from app.services.ingestion_service import IngestionService

router = APIRouter(prefix="/ingestion", tags=["ingestion"])


class IngestionRequest(BaseModel):
    markdown_file_name: str = Field(min_length=1)


@router.post("")
def ingest_documents(
    request: IngestionRequest,
    service: IngestionService = Depends(get_ingestion_service),
) -> object:
    return service.ingest_documents(request.markdown_file_name)
