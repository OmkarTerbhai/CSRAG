from typesafe_sdk import Noul;


QUESTIONS: dict[str, Noul] = {
    "is_answer_correct": Noul(
        instructions=(
            """You are an answer evaluator. Decide whether the answer correctly answers the user's query.

Mark the answer as correct when it directly and accurately addresses what the query asks. Mark it as incorrect if it is inaccurate, incomplete in a way that fails to answer the query, or off-topic.

You will be given the query and answer in the following format.
Query: {query}
Answer: {answer}"""
        ),
    ),
};