from pydantic import BaseModel, Field, ConfigDict;
from app.schemas.retrieval import RetrievedChunk;

class GraphState(BaseModel) :
    model_config = ConfigDict(frozen=True);

    query: str;
    rewritten_query: str = "";
    seen_queries: list[str] = Field(default_factory=list);
    loop_count: int = 0;
    max_loops: int = 3;
    distilled_context: str = "";
    documents: list[RetrievedChunk] = Field(default_factory=list);
    verdict: str = "";
    answer: str = "";
    abstained: bool = False;
    is_ans_supported: bool = False;
    utility_sufficient: bool = False;
    subqueries: list[str] = Field(default_factory=list);
    unsupported_claims: list[str] = Field(default_factory=list);
    needs_retrieval: bool = False;
    supported: bool = False;
