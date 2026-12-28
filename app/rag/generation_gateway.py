from typing import Any
from langchain_openrouter import ChatOpenRouter;
from app.schemas.generation import GeneratedAnswer, QueryRewrite;
from app.config.settings import Settings;

_GROUNDED_PROMPT = """Answer the query using only the provided context.
If the context is missing the facts needed to answer, set abstained to true and keep the answer short.
Do not use outside knowledge.

Query:
{query}

Context:
{context}
"""

_DIRECT_PROMPT = """Answer the query directly.
If you cannot answer it, set abstained to true and keep the answer short.

Query:
{query}
"""

_REWRITE_PROMPT = """The previous answer was not fully supported.
List the unsupported claims, rewrite the query so retrieval can find the missing facts, and add focused subqueries when useful.
If nothing needs rewriting, return the original query.

Query:
{query}

Answer:
{answer}

Context:
{context}
"""

class StructuredLLM :
    def invoke(self,input: str) -> Any: ...

class GenerationGateway :
    """To generate grounded answers"""

    def __init__(
            self,
            answer_llm: StructuredLLM,
            rewrite_llm: StructuredLLM
    ):
        self._answer_llm = answer_llm;
        self._rewrite_llm = rewrite_llm;

    def generate_grounded(self, query: str, context: str) -> GeneratedAnswer :

        return self.answer(self._answer_llm,
                           _GROUNDED_PROMPT.format(query=query, context=context));

    def generate_direct(self, query: str) -> GeneratedAnswer :
        """Query needs no retrieval, generate from parametric memory"""

        return self.answer(self._answer_llm, prompt=_DIRECT_PROMPT.format(query=query));


    def rewrite_query(self, query: str, answer: str, context: str) -> QueryRewrite :

        try :
            result = self._rewrite_llm.invoke(
                _REWRITE_PROMPT.format(query, answer, context)
            );
            parsed = self._as_rewrite(result);
        except Exception:
            parsed = None;

        if parsed is None or not parsed.rewritten_query.strip() :
            return QueryRewrite(unsupported_claims=[], rewritten_query=query, subqueries=[]);

        return parsed;


    def answer(self, llm: StructuredLLM, prompt: str) -> GeneratedAnswer :

        try :
            response = llm.invoke(prompt);
            parsed = self._as_answer(response);
        except Exception :
            parsed = None;

        if parsed is None :
            return GeneratedAnswer(answer="", abstained=True);
        if not parsed.answer.strip() :
            return GeneratedAnswer(answer=parsed.answer, abstained=True);

        return parsed;


    def _as_answer(self, result: Any) -> GeneratedAnswer | None:
        if isinstance(result, GeneratedAnswer):
            return result
        if isinstance(result, dict):
            return GeneratedAnswer.model_validate(result)
        return None

    def _as_rewrite(self, result: Any) -> QueryRewrite | None:
        if isinstance(result, QueryRewrite):
            return result
        if isinstance(result, dict):
            return QueryRewrite.model_validate(result)
        return None

    @classmethod
    def from_settings(cls, settings: Settings) -> "GenerationGateway" :
        return cls(
            answer_llm=ChatOpenRouter(
                model=settings.generator_model,
                api_key=settings.openrouter_api_key
            ).with_structured_output(GeneratedAnswer),

            rewrite_llm=ChatOpenRouter(
                model=settings.query_rewrite_model,
                api_key=settings.openrouter_api_key
            ).with_structured_output(QueryRewrite)
        );