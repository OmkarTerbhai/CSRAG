from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.api.deps import get_query_service
from app.rag.state import GraphState
from app.services.query_service import QueryService

router = APIRouter(prefix="/query", tags=["query"])


class QueryRequest(BaseModel):
    query: str = Field(min_length=1)


@router.post("", response_model=GraphState)
def accept_query(
    request: QueryRequest,
    service: QueryService = Depends(get_query_service),
) -> GraphState:
    return service.accept_query(request.query)
