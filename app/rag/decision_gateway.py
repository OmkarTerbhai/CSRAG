from app.config.settings import Settings;
from app.util.decision_client import get_typesafe_client;
from typesafe_sdk import Noul;
from app.schemas.question_doc_rel import QUESTIONS;
from app.schemas.question_sen_rel import QUESTIONS as SENTENCE_QUESTIONS;
from app.schemas.question_need_retrieval import QUESTIONS as RETRIEVAL_QUESTIONS;
from app.schemas.question_is_ans_sup import QUESTIONS as ANSWER_SUPPORT_QUESTIONS;
from app.schemas.question_is_ans_correct import QUESTIONS as ANSWER_CORRECT_QUESTIONS;

class DecisionGateway :
    def __init__(
            self,
            model: str,
            api_key: str,
            base_url: str,
            correct_threshold: float = 0.8,
            incorrect_threshold: float = 0.4):

        self.model = model;
        self.api_key = api_key;
        self.base_url = base_url;
        self.correct_threshold = correct_threshold;
        self.incorrect_threshold = incorrect_threshold;


    def _call_decision_model(self, questions: dict[str, Noul], prompt: str, noul_key: str):
        client = get_typesafe_client(
            prompt=prompt,
            api_key=self.api_key,
            base_url=self.base_url,
            model=self.model,
            questions=questions
        );
        typesafe_res = client();
        res = typesafe_res.nouls[noul_key];
        is_document_relevant = res.noul;
        confidence = round(is_document_relevant, 2);

        return confidence;

    def grade_chunks(self, query: str, documents: list[str]) -> str:
        if not query or not documents or len(documents) == 0 :
            return "";

        doc_len = len(documents);
        res: list = [];

        for doc in documents :
            prompt = f"Question: {query} \n Document: {doc}"
            score = self._call_decision_model(QUESTIONS, prompt, "is_document_relevant");
            if score >= self.correct_threshold :
                res.append(doc);

        if len(res) / doc_len <= 0.5 :
            return "incorrect";
        elif len(res) / doc_len <= 0.7 :
            return "ambiguos";
        else:
            return "correct";

    def keep_sentences(self, query: str, sentences: list[str]) -> list[str]:
        if not query or not sentences :
            return [];

        relevant_sentences: list[str] = [];

        for sentence in sentences :
            prompt = f"Query: {query}\nSentences: {sentence}";
            score = self._call_decision_model(
                SENTENCE_QUESTIONS,
                prompt,
                "is_sentence_relevant"
            );

            if score >= self.correct_threshold :
                relevant_sentences.append(sentence);

        return relevant_sentences;

    def needs_retrieval(self, user_query: str) -> bool:
        if not user_query :
            return False;

        prompt = f"Query: {user_query}";
        score = self._call_decision_model(
            RETRIEVAL_QUESTIONS,
            prompt,
            "needs_document_retrieval"
        );

        return score >= self.correct_threshold;

    def is_answer_supported(
            self, user_query: str, answer: str, context: str) -> bool:
        prompt = (
            f"User query: {user_query}\n"
            f"Answer: {answer}\n"
            f"Context: {context}"
        );
        score = self._call_decision_model(
            ANSWER_SUPPORT_QUESTIONS,
            prompt,
            "is_answer_supported"
        );

        return score >= self.correct_threshold;

    def is_answer_correct(self, query: str, answer: str) -> bool:
        prompt = f"Query: {query}\nAnswer: {answer}";
        score = self._call_decision_model(
            ANSWER_CORRECT_QUESTIONS,
            prompt,
            "is_answer_correct"
        );

        return score >= self.correct_threshold;


    @classmethod
    def from_settings(cls, settings: Settings) -> "DecisionGateway" :
        return cls(
            settings.decision_model,
            settings.openrouter_api_key,
            settings.base_url
        )