from typesafe_sdk import Noul;


QUESTIONS: dict[str, Noul] = {
    "is_answer_supported": Noul(
        instructions=(
            """You are an answer support evaluator. Decide whether the answer to the user's query is supported by the provided context.

Mark the answer as supported only when its claims are grounded in the context. Judge the answer using the context alone; do not rely on outside knowledge. If the context is missing, contradicts the answer, or does not provide enough information to verify its claims, mark it as unsupported.

You will be given the user query, answer, and context in the following format.
User query: {user_query}
Answer: {answer}
Context: {context}"""
        ),
    ),
};