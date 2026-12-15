"""완전 탐색과 분할 정복으로 평면의 최근접 점쌍을 찾는다."""

from collections.abc import Sequence
from heapq import merge
from math import hypot, inf, isclose
from operator import itemgetter
from random import Random
from time import perf_counter


Point = tuple[float, float]
Pair = tuple[Point, Point]
Result = tuple[float, Pair | None]

SEED = 20260912
SIZES = (500, 1000, 2000, 4000)


def distance(first: Point, second: Point) -> float:
    return hypot(first[0] - second[0], first[1] - second[1])


def closest_brute(points: Sequence[Point]) -> Result:
    """가능한 모든 쌍을 비교한다."""
    best_distance, best_pair = inf, None
    for i, first in enumerate(points):
        for j in range(i + 1, len(points)):
            second = points[j]
            candidate = distance(first, second)
            if best_pair is None or candidate < best_distance:
                best_distance, best_pair = candidate, (first, second)
    return best_distance, best_pair


def closest_dc(points: Sequence[Point]) -> Result:
    """x축으로 분할하고 y좌표 순서를 합치며 경계의 점쌍을 검사한다."""
    by_x = sorted(points)
    y_coordinate = itemgetter(1)

    def solve(left: int, right: int) -> tuple[Result, list[Point]]:
        if right - left <= 3:
            group = by_x[left:right]
            return closest_brute(group), sorted(group, key=y_coordinate)

        middle = (left + right) // 2
        split_x = by_x[middle][0]
        left_result, left_by_y = solve(left, middle)
        right_result, right_by_y = solve(middle, right)
        best_distance, best_pair = min(left_result, right_result, key=itemgetter(0))
        by_y = list(merge(left_by_y, right_by_y, key=y_coordinate))
        if best_distance == 0:
            return (best_distance, best_pair), by_y

        # 경계를 가로질러 더 가까워질 수 있는 점만 y좌표 순으로 검사한다.
        strip = [point for point in by_y if abs(point[0] - split_x) < best_distance]
        for i, first in enumerate(strip):
            for j in range(i + 1, len(strip)):
                second = strip[j]
                if second[1] - first[1] >= best_distance:
                    break
                candidate = distance(first, second)
                if candidate < best_distance:
                    best_distance, best_pair = candidate, (first, second)

        return (best_distance, best_pair), by_y

    result, _ = solve(0, len(by_x))
    return result


def main() -> None:
    example = [(2, 3), (12, 30), (40, 50), (5, 1), (12, 10), (3, 4), (8, 9), (7, 5)]
    brute_distance, brute_pair = closest_brute(example)
    dc_distance, dc_pair = closest_dc(example)
    if not isclose(brute_distance, dc_distance):
        raise AssertionError("예제의 최소 거리 불일치")
    print(f"완전 탐색: {brute_distance:.4f}, {brute_pair}")
    print(f"분할 정복: {dc_distance:.4f}, {dc_pair}")

    rng = Random(SEED)
    for _ in range(100):
        n = rng.randint(2, 60)
        points = [(rng.uniform(0, 1000), rng.uniform(0, 1000)) for _ in range(n)]
        if not isclose(closest_brute(points)[0], closest_dc(points)[0]):
            raise AssertionError(f"무작위 입력(점 {n}개)의 최소 거리 불일치")
    print("무작위 입력 100개 검증 통과")

    print(f"{'N':>6} {'완전 탐색 (ms)':>16} {'분할 정복 (ms)':>16}")
    for n in SIZES:
        points = [(rng.uniform(0, 10000), rng.uniform(0, 10000)) for _ in range(n)]
        start = perf_counter()
        brute_result = closest_brute(points)
        brute_ms = (perf_counter() - start) * 1000
        start = perf_counter()
        dc_result = closest_dc(points)
        dc_ms = (perf_counter() - start) * 1000
        if not isclose(brute_result[0], dc_result[0]):
            raise AssertionError(f"벤치마크 입력(점 {n}개)의 최소 거리 불일치")
        print(f"{n:>6} {brute_ms:>16.3f} {dc_ms:>16.3f}")


if __name__ == "__main__":
    main()
