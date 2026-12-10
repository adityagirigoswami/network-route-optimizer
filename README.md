# Network Route Optimizer

REST API that models a network as a directed, latency-weighted graph and
computes minimum-latency routes between nodes using Dijkstra's algorithm.

## Stack

Python 3.13, FastAPI, SQLAlchemy 2.x, PostgreSQL 18 (Docker), Alembic,
Pydantic, uv, Ruff.

## Setup

```bash
cp .env.example .env
docker compose up -d
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

Interactive docs at http://127.0.0.1:8000/docs

## Project structure

```
app/
  main.py      ASGI app, router registration
  core/        settings, domain exceptions, error handlers
  database/    declarative base, engine, session dependency
  models/      SQLAlchemy ORM models
  schemas/     Pydantic request and response schemas
  routers/     HTTP endpoints
  services/    business logic and the Dijkstra implementation
alembic/
  versions/    migration scripts
compose.yaml   PostgreSQL service
```

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| POST | /nodes | create a node |
| GET | /nodes | list live nodes |
| DELETE | /nodes/{id} | soft-delete a node and its edges |
| POST | /edges | create a directed edge |
| GET | /edges | list live edges |
| DELETE | /edges/{id} | soft-delete an edge |
| POST | /routes/shortest | compute the minimum-latency route |
| GET | /routes/history | list recorded route queries |
| GET | /health | liveness probe |
