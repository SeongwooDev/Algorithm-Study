"""프림 알고리즘으로 가중치 그래프의 최소 신장 트리(MST)를 찾는다."""

from collections.abc import Iterable, Sequence
from heapq import heappop, heappush
from random import Random


Edge = tuple[str, str, float]
Adjacency = dict[str, list[tuple[float, str]]]

SEED = 20260912

# 06번 노트북의 예제 그래프 (정점 A~G, 무향 간선 10개)
EXAMPLE_EDGES: list[Edge] = [
    ("A", "B", 29), ("A", "F", 10), ("B", "C", 16), ("B", "G", 15), ("C", "D", 12),
    ("C", "G", 18), ("D", "E", 22), ("E", "F", 27), ("E", "G", 25), ("F", "G", 32),
]


def build_adjacency(edges: Iterable[Edge]) -> Adjacency:
    """무향 간선 목록을 인접 리스트로 바꾼다."""
    adjacency: Adjacency = {}
    for u, v, weight in edges:
        adjacency.setdefault(u, []).append((weight, v))
        adjacency.setdefault(v, []).append((weight, u))
    return adjacency


def prim(adjacency: Adjacency, start: str, verbose: bool = False) -> list[Edge]:
    """트리에 닿는 가장 가벼운 간선을 하나씩 더해 MST 간선을 반환한다.

    그래프가 연결되어 있지 않으면 ValueError를 던진다.
    """
    if start not in adjacency:
        raise ValueError(f"시작 정점 {start!r}가 그래프에 없음")

    visited = {start}
    tree: list[Edge] = []
    heap: list[tuple[float, str, str]] = []
    for weight, v in adjacency[start]:
        heappush(heap, (weight, start, v))

    while heap and len(visited) < len(adjacency):
        weight, u, v = heappop(heap)
        if v in visited:
            # 양 끝이 모두 트리에 있으면 사이클이 생기므로 버린다.
            continue
        visited.add(v)
        tree.append((u, v, weight))
        if verbose:
            print(f"  간선 추가 ({u}-{v}, 가중치 {weight})")
        for next_weight, w in adjacency[v]:
            if w not in visited:
                heappush(heap, (next_weight, v, w))

    if len(visited) < len(adjacency):
        raise ValueError("연결되지 않은 그래프에는 신장 트리가 없음")
    return tree


def kruskal_weight(edges: Sequence[Edge], vertices: Iterable[str]) -> float:
    """검증용: 크러스컬 알고리즘으로 MST 가중치 합을 구한다."""
    parent = {v: v for v in vertices}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    total = 0.0
    for u, v, weight in sorted(edges, key=lambda edge: edge[2]):
        root_u, root_v = find(u), find(v)
        if root_u != root_v:
            parent[root_u] = root_v
            total += weight
    return total


def random_connected_graph(rng: Random, n: int, extra: int) -> list[Edge]:
    """무작위 신장 트리에 간선을 더해 연결 그래프를 만든다."""
    names = [f"v{i}" for i in range(n)]
    edges: list[Edge] = []
    pairs = set()
    for i in range(1, n):
        j = rng.randrange(i)
        edges.append((names[i], names[j], rng.randint(1, 100)))
        pairs.add(frozenset((i, j)))
    for _ in range(extra):
        i, j = rng.sample(range(n), 2)
        if frozenset((i, j)) not in pairs:
            pairs.add(frozenset((i, j)))
            edges.append((names[i], names[j], rng.randint(1, 100)))
    return edges


def main() -> None:
    adjacency = build_adjacency(EXAMPLE_EDGES)
    print("프림 알고리즘 수행 과정 (시작 A)")
    tree = prim(adjacency, "A", verbose=True)
    total = sum(weight for _, _, weight in tree)
    print(f"MST 간선: {tree}")
    print(f"MST 가중치 합: {total}")
    if total != kruskal_weight(EXAMPLE_EDGES, adjacency):
        raise AssertionError("예제의 MST 가중치가 크러스컬 결과와 다름")

    # 시작 정점과 무관하게 같은 가중치가 나와야 한다.
    for start in adjacency:
        if sum(w for _, _, w in prim(adjacency, start)) != total:
            raise AssertionError(f"시작 정점 {start}의 MST 가중치 불일치")

    rng = Random(SEED)
    for _ in range(200):
        n = rng.randint(2, 30)
        edges = random_connected_graph(rng, n, rng.randint(0, n * 2))
        graph = build_adjacency(edges)
        tree = prim(graph, "v0")
        if len(tree) != n - 1:
            raise AssertionError(f"정점 {n}개 그래프의 MST 간선 수가 {len(tree)}개")
        if sum(w for _, _, w in tree) != kruskal_weight(edges, graph):
            raise AssertionError(f"정점 {n}개 그래프의 MST 가중치가 크러스컬 결과와 다름")
    print("모든 시작 정점과 무작위 연결 그래프 200개에서 크러스컬과 일치")


if __name__ == "__main__":
    main()
