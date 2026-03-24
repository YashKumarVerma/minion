"""
binary_search.py

Implementations of the binary search algorithm using both iterative and
recursive approaches. Binary search operates on a sorted list and locates
a target value in O(log n) time by repeatedly halving the search space.
"""


def binary_search_iterative(arr: list[int], target: int) -> int:
    """Search for ``target`` in a sorted list using an iterative approach.

    Maintains two pointers (``low`` and ``high``) that bound the active search
    window and moves them inward until the target is found or the window is
    exhausted.

    Args:
        arr: A sorted list of integers in ascending order.
        target: The integer value to search for.

    Returns:
        The zero-based index of ``target`` in ``arr`` if it is present,
        otherwise ``-1``.

    Time complexity:
        O(log n) — the search space is halved on every iteration.

    Space complexity:
        O(1) — only a constant number of variables are used regardless of
        input size.

    Example:
        >>> binary_search_iterative([1, 3, 5, 7, 9, 11], 7)
        3
        >>> binary_search_iterative([1, 3, 5, 7, 9, 11], 4)
        -1
    """
    low: int = 0
    high: int = len(arr) - 1

    while low <= high:
        mid: int = low + (high - low) // 2  # avoids potential overflow
        if arr[mid] == target:
            return mid
        if arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1

    return -1


def binary_search_recursive(
    arr: list[int],
    target: int,
    low: int = 0,
    high: int | None = None,
) -> int:
    """Search for ``target`` in a sorted list using a recursive approach.

    On each call the midpoint of the current window ``[low, high]`` is
    inspected and the function recurses into whichever half may contain the
    target. The initial ``high`` defaults to the last valid index so callers
    only need to supply ``arr`` and ``target`` for a full-list search.

    Args:
        arr: A sorted list of integers in ascending order.
        target: The integer value to search for.
        low: The inclusive lower bound of the current search window.
            Defaults to ``0``.
        high: The inclusive upper bound of the current search window.
            Defaults to ``len(arr) - 1`` when ``None`` is passed.

    Returns:
        The zero-based index of ``target`` in ``arr`` if it is present,
        otherwise ``-1``.

    Time complexity:
        O(log n) — the search space is halved on every recursive call.

    Space complexity:
        O(log n) — each recursive call adds a frame to the call stack, and
        the recursion depth is bounded by log n.

    Example:
        >>> binary_search_recursive([2, 4, 6, 8, 10], 6)
        2
        >>> binary_search_recursive([2, 4, 6, 8, 10], 5)
        -1
    """
    if high is None:
        high = len(arr) - 1

    if low > high:
        return -1

    mid: int = low + (high - low) // 2  # avoids potential overflow

    if arr[mid] == target:
        return mid
    if arr[mid] < target:
        return binary_search_recursive(arr, target, mid + 1, high)
    return binary_search_recursive(arr, target, low, mid - 1)


if __name__ == "__main__":
    sample: list[int] = [1, 3, 5, 7, 9, 11, 13, 15, 17, 19]

    test_cases: list[tuple[int, int]] = [
        (7, 3),    # present — middle of the list
        (1, 0),    # present — first element
        (19, 9),   # present — last element
        (4, -1),   # absent  — between two elements
        (20, -1),  # absent  — beyond the upper bound
    ]

    print("Array:", sample)
    print("-" * 52)
    print(f"{'Target':>8}  {'Expected':>8}  {'Iterative':>9}  {'Recursive':>9}")
    print("-" * 52)

    all_passed: bool = True
    for target, expected in test_cases:
        iterative_result: int = binary_search_iterative(sample, target)
        recursive_result: int = binary_search_recursive(sample, target)

        iterative_ok: bool = iterative_result == expected
        recursive_ok: bool = recursive_result == expected
        status: str = "OK" if (iterative_ok and recursive_ok) else "FAIL"

        if not (iterative_ok and recursive_ok):
            all_passed = False

        print(
            f"{target:>8}  {str(expected):>8}  {str(iterative_result):>9}"
            f"  {str(recursive_result):>9}  [{status}]"
        )

    print("-" * 52)
    print("All tests passed." if all_passed else "Some tests FAILED.")
