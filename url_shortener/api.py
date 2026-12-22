from datetime import datetime
from importlib.metadata import version
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from pydantic import BaseModel

from url_shortener.database import SQLiteStorage
from url_shortener.logging_config import configure_logging
from url_shortener.models import Link
from url_shortener.services import (
    AliasTakenError,
    LinkService,
    LinkUnavailableError,
)


class LinkCreate(BaseModel):
    """Input data for creating a short link."""

    url: str
    alias: str | None = None
    expires_at: datetime | None = None


def create_app(db: Path = Path("lyndon.db")) -> FastAPI:
    """Create and configure the Lyndon HTTP API."""
    app = FastAPI(
        title="Lyndon",
        description="A URL shortener based on combinatorics on words.",
        version=version("url-shortener"),
    )

    configure_logging()

    storage = SQLiteStorage(db)
    storage.initialize()
    service = LinkService(storage)

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    def home() -> str:
        """Serve the web interface."""
        return Path(__file__).with_name("index.html").read_text(encoding="utf-8")

    @app.exception_handler(ValueError)
    def invalid_input(request: Request, error: ValueError) -> JSONResponse:
        status = 409 if isinstance(error, AliasTakenError) else 400
        return JSONResponse({"detail": str(error)}, status_code=status)

    @app.exception_handler(LookupError)
    def missing(request: Request, error: LookupError) -> JSONResponse:
        return JSONResponse({"detail": str(error)}, status_code=404)

    @app.exception_handler(LinkUnavailableError)
    def unavailable(request: Request, error: LinkUnavailableError) -> JSONResponse:
        return JSONResponse({"detail": str(error)}, status_code=410)

    @app.post("/links", status_code=201)
    def create_link(data: LinkCreate) -> Link:
        return service.create_link(data.url, data.alias, data.expires_at)

    @app.get("/links")
    def list_links() -> list[Link]:
        return service.list_links()

    @app.get("/links/{code}")
    def get_link(code: str) -> Link:
        return service.get_link(code)

    @app.patch("/links/{code}/disable", status_code=204)
    def disable_link(code: str) -> None:
        service.disable_link(code)

    @app.get("/links/{code}/stats")
    def get_stats(code: str) -> dict[str, int]:
        return service.get_stats(code)

    @app.get("/s/{code}", status_code=302, response_class=RedirectResponse)
    def redirect(code: str) -> RedirectResponse:
        return RedirectResponse(service.resolve(code), status_code=302)

    return app
