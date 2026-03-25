"""Binary search implementations: iterative and recursive.

Both functions operate on a sorted list of any comparable type and return
the index of the target element, or -1 if it is not present.
"""

from typing import TypeVar

T = TypeVar("T")


def binary_search_iterative(arr: list[T], target: T) -> int:
    """Search for *target* in a sorted list using an iterative approach.

    Maintains two pointers (``low`` and ``high``) that bound the active search
    window and moves them inward until the target is found or the window is
    exhausted.  Because no extra call-stack frames are allocated per step,
    this variant uses O(1) extra space.

    Args:
        arr: A sorted list of elements that support the ``<`` and ``==``
            comparison operators.  The list **must** be sorted in ascending
            order; behaviour is undefined otherwise.
        target: The value to search for.  Must be comparable with the
            elements stored in *arr*.

    Returns:
        The zero-based index of *target* in *arr* if it is present,
        or ``-1`` if it is not found.

    Raises:
        TypeError: If elements in *arr* are not comparable with *target*.

    Time complexity:
        O(log n) — the search space is halved on every iteration.

    Space complexity:
        O(1) — only a constant number of variables are used regardless of
        input size.

    Examples:
        >>> binary_search_iterative([1, 3, 5, 7, 9], 5)
        2
        >>> binary_search_iterative([1, 3, 5, 7, 9], 4)
        -1
        >>> binary_search_iterative([], 1)
        -1
    """
    low: int = 0
    high: int = len(arr) - 1

    while low <= high:
        mid: int = low + (high - low) // 2  # avoids potential integer overflow
        mid_val = arr[mid]

        if mid_val == target:
            return mid
        elif mid_val < target:  # type: ignore[operator]
            low = mid + 1
        else:
            high = mid - 1

    return -1


def binary_search_recursive(
    arr: list[T],
    target: T,
    low: int = 0,
    high: int | None = None,
) -> int:
    """Search for *target* in a sorted list using a recursive approach.

    Divides the search window in half on every call until the target is
    located or the window becomes empty.  The public interface intentionally
    mirrors :func:`binary_search_iterative`; *low* and *high* are exposed so
    that the function can recurse without slicing the list, keeping each call
    O(1) in extra space (beyond the call stack itself).

    Args:
        arr: A sorted list of elements that support the ``<`` and ``==``
            comparison operators.  The list **must** be sorted in ascending
            order; behaviour is undefined otherwise.
        target: The value to search for.  Must be comparable with the
            elements stored in *arr*.
        low: The inclusive lower bound of the current search window.
            Defaults to ``0`` (the start of the list).  Callers should
            omit this argument when invoking the function at the top level.
        high: The inclusive upper bound of the current search window.
            Defaults to ``None``, which is resolved to ``len(arr) - 1``
            on the first call.  Callers should omit this argument when
            invoking the function at the top level.

    Returns:
        The zero-based index of *target* in *arr* if it is present,
        or ``-1`` if it is not found.

    Raises:
        TypeError: If elements in *arr* are not comparable with *target*.

    Time complexity:
        O(log n) — the search space is halved on every recursive call.

    Space complexity:
        O(log n) — each recursive call adds a frame to the call stack, and
        the recursion depth is bounded by log n.

    Examples:
        >>> binary_search_recursive([1, 3, 5, 7, 9], 5)
        2
        >>> binary_search_recursive([1, 3, 5, 7, 9], 4)
        -1
        >>> binary_search_recursive([], 1)
        -1
    """
    # Resolve the default upper bound on the very first call.
    if high is None:
        high = len(arr) - 1

    # Base case: search window is empty.
    if low > high:
        return -1

    mid: int = low + (high - low) // 2  # avoids potential integer overflow
    mid_val = arr[mid]

    if mid_val == target:
        return mid
    elif mid_val < target:  # type: ignore[operator]
        return binary_search_recursive(arr, target, mid + 1, high)
    else:
        return binary_search_recursive(arr, target, low, mid - 1)


if __name__ == "__main__":
    integers: list[int] = [1, 3, 5, 7, 9, 11, 13, 15, 17, 19]
    words: list[str] = ["apple", "banana", "cherry", "date", "elderberry", "fig"]

    # Each entry: (description, sorted_list, target, expected_index)
    demos: list[tuple[str, list, object, int]] = [
        ("int  – first element",          integers, 1,           0),
        ("int  – middle element",          integers, 11,          5),
        ("int  – last element",            integers, 19,          9),
        ("int  – target absent",           integers, 6,          -1),
        ("int  – below lower bound",       integers, 0,          -1),
        ("int  – above upper bound",       integers, 20,         -1),
        ("str  – target present",          words,    "cherry",    2),
        ("str  – target absent",           words,    "grape",    -1),
        ("empty list",                     [],       42,         -1),
    ]

    col_w = 35
    header = f"{'Description':<{col_w}} {'Expected':>8}  {'Iterative':>9}  {'Recursive':>9}  Status"
    print(header)
    print("-" * len(header))

    all_passed = True
    for description, arr, target, expected in demos:
        iterative_result: int = binary_search_iterative(arr, target)
        recursive_result: int = binary_search_recursive(arr, target)
        ok = iterative_result == recursive_result == expected
        status = "OK" if ok else "FAIL"
        if not ok:
            all_passed = False
        print(
            f"{description:<{col_w}} {expected:>8}  {iterative_result:>9}  {recursive_result:>9}  {status}"
        )

    print("-" * len(header))
    print("All tests passed." if all_passed else "One or more tests FAILED.")
