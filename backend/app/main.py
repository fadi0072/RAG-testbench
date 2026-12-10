from fastapi import FastAPI

from app.api.v1 import knowledge_bases, query


def create_app() -> FastAPI:
    app = FastAPI(title="RAG Testbench", version="0.1.0")
    app.include_router(knowledge_bases.router, prefix="/v1")
    app.include_router(query.router, prefix="/v1")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
