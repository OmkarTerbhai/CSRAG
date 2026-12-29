from dataclasses import dataclass;
from app.config.settings import Settings;
from app.db.session import Database, open_database;
from app.repositories.document_repository import DocumentRepository;
from app.repositories.vector_repository import VectorRepository;
from app.parsing.section_chunker import SectionChunker;
from app.rag.decision_gateway import DecisionGateway;
from app.rag.generation_gateway import GenerationGateway;
from app.rag.web_search import TavilyWebSearch;
from langgraph.graph.state import CompiledStateGraph;
from pathlib import Path;
from app.rag.csrag_graph import compile_csrag_graph;
from app.rag.crag_nodes import CragNodes;
from app.rag.srag_nodes import SragNodes;

@dataclass
class AppContainer :
    """
    Process wide dependencies built once during app startup
    """
    settings: Settings;
    database: Database;
    documents: DocumentRepository;
    vectors: VectorRepository;
    chunker: SectionChunker;
    decision: DecisionGateway;
    generation: GenerationGateway;
    web_search: TavilyWebSearch;
    graph: CompiledStateGraph;

    def close(self) -> None :
        self.database.close();

def build_container(settings: Settings) -> AppContainer :
    """
    Open database and compile the CSRAG graph from settings class
    """
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True);

    database = open_database(settings.database_url);
    documents = DocumentRepository(database.sessions);
    vectors = VectorRepository.from_settings(settings);
    chunker = SectionChunker.from_settings(settings);
    decisions = DecisionGateway.from_settings(settings);
    generation = GenerationGateway.from_settings(settings);
    web_search = TavilyWebSearch.from_settings(settings);

    graph = compile_csrag_graph(
        CragNodes(
            retriever=vectors,
            decisions=decisions,
            web_search=web_search
        ),
        SragNodes(
            decisions=decisions,
            generation=generation
        )
    );

    return AppContainer(
        settings=settings,
        database=database,
        documents=documents,
        vectors=vectors,
        chunker=chunker,
        decision=decisions,
        generation=generation,
        web_search=web_search,
        graph=graph
    );
