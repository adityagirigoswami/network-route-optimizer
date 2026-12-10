"""Model registry.
Importing every model here ensures they are registered on Base.metadata
before Alembic inspects it.
"""

from app.models.edge import Edge
from app.models.node import Node
from app.models.route_history import RouteHistory

__all__ = ["Edge", "Node", "RouteHistory"]