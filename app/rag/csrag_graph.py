from app.rag.crag_nodes import CragNodes;
from app.rag.srag_nodes import SragNodes;
from app.rag.state import GraphState;
from collections.abc import Callable;
from langgraph.graph import START, END, StateGraph;
from langgraph.graph.state import CompiledStateGraph;
from app.rag.routing import (
    route_after_grade,
    route_after_retrieval,
    route_after_rewrite,
    route_after_support,
    route_after_utility,
)

NodeFn = Callable[[GraphState], GraphState];
_MAX_LOOPS = 3;

def expand_with_web_node(crag_nodes: CragNodes) -> NodeFn :
    """Call CRAG web search and count retry"""

    def _expand_with_web(state: GraphState) -> GraphState :
        expanded_state = crag_nodes.expand_with_web_search(state);
        if expanded_state.utility_sufficient is False :
            return expanded_state.model_copy(
                update={
                    "loop_count": expanded_state.loop_count + 1
                }
            );
        return expanded_state;

    return _expand_with_web;

def create_csrag_nodes(crag_nodes: CragNodes, srag_nodes: SragNodes) -> dict[str, NodeFn] :
    """
    Map CSRAG graph nodes names(str) to node callable functions
    """

    return {
        "decision_retrieval": srag_nodes.decision_retrieval,
        "direct_generate": srag_nodes.direct_generate,
        "fetch_candidates": crag_nodes.fetch_candidates,
        "grade_chunks": crag_nodes.grade_chunks,
        "distill_context": crag_nodes.distill_context,
        "expand_with_web": expand_with_web_node(crag_nodes),
        "generate_grounded_ans": srag_nodes.generate_grounded_ans,
        "support_check": srag_nodes.support_check,
        "check_utility": srag_nodes.utility_check,
        "rewrite_and_retry": srag_nodes.rewrite_and_retry
    };

def add_csrag_edges(graph: StateGraph) -> None :
    """
    Add straight non-conditional edges to the graph
    """
    graph.add_edge(START, "decision_retrieval");
    graph.add_edge("fetch_candidates", "grade_chunks");
    graph.add_edge("expand_with_web", "distill_context");
    graph.add_edge("distill_context", "generate_grounded_ans");
    graph.add_edge("generate_grounded_ans", "support_check");
    graph.add_edge("direct_generate", "check_utility");

def add_csrag_routing(graph: StateGraph) -> None :
    """
    Add CSRAG conditional edges using routing helpers
    """
    graph.add_conditional_edges(
        "decision_retrieval",
        route_after_retrieval,
        {
            "fetch_candidates": "fetch_candidates",
            "direct_generate": "direct_generate"
        }
    );

    graph.add_conditional_edges(
        "grade_chunks",
        route_after_grade,
        {
            "distill_context": "distill_context",
            "expand_with_web": "expand_with_web"
        }
    );

    graph.add_conditional_edges(
        "support_check",
        route_after_support,
        {
            "check_utility": "check_utility",
            "rewrite_and_retry": "rewrite_and_retry"
        }
    );

    graph.add_conditional_edges(
        "rewrite_and_retry",
        route_after_rewrite,
        {
            "fetch_candidates": "fetch_candidates",
            "check_utility": "check_utility"
        }
    );

    graph.add_conditional_edges(
        "check_utility",
        route_after_utility,
        {
            "end": END,
            "expand_with_web": "expand_with_web"
        }
    );

def compile_csrag_graph(
        crag_nodes: CragNodes,
        srag_nodes: SragNodes
) -> CompiledStateGraph :
    """
    Build and compile the graph by combining the flow of
    CRAG and SRAG as a hybrid flow
    """
    graph = StateGraph(GraphState);
    for name, node in create_csrag_nodes(crag_nodes, srag_nodes).items() :
        graph.add_node(name, node);

    add_csrag_edges(graph);
    add_csrag_routing(graph);

    return graph.compile();

def invoke_csrag_graph(graph: CompiledStateGraph, query: str) -> GraphState :
    res = graph.invoke({"query": query, "max_loops": _MAX_LOOPS});
    return GraphState.model_validate(res);