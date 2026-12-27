from typesafe_sdk import Noul;

QUESTIONS = {
    "is_document_relevant": Noul(
        instructions=(
            """You are a document retrieval evaluator that's responsible for checking the relevancy of a retrieved document to the user's question. \\n 
    If the document contains keyword(s) or semantic meaning related to the question, grade it as relevant. \\n
    You will be given the question and the document in the following format.
    Question: {question}
    Document: {document}"""
        ),
    ),
};