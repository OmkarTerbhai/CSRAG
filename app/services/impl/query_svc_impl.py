from fastapi import HTTPException
from langgraph.graph.state import CompiledStateGraph

from app.rag.csrag_graph import invoke_csrag_graph
from app.rag.state import GraphState
from app.services.query_service import QueryService


class QueryServiceImpl(QueryService):
    def __init__(self, compiled_graph: CompiledStateGraph) -> None:
        if compiled_graph is None:
            raise ValueError("A compiled CSRAG graph is required")
        super().__init__(compiled_graph)

    def accept_query(self, query: str) -> GraphState:
        if not isinstance(query, str) or not query.strip():
            raise HTTPException(status_code=422, detail="Query must not be empty")

        return invoke_csrag_graph(self._compiled_graph, query)