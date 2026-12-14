"""버블 정렬, 퀵 정렬, 합병 정렬의 수행 시간과 연산 횟수를 비교한다."""

import argparse
from dataclasses import dataclass
from random import Random
from time import perf_counter


SEED = 20260912
SIZES = (1000, 2000, 4000, 8000)
REPEATS = 3


@dataclass
class Counts:
    """원소 값의 비교, 인덱스 사이의 교환, 배열 쓰기를 센다."""

    comparisons: int = 0
    swaps: int = 0
    writes: int = 0


def bubble_sort(values: list[int], counts: Counts | None = None) -> None:
    """인접한 원소를 비교해 가장 큰 값을 매 회차 끝으로 보낸다."""
    for end in range(len(values) - 1, 0, -1):
        if counts is not None:
            counts.comparisons += end
        for i in range(end):
            if values[i] > values[i + 1]:
                values[i], values[i + 1] = values[i + 1], values[i]
                if counts is not None:
                    counts.swaps += 1
                    counts.writes += 2


def _partition(
    values: list[int], left: int, right: int, counts: Counts | None
) -> int:
    pivot = values[left]
    low, high = left + 1, right
    while True:
        while low <= right:
            if counts is not None:
                counts.comparisons += 1
            if values[low] >= pivot:
                break
            low += 1
        while high > left:
            if counts is not None:
                counts.comparisons += 1
            if values[high] <= pivot:
                break
            high -= 1

        if low >= high:
            break
        values[low], values[high] = values[high], values[low]
        if counts is not None:
            counts.swaps += 1
            counts.writes += 2
        # 피벗과 같은 값끼리 교환해도 두 탐색 위치가 전진한다.
        low += 1
        high -= 1

    if left != high:
        values[left], values[high] = values[high], values[left]
        if counts is not None:
            counts.swaps += 1
            counts.writes += 2
    return high


def quick_sort(values: list[int], counts: Counts | None = None) -> None:
    """첫 원소를 피벗으로 제자리 정렬하고 작은 구간만 재귀 호출한다."""

    def sort_range(left: int, right: int) -> None:
        while left < right:
            pivot_index = _partition(values, left, right, counts)
            # 작은 구간만 재귀 호출하고 큰 구간은 현재 스택 프레임에서 처리한다.
            if pivot_index - left < right - pivot_index:
                sort_range(left, pivot_index - 1)
                left = pivot_index + 1
            else:
                sort_range(pivot_index + 1, right)
                right = pivot_index - 1

    sort_range(0, len(values) - 1)


def merge_sort(values: list[int], counts: Counts | None = None) -> None:
    """정렬한 두 구간을 보조 배열에 합쳐 안정 정렬한다."""
    buffer = [0] * len(values)

    def sort_range(left: int, right: int) -> None:
        if right - left < 2:
            return

        middle = (left + right) // 2
        sort_range(left, middle)
        sort_range(middle, right)

        first, second, destination = left, middle, left
        while first < middle and second < right:
            if counts is not None:
                counts.comparisons += 1
            # 두 값이 같으면 왼쪽 값을 먼저 써서 기존 순서를 유지한다.
            if values[second] < values[first]:
                buffer[destination] = values[second]
                second += 1
            else:
                buffer[destination] = values[first]
                first += 1
            destination += 1

        while first < middle:
            buffer[destination] = values[first]
            first += 1
            destination += 1
        while second < right:
            buffer[destination] = values[second]
            second += 1
            destination += 1

        for index in range(left, right):
            values[index] = buffer[index]
        if counts is not None:
            counts.writes += 2 * (right - left)

    sort_range(0, len(values))


def benchmark(sizes: list[int], repeats: int) -> None:
    """같은 입력의 복사본을 사용해 시간과 연산 횟수를 따로 측정한다."""
    rng = Random(SEED)
    algorithms = (("버블", bubble_sort), ("퀵", quick_sort), ("합병", merge_sort))
    print(
        f"{'입력':<8} {'N':>6} {'알고리즘':<8} {'평균 ms':>10}"
        f" {'비교':>12} {'교환':>12} {'쓰기':>12}"
    )
    for ordered in (False, True):
        pattern = "정렬됨" if ordered else "랜덤"
        for n in sizes:
            original = list(range(n)) if ordered else [rng.randint(0, 3 * n) for _ in range(n)]
            expected = sorted(original)
            for algorithm, sort in algorithms:
                elapsed = 0.0
                for _ in range(repeats):
                    values = original.copy()
                    start = perf_counter()
                    sort(values)
                    elapsed += perf_counter() - start
                    if values != expected:
                        raise AssertionError(f"{sort.__name__}: 정렬 결과 불일치")

                counts = Counts()
                values = original.copy()
                sort(values, counts)
                if values != expected:
                    raise AssertionError(f"{sort.__name__}: 계수 실행 결과 불일치")

                average_ms = elapsed * 1000 / repeats
                print(
                    f"{pattern:<8} {n:>6} {algorithm:<8} {average_ms:>10.3f}"
                    f" {counts.comparisons:>12,} {counts.swaps:>12,} {counts.writes:>12,}"
                )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", type=int, nargs="+", default=list(SIZES))
    parser.add_argument("--repeat", type=int, default=REPEATS)
    args = parser.parse_args()
    if args.repeat < 1 or any(n < 1 for n in args.sizes):
        parser.error("--sizes와 --repeat에는 양의 정수를 입력하세요.")
    benchmark(args.sizes, args.repeat)


if __name__ == "__main__":
    main()
