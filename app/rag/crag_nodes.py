from chonkie import SentenceChunker;
from langchain_core.documents import Document;
from app.rag.decision_gateway import DecisionGateway;
from app.rag.web_search import TavilyWebSearch;
from app.rag.state import GraphState;
from app.schemas.retrieval import RetrievedChunk;


_SENTENCE_CHUNKER = SentenceChunker(
    tokenizer="character",
    chunk_size=1,
    chunk_overlap=0,
    min_sentences_per_chunk=1,
    min_characters_per_sentence=1
);

class ChunkRetriever :
    def search(
            self,
            query: str,
            k: int | None = None
    ) -> list[Document]: ...


class CragNodes :

    def __init__(
            self,
            retriever: ChunkRetriever,
            decisions: DecisionGateway,
            web_search: TavilyWebSearch | None = None
    ) -> None :
        self._retriever = retriever;
        self._decisions = decisions;
        self._web_search = web_search;

    def fetch_candidates(self, state: GraphState) -> GraphState:
        """Fetch relevant documents from the local vector store"""
        query = state["query"];
        documents = [self._from_document(doc)
                     for doc in self._retriever.search(query)];

        return state.model_copy(
            update={
                "documents": documents,
                "distilled_context": ""
        });

    def grade_chunks(self, state: GraphState):

        query = state["query"];
        passages = [doc.content for doc in state["documents"]];
        verdict = self._decisions.grade_chunks(query, passages);
        documents = [] if verdict == "incorrect" else list(state.documents);

        return state.model_copy(
            update={
                "verdict": verdict,
                "documents": documents
            }
        );

    def expand_with_web_search(self, state: GraphState) -> GraphState :
        """Documents are not correct/sufficient"""
        if self._web_search is None :
            return state;

        query = state.query;

        try :
            web_docs = self._web_search.search(query);
        except Exception :
            return state;

        return state.model_copy(
          update={
              "documents": [*state.documents, *web_docs]
          }
        );

    def distill_context(self, state: GraphState) -> GraphState :
        """CRAG enhance: Correct docs but lets keep even more correct sentences"""

        sentences = self._split_sentences(state.documents);
        if not sentences :
            return state.model_copy(update={"distilled_context": ""});

        query = state.query;
        kept = self._decisions.keep_sentences(query, sentences);

        return state.model_copy(
          update={
              "distilled_context": " ".join(kept)
          }
        );

    def _from_document(self, document: Document) -> RetrievedChunk:
        return RetrievedChunk(
            content=document.page_content,
            source=str(document.metadata.get("source", "")),
            section_title=str(document.metadata.get("section_title", "")),
            origin="local"
        );

    def _split_sentences(self, documents: list[RetrievedChunk]) -> list[str] :

        sentences = list[str] = [];

        for doc in documents :
            for sentence in _SENTENCE_CHUNKER.chunk(doc.content) :
                txt = sentence.text.strip();
                if txt :
                    sentences.append(txt);

        return sentences;