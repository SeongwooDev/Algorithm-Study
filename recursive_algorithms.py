"""재귀 실습 예제와 검증."""

from math import factorial as math_factorial
from operator import index


def _nonnegative_index(n: int) -> int:
    """재귀의 깊이 또는 횟수로 사용할 음이 아닌 정수를 확인한다."""
    n = index(n)
    if n < 0:
        raise ValueError("n은 0 이상의 정수여야 합니다.")
    return n


def factorial(n: int) -> int:
    """n!을 구한다. 0!과 1!은 1이다."""
    n = _nonnegative_index(n)

    def compute(k: int) -> int:
        if k <= 1:
            return 1
        return k * compute(k - 1)

    return compute(n)


def fib(n: int) -> tuple[int, int]:
    """단순 재귀로 F(n)과 기저 호출을 포함한 총 호출 횟수를 구한다."""
    n = _nonnegative_index(n)
    calls = 0

    def compute(k: int) -> int:
        nonlocal calls
        calls += 1
        if k < 2:
            return k
        return compute(k - 1) + compute(k - 2)

    return compute(n), calls


def fib_memo(n: int) -> int:
    """한 번의 계산에서 구한 피보나치 값을 재사용한다."""
    n = _nonnegative_index(n)
    memo = {0: 0, 1: 1}

    def compute(k: int) -> int:
        if k not in memo:
            memo[k] = compute(k - 1) + compute(k - 2)
        return memo[k]

    return compute(n)


def hanoi(n: int, source: str, spare: str, target: str, show: bool = False) -> int:
    """세 기둥 사이의 이동 횟수를 반환하고, 요청하면 이동 순서를 출력한다."""
    n = _nonnegative_index(n)

    def move(k: int, start: str, auxiliary: str, end: str) -> int:
        if k == 0:
            return 0
        # 위의 원반들을 보조 기둥으로 옮긴 뒤 가장 큰 원반을 이동한다.
        first = move(k - 1, start, end, auxiliary)
        if show:
            print(f"  원반 {k}: {start} → {end}")
        second = move(k - 1, auxiliary, start, end)
        return first + 1 + second

    return move(n, source, spare, target)


def power(a: int, n: int) -> int:
    """제곱을 반복하여 정수 밑 a의 음이 아닌 정수 거듭제곱을 구한다."""
    n = _nonnegative_index(n)

    def compute(k: int) -> int:
        if k == 0:
            return 1
        # 지수를 절반으로 줄여 재귀 호출 한 번의 결과를 재사용한다.
        half = compute(k // 2)
        square = half * half
        return square * a if k % 2 else square

    return compute(n)


def verify() -> None:
    """표준 라이브러리, 반복 계산, 이동 횟수 공식과 비교한다."""
    assert all(factorial(n) == math_factorial(n) for n in range(15))
    assert all(power(a, n) == a**n for a in range(-5, 6) for n in range(12))

    current, following = 0, 1
    for n in range(60):
        assert fib_memo(n) == current
        if n < 16:
            assert fib(n) == (current, 2 * following - 1)
        current, following = following, current + following

    assert all(hanoi(n, "A", "B", "C") == 2**n - 1 for n in range(11))


if __name__ == "__main__":
    verify()
    print("팩토리얼·피보나치·하노이 탑·거듭제곱 검증 통과")

    for n in range(1, 8):
        print(f"{n}! = {factorial(n)}")

    for n in (10, 20, 30):
        value, calls = fib(n)
        print(f"fib({n}) = {value:,}, 호출 횟수 = {calls:,}")
    for n in (30, 50):
        print(f"fib_memo({n}) = {fib_memo(n):,}")

    print("하노이 탑 n=3 이동 순서")
    print(f"총 {hanoi(3, 'A', 'B', 'C', show=True)}회 이동")
    for n in (5, 10, 20):
        print(f"하노이 탑 n={n}: {hanoi(n, 'A', 'B', 'C'):,}회 이동")

    for a, n in ((2, 10), (3, 5), (2, 20)):
        print(f"{a}^{n} = {power(a, n)}")
