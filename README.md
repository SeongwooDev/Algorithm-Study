# Algorithm Study

Jupyter Notebook에서 실습한 알고리즘을 Python 코드로 정리한 학습 저장소입니다.

## 유클리드 호제법

[`euclidean_algorithm.py`](euclidean_algorithm.py)에는 반복형·재귀형 최대공약수(GCD), 최소공배수(LCM), 확장 유클리드 호제법이 들어 있습니다. 유클리드 호제법은 `gcd(a, b) = gcd(b, a % b)`를 이용해 두 번째 값이 0이 될 때까지 계산합니다. 확장형은 `a*x + b*y = gcd(a, b)`를 만족하는 정수 `x`, `y`도 구합니다.

두 입력이 0이 아니고 나머지 연산 한 번을 상수 시간으로 세면, 최악의 단계 수는 `O(log(min(|a|, |b|) + 1))`입니다. 반복형은 보조 변수만 쓰고, 재귀형은 호출 깊이만큼 스택을 사용합니다.

별도 패키지 없이 다음 명령으로 검증을 실행할 수 있습니다. 무작위 정수 쌍 10,000개에서 `math.gcd` 및 베주 항등식과 비교합니다.

```bash
python euclidean_algorithm.py
```
