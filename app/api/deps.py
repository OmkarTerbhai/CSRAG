from fastapi import Request;
from app.config.settings import Settings;
from app.container import AppContainer;

def get_settings(req: Request) -> Settings :
    return req.app.state.settings;

def get_container(req: Request) -> AppContainer | None :
    container = getattr(req.app.state, "container", None);
    if container is None :
        raise RuntimeError("App Container is not initialized");
    return container;