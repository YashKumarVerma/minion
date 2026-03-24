"""Binary search implementations using iterative and recursive approaches.

This module provides two classical binary search algorithms that operate on
sorted lists of integers. Both functions return the index of the target value
if found, or -1 if the target is absent from the list.
"""


def binary_search_iterative(arr: list[int], target: int) -> int:
    """Search for a target value in a sorted list using an iterative approach.

    Repeatedly narrows a search window by comparing the target against the
    middle element, halving the remaining search space on each iteration until
    the target is found or the window is exhausted.

    Args:
        arr: A sorted list of integers to search. Must be sorted in ascending
            order; behaviour is undefined for unsorted input.
        target: The integer value to locate within ``arr``.

    Returns:
        The zero-based index of ``target`` in ``arr`` if it is present,
        otherwise ``-1``.

    Raises:
        TypeError: If ``arr`` is not a list or ``target`` is not an integer.

    Examples:
        >>> binary_search_iterative([1, 3, 5, 7, 9], 5)
        2
        >>> binary_search_iterative([1, 3, 5, 7, 9], 6)
        -1
        >>> binary_search_iterative([], 1)
        -1
        >>> binary_search_iterative([42], 42)
        0
    """
    low: int = 0
    high: int = len(arr) - 1

    while low <= high:
        mid: int = low + (high - low) // 2
        mid_value: int = arr[mid]

        if mid_value == target:
            return mid
        elif mid_value < target:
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
    """Search for a target value in a sorted list using a recursive approach.

    Divides the search space in half on each call by comparing the target
    against the middle element, recursing into the appropriate half until the
    target is found or the base case (empty window) is reached.

    Args:
        arr: A sorted list of integers to search. Must be sorted in ascending
            order; behaviour is undefined for unsorted input.
        target: The integer value to locate within ``arr``.
        low: The inclusive lower bound of the current search window. Defaults
            to ``0`` (the start of the list).
        high: The inclusive upper bound of the current search window. Defaults
            to ``None``, which is resolved to ``len(arr) - 1`` on the initial
            call so callers do not need to supply it explicitly.

    Returns:
        The zero-based index of ``target`` in ``arr`` if it is present,
        otherwise ``-1``.

    Raises:
        TypeError: If ``arr`` is not a list or ``target`` is not an integer.

    Examples:
        >>> binary_search_recursive([1, 3, 5, 7, 9], 5)
        2
        >>> binary_search_recursive([1, 3, 5, 7, 9], 6)
        -1
        >>> binary_search_recursive([], 1)
        -1
        >>> binary_search_recursive([42], 42)
        0
        >>> binary_search_recursive([2, 4, 6, 8, 10], 8, low=2, high=4)
        3
    """
    # Resolve the default upper bound on the very first call.
    if high is None:
        high = len(arr) - 1

    # Base case: the search window is empty.
    if low > high:
        return -1

    mid: int = low + (high - low) // 2
    mid_value: int = arr[mid]

    if mid_value == target:
        return mid
    elif mid_value < target:
        return binary_search_recursive(arr, target, mid + 1, high)
    else:
        return binary_search_recursive(arr, target, low, mid - 1)


if __name__ == "__main__":
    sample: list[int] = [2, 5, 8, 12, 16, 23, 38, 45, 56, 72, 91]

    print("Sample array:", sample)
    print()

    # Demonstrate the iterative implementation.
    for value in (23, 56, 100, 2, 91):
        idx = binary_search_iterative(sample, value)
        if idx != -1:
            print(f"iterative: {value} found at index {idx}")
        else:
            print(f"iterative: {value} not found")

    print()

    # Demonstrate the recursive implementation.
    for value in (23, 56, 100, 2, 91):
        idx = binary_search_recursive(sample, value)
        if idx != -1:
            print(f"recursive: {value} found at index {idx}")
        else:
            print(f"recursive: {value} not found")

    print()

    # Edge cases.
    print("Empty list, iterative:", binary_search_iterative([], 1))
    print("Empty list, recursive:", binary_search_recursive([], 1))
    print("Single element (match):", binary_search_iterative([7], 7))
    print("Single element (no match):", binary_search_iterative([7], 99))
