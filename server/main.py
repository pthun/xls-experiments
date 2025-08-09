import logging
import time
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.routes.hello import router as hello_router
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.types import ASGIApp


logger = logging.getLogger("server.request")


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp) -> None:
        super().__init__(app)

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        start = time.perf_counter()
        path = request.url.path
        query = request.url.query
        client = request.client.host if request.client else "-"
        try:
            response: Response = await call_next(request)
            status_code: int = response.status_code
        except Exception:
            status_code = 500
            duration_ms = (time.perf_counter() - start) * 1000
            msg = (
                f"{request.method} {path}{('?' + query) if query else ''} -> {status_code} "
                f"in {duration_ms:.1f}ms from {client}"
            )
            logger.exception(msg[:500])
            raise
        else:
            duration_ms = (time.perf_counter() - start) * 1000
            msg = (
                f"{request.method} {path}{('?' + query) if query else ''} -> {status_code} "
                f"in {duration_ms:.1f}ms from {client}"
            )
            logger.info(msg[:500])
            return response


def create_app() -> FastAPI:
    app = FastAPI(title="Server Scaffold", version="0.1.0")
    # Allow browser clients to call the API during development
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RequestLoggingMiddleware)
    app.include_router(hello_router)
    return app


app = create_app()


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

