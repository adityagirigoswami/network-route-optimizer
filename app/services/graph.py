"""Shortest-path computation."""

import heapq
from collections.abc import Mapping, Sequence

#: node id -> list of (neighbour id, latency) pairs
Adjacency = Mapping[int, Sequence[tuple[int, float]]]


def shortest_path(
    adjacency: Adjacency, source: int, destination: int
) -> tuple[float, list[int]] | None:
    """Return (total latency, path of node ids), or None if unreachable."""
    if source == destination:
        return 0.0, [source]

    distances: dict[int, float] = {source: 0.0}
    previous: dict[int, int] = {}
    visited: set[int] = set()
    heap: list[tuple[float, int]] = [(0.0, source)]

    while heap:
        current_distance, current = heapq.heappop(heap)

        if current in visited:
            continue
        visited.add(current)

        if current == destination:
            return current_distance, _rebuild_path(previous, source, destination)

        for neighbour, latency in adjacency.get(current, ()):
            if neighbour in visited:
                continue
            candidate = current_distance + latency
            if candidate < distances.get(neighbour, float("inf")):
                distances[neighbour] = candidate
                previous[neighbour] = current
                heapq.heappush(heap, (candidate, neighbour))

    return None


def _rebuild_path(previous: Mapping[int, int], source: int, destination: int) -> list[int]:
    """Walk predecessor links backwards from destination to source."""
    path = [destination]
    while path[-1] != source:
        path.append(previous[path[-1]])
    path.reverse()
    return path
