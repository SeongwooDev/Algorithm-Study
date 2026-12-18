"""다익스트라 알고리즘으로 우리나라 도시 사이의 최단 경로를 찾는다."""

from collections.abc import Iterable
from heapq import heappop, heappush
from math import inf
from random import Random


Edge = tuple[str, str, float]
Adjacency = dict[str, list[tuple[str, float]]]

SEED = 20260912

# 07번 노트북의 도로망 (도시 11곳, 양방향 도로 16개, 거리 km는 근사값)
ROADS: list[Edge] = [
    ("서울", "인천", 40), ("서울", "춘천", 85), ("서울", "대전", 150), ("서울", "원주", 110),
    ("인천", "대전", 160), ("원주", "강릉", 100), ("원주", "대전", 120), ("춘천", "강릉", 140),
    ("대전", "대구", 130), ("대전", "광주", 170), ("대구", "부산", 90), ("대구", "울산", 95),
    ("광주", "부산", 240), ("광주", "목포", 70), ("부산", "울산", 45), ("강릉", "대구", 230),
]


def build_adjacency(edges: Iterable[Edge]) -> Adjacency:
    """양방향 간선 목록을 인접 리스트로 바꾼다. 음수 가중치는 허용하지 않는다."""
    adjacency: Adjacency = {}
    for u, v, weight in edges:
        if weight < 0:
            raise ValueError(f"다익스트라는 음수 가중치를 다룰 수 없음: {u}-{v} {weight}")
        adjacency.setdefault(u, []).append((v, weight))
        adjacency.setdefault(v, []).append((u, weight))
    return adjacency


def dijkstra(adjacency: Adjacency, start: str) -> tuple[dict[str, float], dict[str, str | None]]:
    """start에서 모든 정점까지의 최단 거리와 직전 정점을 반환한다.

    도달할 수 없는 정점의 거리는 inf, 직전 정점은 None이다.
    """
    if start not in adjacency:
        raise ValueError(f"출발 정점 {start!r}가 그래프에 없음")

    distance = {v: inf for v in adjacency}
    previous: dict[str, str | None] = {v: None for v in adjacency}
    distance[start] = 0
    heap: list[tuple[float, str]] = [(0, start)]
    while heap:
        current, u = heappop(heap)
        if current > distance[u]:
            # 더 짧은 거리로 이미 확정된 정점의 낡은 항목이다.
            continue
        for v, weight in adjacency[u]:
            candidate = current + weight
            if candidate < distance[v]:
                distance[v] = candidate
                previous[v] = u
                heappush(heap, (candidate, v))
    return distance, previous


def path_to(previous: dict[str, str | None], start: str, end: str) -> list[str] | None:
    """직전 정점을 거꾸로 따라가 start에서 end까지의 경로를 복원한다."""
    path = [end]
    while path[-1] != start:
        before = previous[path[-1]]
        if before is None:
            return None
        path.append(before)
    return path[::-1]


def bellman_ford(edges: Iterable[Edge], vertices: Iterable[str], start: str) -> dict[str, float]:
    """검증용: 벨만-포드 알고리즘으로 최단 거리를 구한다."""
    distance = {v: inf for v in vertices}
    distance[start] = 0
    edge_list = list(edges)
    for _ in range(len(distance) - 1):
        changed = False
        for u, v, weight in edge_list:
            for a, b in ((u, v), (v, u)):
                if distance[a] + weight < distance[b]:
                    distance[b] = distance[a] + weight
                    changed = True
        if not changed:
            break
    return distance


def random_graph(rng: Random, n: int) -> list[Edge]:
    """연결되지 않을 수도 있는 무작위 양방향 그래프의 간선을 만든다."""
    edges: list[Edge] = []
    for _ in range(rng.randint(0, n * 2)):
        i, j = rng.sample(range(n), 2)
        edges.append((f"v{i}", f"v{j}", rng.randint(1, 100)))
    return edges


def main() -> None:
    adjacency = build_adjacency(ROADS)
    start = "서울"
    distance, previous = dijkstra(adjacency, start)
    print(f"[{start}]에서 각 도시까지 최단 거리")
    for city in sorted(adjacency):
        if city == start:
            continue
        route = path_to(previous, start, city)
        print(f"  {city} : {distance[city]:>4} km  {' → '.join(route)}")

    # 모든 출발 도시에서 벨만-포드와 대조한다.
    for city in adjacency:
        if dijkstra(adjacency, city)[0] != bellman_ford(ROADS, adjacency, city):
            raise AssertionError(f"출발 도시 {city}의 최단 거리가 벨만-포드 결과와 다름")

    rng = Random(SEED)
    for _ in range(200):
        n = rng.randint(2, 25)
        edges = random_graph(rng, n)
        graph = build_adjacency(edges)
        for i in range(n):
            graph.setdefault(f"v{i}", [])  # 간선이 없는 정점도 포함한다.
        result, prev = dijkstra(graph, "v0")
        if result != bellman_ford(edges, graph, "v0"):
            raise AssertionError(f"정점 {n}개 그래프의 최단 거리가 벨만-포드 결과와 다름")
        for v, d in result.items():
            route = path_to(prev, "v0", v)
            if (route is None) != (d == inf):
                raise AssertionError("도달 여부와 경로 복원 결과가 다름")
    print("모든 출발 도시와 무작위 그래프 200개에서 벨만-포드와 일치")


if __name__ == "__main__":
    main()
