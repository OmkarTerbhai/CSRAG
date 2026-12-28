from typesafe_sdk import Noul;


QUESTIONS: dict[str, Noul] = {
    "needs_document_retrieval": Noul(
        instructions=(
            """You decide whether a user's query requires document retrieval or can be answered from an LLM's parametric memory.

Grade the query as needing document retrieval when the answer depends on:
- Recent, time-sensitive, or rapidly changing information
- Specific documents, private data, user-provided context, or organizational knowledge
- Precise citations or factual sources
- Information that is unlikely to be reliably known from general training knowledge

Grade the query as answerable from parametric memory when it asks for general knowledge, explanations, concepts, or reasoning that does not require external or up-to-date information.

You will be given the query in the following format.
Query: {query}"""
        ),
    ),
};