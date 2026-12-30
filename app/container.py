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
from app.services.document_service import DocumentService;
from app.services.impl.document_svc_impl import DocumentServiceImpl;
from app.services.ingestion_service import IngestionService;
from app.services.impl.ingestion_svc_impl import IngestionServiceImpl;
from app.services.impl.query_svc_impl import QueryServiceImpl;
from app.services.query_service import QueryService;

@dataclass
class AppContainer :
    """
    Process wide dependencies built once during app startup
    """
    settings: Settings;
    vectors: VectorRepository;
    chunker: SectionChunker;
    decision: DecisionGateway;
    generation: GenerationGateway;
    web_search: TavilyWebSearch;
    graph: CompiledStateGraph;
    query_service: QueryService;
    ingestion_service: IngestionService;
    document_service: DocumentService;

    def close(self) -> None :
        self.database.close();

def build_container(settings: Settings) -> AppContainer :
    """
    Open database and compile the CSRAG graph from settings class
    """
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True);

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

    query_service = QueryServiceImpl(graph);
    ingestion_service = IngestionServiceImpl(
        vectors,
        settings.upload_dir,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    );
    document_service = DocumentServiceImpl(settings.upload_dir);

    return AppContainer(
        settings=settings,
        vectors=vectors,
        chunker=chunker,
        decision=decisions,
        generation=generation,
        web_search=web_search,
        graph=graph,
        query_service=query_service,
        ingestion_service=ingestion_service,
        document_service=document_service,
    );
