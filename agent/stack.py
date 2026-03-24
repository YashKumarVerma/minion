"""Generic Stack data structure implemented using Python's typing primitives."""

from typing import Generic, TypeVar

T = TypeVar("T")


class Stack(Generic[T]):
    """A generic last-in, first-out (LIFO) stack.

    Type parameter ``T`` allows the stack to be used with any single element
    type while remaining fully type-safe under static analysis tools such as
    mypy or pyright.

    Internally, items are stored in a plain :class:`list`.  The top of the
    stack corresponds to the *end* of the list, so :py:meth:`push` and
    :py:meth:`pop` both operate in O(1) amortised time.

    Example::

        s: Stack[int] = Stack()
        s.push(1)
        s.push(2)
        top = s.pop()   # 2
        assert len(s) == 1
    """

    def __init__(self) -> None:
        """Initialise an empty stack."""
        self._items: list[T] = []

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def push(self, item: T) -> None:
        """Push *item* onto the top of the stack.

        Args:
            item: The value to add.  Must be compatible with the type ``T``
                  that was declared when the stack was created.

        Returns:
            None

        Example::

            s: Stack[str] = Stack()
            s.push("hello")
        """
        self._items.append(item)

    def pop(self) -> T:
        """Remove and return the item at the top of the stack.

        Returns:
            The most-recently pushed item that has not yet been removed.

        Raises:
            IndexError: If the stack is empty.

        Example::

            s: Stack[int] = Stack()
            s.push(42)
            value = s.pop()  # 42
        """
        if self.is_empty():
            raise IndexError("pop from an empty stack")
        return self._items.pop()

    def peek(self) -> T:
        """Return the item at the top of the stack *without* removing it.

        Returns:
            The most-recently pushed item that has not yet been removed.

        Raises:
            IndexError: If the stack is empty.

        Example::

            s: Stack[int] = Stack()
            s.push(7)
            top = s.peek()  # 7
            assert len(s) == 1  # item is still present
        """
        if self.is_empty():
            raise IndexError("peek at an empty stack")
        return self._items[-1]

    def is_empty(self) -> bool:
        """Return ``True`` if the stack contains no items.

        Returns:
            ``True`` when the stack is empty, ``False`` otherwise.

        Example::

            s: Stack[float] = Stack()
            assert s.is_empty() is True
            s.push(3.14)
            assert s.is_empty() is False
        """
        return len(self._items) == 0

    # ------------------------------------------------------------------
    # Dunder helpers
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        """Return the number of items currently held in the stack.

        Returns:
            A non-negative integer representing the stack size.

        Example::

            s: Stack[str] = Stack()
            s.push("a")
            s.push("b")
            assert len(s) == 2
        """
        return len(self._items)

    def __repr__(self) -> str:
        """Return an unambiguous string representation of the stack.

        The items are shown in storage order (index 0 at the left, top of the
        stack at the right).

        Returns:
            A string of the form ``Stack([item0, item1, ..., top])``.
        """
        return f"Stack({self._items!r})"
