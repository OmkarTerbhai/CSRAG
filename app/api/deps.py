from fastapi import Request;
from app.config.settings import Settings;
from app.container import AppContainer;
from app.services.document_service import DocumentService;
from app.services.ingestion_service import IngestionService;
from app.services.query_service import QueryService;

def get_settings(req: Request) -> Settings :
    return req.app.state.settings;

def get_container(req: Request) -> AppContainer :
    container = getattr(req.app.state, "container", None);
    if container is None :
        raise RuntimeError("App Container is not initialized");
    return container;

def get_query_service(req: Request) -> QueryService :
    return get_container(req).query_service;

def get_ingestion_service(req: Request) -> IngestionService :
    return get_container(req).ingestion_service;

def get_document_service(req: Request) -> DocumentService :
    return get_container(req).document_service;