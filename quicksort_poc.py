"""
Quick Sort(퀵 정렬) 알고리즘 PoC

[핵심 아이디어 - Divide and Conquer(분할 정복)]
1. 리스트에서 기준값(pivot)을 하나 고른다.
2. pivot보다 작은 값들은 왼쪽(left), 큰 값들은 오른쪽(right), 같은 값은 가운데(mid)로 나눈다.
3. left, right 부분을 각각 재귀적으로 quicksort 한다.
4. sorted(left) + mid + sorted(right) 를 합치면 전체가 정렬된다.

리스트 길이가 0 또는 1이면 이미 정렬된 상태이므로 그대로 반환한다 (재귀 종료 조건).
"""
import random


def quicksort(arr):
    # 종료 조건: 원소가 0개 또는 1개면 이미 정렬된 상태
    if len(arr) <= 1:
        return arr

    pivot = arr[len(arr) // 2]  # 가운데 원소를 pivot으로 선택

    left = [x for x in arr if x < pivot]   # pivot보다 작은 값들
    mid = [x for x in arr if x == pivot]   # pivot과 같은 값들
    right = [x for x in arr if x > pivot]  # pivot보다 큰 값들

    return quicksort(left) + mid + quicksort(right)


def print_step_by_step_example():
    """작은 예제 하나를 눈으로 확인해보기 위한 함수"""
    sample = [5, 2, 8, 2, 9, 1]
    print("=== 예제 실행 ===")
    print("정렬 전:", sample)
    print("정렬 후:", quicksort(sample))
    print()


def verify_correctness(num_tests=100, max_len=50, max_value=1000):
    """
    quicksort 결과가 파이썬 내장 sorted()와 항상 같은지 무작위 데이터로 검증.
    - 일반 케이스, 빈 리스트, 원소 1개, 중복값 많은 케이스, 이미 정렬된 케이스,
      역순 케이스를 포함해서 테스트한다.
    """
    print("=== 정확성 검증 시작 ===")

    edge_cases = [
        [],
        [42],
        [1, 1, 1, 1, 1],
        list(range(20)),           # 이미 정렬됨
        list(range(20, 0, -1)),    # 역순 정렬됨
    ]

    for case in edge_cases:
        result = quicksort(case[:])
        expected = sorted(case)
        assert result == expected, f"엣지 케이스 실패: {case} -> {result} (기대값: {expected})"
    print(f"엣지 케이스 {len(edge_cases)}개 통과")

    for i in range(num_tests):
        length = random.randint(0, max_len)
        data = [random.randint(-max_value, max_value) for _ in range(length)]

        result = quicksort(data[:])   # quicksort는 새 리스트를 반환하므로 원본 복사본 사용
        expected = sorted(data)

        assert result == expected, f"[{i}번째 테스트 실패] 입력: {data}\n결과: {result}\n기대값: {expected}"

    print(f"무작위 테스트 {num_tests}개 모두 통과 (정확성 검증 완료)")
    print()


if __name__ == "__main__":
    print_step_by_step_example()
    verify_correctness()
