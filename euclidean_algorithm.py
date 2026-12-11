"""유클리드 호제법 학습 코드.

원본 Jupyter Notebook의 반복·재귀·확장 유클리드 알고리즘을
독립적으로 실행하고 검증할 수 있는 Python 모듈로 정리했다.

시간 복잡도: O(log(min(|a|, |b|)))
공간 복잡도: 반복형 O(1), 재귀형 O(log(min(|a|, |b|)))
"""

from __future__ import annotations

import math
import random


def gcd_iter(a: int, b: int) -> int:
    """반복형 유클리드 호제법으로 최대공약수를 반환한다."""
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def gcd_rec(a: int, b: int) -> int:
    """재귀형 유클리드 호제법으로 최대공약수를 반환한다."""
    a, b = abs(a), abs(b)
    if b == 0:
        return a
    return gcd_rec(b, a % b)


def lcm(a: int, b: int) -> int:
    """두 정수의 최소공배수를 반환한다. 둘 중 하나가 0이면 0이다."""
    if a == 0 or b == 0:
        return 0
    return abs(a // gcd_iter(a, b) * b)


def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    """gcd와 ax + by = gcd(a, b)를 만족하는 x, y를 반환한다."""
    if b == 0:
        sign = 1 if a >= 0 else -1
        return abs(a), sign, 0

    gcd, x1, y1 = extended_gcd(b, a % b)
    return gcd, y1, x1 - (a // b) * y1


def verify(sample_count: int = 10_000, seed: int = 1) -> None:
    """표준 라이브러리 및 항등식과 비교해 구현을 검증한다."""
    random.seed(seed)
    for _ in range(sample_count):
        a = random.randint(-10**6, 10**6)
        b = random.randint(-10**6, 10**6)

        expected = math.gcd(a, b)
        assert gcd_iter(a, b) == expected
        assert gcd_rec(a, b) == expected

        gcd, x, y = extended_gcd(a, b)
        assert gcd == expected
        assert a * x + b * y == gcd

    assert lcm(0, 0) == 0
    assert lcm(-12, 18) == 36


if __name__ == "__main__":
    verify()
    print("10,000개 무작위 정수 쌍 검증 완료")
