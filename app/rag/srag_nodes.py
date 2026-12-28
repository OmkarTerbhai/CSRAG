from app.rag.decision_gateway import DecisionGateway;
from app.rag.generation_gateway import GenerationGateway;
from app.rag.state import GraphState;

class SragNodes :
    """SRAG Nodes, viz:-
    retrieval gate, support gate, is answer in docs, is ans correct"""

    def __init__(
            self,
            decisions: DecisionGateway,
            generation: GenerationGateway
    ) -> None :

        self._decisions = decisions;
        self._generation = generation;


    def decision_retrieval(self, state: GraphState) -> GraphState :
        """SRAG Gate: Decide whether retrieval is necessary or not"""

        query = state.query;
        res = self._decisions.needs_retrieval(query);

        return state.model_copy(
          update={
              "needs_retrieval": res
          }
        );

    def direct_generate(self, state: GraphState) -> GraphState :
        """SRAG Gate: Generate directly without retrieval"""
        query = state.query;

        res_ans = self._generation.generate_direct(query);

        return state.model_copy(
          update={
              "answer": res_ans.answer,
              "abstained": res_ans.abstained
          }
        );

    def generate_grounded_ans(self, state: GraphState) -> GraphState :
        """Self RAG: Generate answer strictly bounded to retrieved documents"""

        query = state.query;
        documents: str = self._context_from_state(state);

        grounded_ans = self._generation.generate_grounded(query, documents);

        return state.model_copy(
            update={
                "answer": grounded_ans.answer,
                "abstained": grounded_ans.abstained
            }
        );

    def support_check(self, state: GraphState) -> GraphState :
        """Self RAG: Check if generated answer is supported by retrieved
        documents"""

        query = state.query;
        answer = state.answer;
        context = self._context_from_state(state);

        support_res = self._decisions.is_answer_supported(query, answer, context);

        return state.model_copy(
            update={
                "is_ans_supported": support_res
            }
        );

    def utility_check(self, state: GraphState) -> GraphState :
        """SRAG Gate: Check if generated answer answers the query,
        without referring the retrieved documents"""

        query = state.query;
        ans = state.answer;

        res = self._decisions.is_answer_correct(query, ans);

        return state.model_copy(
            update={
                "utility_sufficient": res
            }
        );

    def rewrite_and_retry(self, state: GraphState) -> GraphState :
        """SRAG Gate: Rewrite query and count the retry"""

        query = state.query;
        answer = state.answer;
        context = self._context_from_state(state);

        res = self._generation.rewrite_query(query, answer, context);

        seen_queries = list(state.seen_queries);
        if query and query not in seen_queries :
            seen_queries.append(query);

        return state.model_copy(
            update={
                "rewritten_query": res.rewritten_query,
                "seen_queries": seen_queries,
                "loop_count": state.loop_count + 1,
                "subqueries": res.subqueries,
                "unsupported_claims": res.unsupported_claims
            }
        );


    def _context_from_state(self, state: GraphState) -> str :

        distilled = state.distilled_context.strip();
        if distilled :
            return distilled;

        return "\n\n".join(
            doc.content.strip()
            for doc in state.documents
            if doc.content.strip()
        );

    def _find_active_query(self, state: GraphState) -> str :
        """SRAG Util: Return rewritten query if present otherwise original query"""
        rewritten_query = (state.rewritten_query or "").strip();
        if rewritten_query :
            return rewritten_query;
        else :
            return state.query.strip();





