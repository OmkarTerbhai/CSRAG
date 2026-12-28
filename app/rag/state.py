from pydantic import BaseModel, Field, ConfigDict;
from app.schemas.retrieval import RetrievedChunk;

class GraphState(BaseModel) :
    model_config = ConfigDict(frozen=True);

    query: str;
    rewritten_query: str;
    seen_queries: list[str];
    loop_count: int = 0;
    max_loops: int = 3;
    distilled_context: str = "";
    documents: list[RetrievedChunk] = Field(default_factory=list);
    verdict: str = "";

