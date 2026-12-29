from abc import ABC, abstractmethod;
from langgraph.graph.state import CompiledStateGraph;

class QueryService(ABC) :
    """
    This interface specifies methods to take in user query based on the ingested documents
    and invoke the compiled CSRAG graph and get the output in the form of the state object.
    """

    def __init__(
            self,
            compiled_graph: CompiledStateGraph
    ):
        self._compiled_graph = compiled_graph;


    @abstractmethod
    def accept_query(self, query: str) -> object:
        """
        This method should take user's query and `_compiled_graph` pass it to
        `_compiled_graph.invoke_csrag_graph` method. Graph should be executed,
        and it will return `app.rag.state.StateGraph`.
        """