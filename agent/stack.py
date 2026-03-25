"""
stack.py -- A generic, type-safe Stack data structure implemented in pure Python.

This module provides a single ``Stack`` class that can be parameterised with
any type via Python's standard ``typing.Generic`` machinery, e.g.::

    s: Stack[int] = Stack()
    s.push(42)
    value = s.pop()  # -> 42

All core operations (``push``, ``pop``, ``peek``) run in amortised O(1) time
because they delegate to the built-in list's ``append`` and ``pop`` methods.
"""

from typing import Generic, TypeVar

T = TypeVar("T")


class Stack(Generic[T]):
    """A generic LIFO (last-in, first-out) stack.

    The stack is backed by a plain Python ``list``.  The right-hand end of
    that list represents the top of the stack, so ``push`` and ``pop`` are
    both amortised O(1).

    Type Parameters
    ---------------
    T
        The type of items stored in the stack.  Enforced by static type
        checkers such as mypy and pyright.

    Examples
    --------
    >>> s: Stack[str] = Stack()
    >>> s.push("hello")
    >>> s.push("world")
    >>> s.peek()
    'world'
    >>> s.pop()
    'world'
    >>> len(s)
    1
    >>> s.is_empty()
    False
    """

    def __init__(self) -> None:
        """Initialise an empty stack."""
        self._data: list[T] = []

    # ------------------------------------------------------------------
    # Core operations
    # ------------------------------------------------------------------

    def push(self, item: T) -> None:
        """Push *item* onto the top of the stack.

        Parameters
        ----------
        item:
            The value to add.  Must be compatible with the type ``T`` used
            when the stack was instantiated.

        Returns
        -------
        None

        Examples
        --------
        >>> s: Stack[int] = Stack()
        >>> s.push(1)
        >>> len(s)
        1
        """
        self._data.append(item)

    def pop(self) -> T:
        """Remove and return the item at the top of the stack.

        Returns
        -------
        T
            The most recently pushed item that has not yet been removed.

        Raises
        ------
        IndexError
            If the stack is empty.

        Examples
        --------
        >>> s: Stack[int] = Stack()
        >>> s.push(42)
        >>> s.pop()
        42
        >>> s.is_empty()
        True
        """
        if self.is_empty():
            raise IndexError("pop from an empty stack")
        return self._data.pop()

    def peek(self) -> T:
        """Return the item at the top of the stack without removing it.

        Returns
        -------
        T
            The most recently pushed item that has not yet been removed.

        Raises
        ------
        IndexError
            If the stack is empty.

        Examples
        --------
        >>> s: Stack[float] = Stack()
        >>> s.push(3.14)
        >>> s.peek()
        3.14
        >>> len(s)  # item was not removed
        1
        """
        if self.is_empty():
            raise IndexError("peek at an empty stack")
        return self._data[-1]

    def is_empty(self) -> bool:
        """Return ``True`` if the stack contains no items.

        Returns
        -------
        bool
            ``True`` when the stack is empty, ``False`` otherwise.

        Examples
        --------
        >>> s: Stack[int] = Stack()
        >>> s.is_empty()
        True
        >>> s.push(0)
        >>> s.is_empty()
        False
        """
        return len(self._data) == 0

    # ------------------------------------------------------------------
    # Dunder helpers
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        """Return the number of items currently in the stack.

        Returns
        -------
        int
            A non-negative integer representing the stack size.

        Examples
        --------
        >>> s: Stack[str] = Stack()
        >>> s.push("a")
        >>> s.push("b")
        >>> len(s)
        2
        """
        return len(self._data)

    def __repr__(self) -> str:
        """Return an unambiguous string representation of the stack.

        Items are displayed in bottom-to-top order so that the rightmost
        element is immediately identifiable as the current top of the stack.

        Returns
        -------
        str
            A string of the form ``Stack([<bottom>, ..., <top>])``.

        Examples
        --------
        >>> s: Stack[int] = Stack()
        >>> s.push(1)
        >>> s.push(2)
        >>> repr(s)
        'Stack([1, 2])'
        """
        return f"Stack({self._data!r})"
