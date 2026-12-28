from typesafe_sdk import Noul;


QUESTIONS: dict[str, Noul] = {
    "is_sentence_relevant": Noul(
        instructions=(
            """You are a sentence retrieval evaluator responsible for judging whether a sentence is relevant to the user's query.
Given a query and a list of sentences, decide whether each sentence contains keyword(s) or semantic meaning related to the query.
Grade only the sentences that are relevant.

You will be given the query and sentences in the following format.
Query: {query}
Sentences: {sentences}"""
        ),
    ),
};