"""
stack.py -- A generic, type-safe Stack data structure.

This module provides a single class, ``Stack``, built on top of a Python list.
It supports full generic typing via ``typing.Generic`` and ``typing.TypeVar``,
allowing static type checkers (mypy, pyright) to enforce element-type
consistency at the call site (e.g. ``Stack[int]``, ``Stack[str]``).
"""

from typing import Generic, List, TypeVar

T = TypeVar("T")


class Stack(Generic[T]):
    """A last-in, first-out (LIFO) generic stack.

    The stack stores items in a plain Python list whose right-hand end is
    treated as the top of the stack.  All push and pop operations are O(1)
    amortised.

    Internally, items are stored via a :class:`list` attribute ``_data``.
    The top of the stack corresponds to the last element of that list.

    Type Parameters
    ---------------
    T
        The type of items stored in the stack.

    Example::

        s: Stack[int] = Stack()
        s.push(1)
        s.push(2)
        top = s.pop()   # 2
        assert len(s) == 1
    """

    def __init__(self) -> None:
        """Initialise an empty stack."""
        self._data: List[T] = []

    # ------------------------------------------------------------------
    # Core operations
    # ------------------------------------------------------------------

    def push(self, item: T) -> None:
        """Add *item* to the top of the stack.

        Args:
            item: The value to push onto the stack.  Must be compatible with
                  the type ``T`` declared when the stack was instantiated.

        Returns:
            None

        Example::

            s: Stack[str] = Stack()
            s.push("hello")
            assert len(s) == 1
        """
        self._data.append(item)

    def pop(self) -> T:
        """Remove and return the item at the top of the stack.

        Returns:
            The most recently pushed item that has not yet been popped.

        Raises:
            IndexError: If the stack is empty.

        Example::

            s: Stack[int] = Stack()
            s.push(42)
            value = s.pop()  # 42
            assert s.is_empty()
        """
        if self.is_empty():
            raise IndexError("pop from an empty stack")
        return self._data.pop()

    def peek(self) -> T:
        """Return the item at the top of the stack without removing it.

        Returns:
            The most recently pushed item that has not yet been popped.

        Raises:
            IndexError: If the stack is empty.

        Example::

            s: Stack[float] = Stack()
            s.push(3.14)
            top = s.peek()   # 3.14
            assert len(s) == 1  # item was not removed
        """
        if self.is_empty():
            raise IndexError("peek at an empty stack")
        return self._data[-1]

    def is_empty(self) -> bool:
        """Return ``True`` if the stack contains no items.

        Returns:
            ``True`` when the stack is empty, ``False`` otherwise.

        Example::

            s: Stack[int] = Stack()
            assert s.is_empty() is True
            s.push(1)
            assert s.is_empty() is False
        """
        return len(self._data) == 0

    # ------------------------------------------------------------------
    # Dunder helpers
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        """Return the number of items currently in the stack.

        Returns:
            A non-negative integer representing the stack size.

        Example::

            s: Stack[str] = Stack()
            s.push("a")
            s.push("b")
            assert len(s) == 2
        """
        return len(self._data)

    def __repr__(self) -> str:
        """Return an unambiguous string representation of the stack.

        Items are shown in storage order -- index 0 at the left, top of the
        stack at the right -- so the caller can immediately identify which
        end is the active end.

        Returns:
            A string of the form ``Stack([<bottom>, ..., <top>])``.

        Example::

            s: Stack[int] = Stack()
            s.push(1)
            s.push(2)
            repr(s)  # "Stack([1, 2])"
        """
        return f"Stack({self._data!r})"
