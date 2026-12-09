"""FastAPI application entrypoint.
Builds the ASGI app and registers routers.
"""

from fastapi import FastAPI

app = FastAPI(
    title="Network Route Optimizer",
    description=(
        "Model a network as a directed, latency-weighted graph and "
        "compute minimum-latency routes between nodes."
    ),
    version="0.1.0",
)


@app.get("/health", tags=["meta"])
def health() -> dict[str, str]:
    """Liveness probe."""
    return {"status": "ok"}

