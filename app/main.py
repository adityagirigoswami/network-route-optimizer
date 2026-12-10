"""FastAPI application entrypoint.

Builds the ASGI app, registers routers.
"""

from fastapi import FastAPI

from app.core.error_handlers import register_error_handlers
from app.routers import edges, nodes, routes

app = FastAPI(
    title="Network Route Optimizer",
    description=(
        "Model a network as a directed, latency-weighted graph and "
        "compute minimum-latency routes between nodes."
    ),
    version="0.1.0",
)

register_error_handlers(app)


@app.get("/health", tags=["meta"])
def health() -> dict[str, str]:
    """Liveness probe."""
    return {"status": "ok"}


app.include_router(nodes.router)
app.include_router(edges.router)
app.include_router(routes.router)
