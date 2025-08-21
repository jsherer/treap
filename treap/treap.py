"""
Pythonic Immutable Treap Data Structure

A clean, optimized implementation that balances performance with readability.
Supports any comparable type as keys and provides a natural Python API.
"""

import random
from typing import Optional, Tuple, TypeVar, Generic, Iterator, Generator

K = TypeVar('K')
V = TypeVar('V')


class Node(Generic[K, V]):
    """Immutable treap node with size caching for O(1) len() operations"""
    
    __slots__ = ('key', 'value', 'priority', 'left', 'right', 'size')
    
    def __init__(self, key: K, value: V, priority: int,
                 left: Optional['Node[K, V]'] = None,
                 right: Optional['Node[K, V]'] = None):
        self.key = key
        self.value = value
        self.priority = priority
        self.left = left
        self.right = right
        # Cache size for O(1) length queries and efficient rank/select
        self.size = 1 + (left.size if left else 0) + (right.size if right else 0)


class Treap(Generic[K, V]):
    """
    A Pythonic immutable treap (tree + heap) data structure.
    
    Features:
    - Immutable: all operations return new treaps
    - Supports any comparable type as keys
    - O(log n) expected time for basic operations
    - O(n) sorted iteration
    - Efficient range queries and order statistics
    
    Examples:
        >>> t = Treap()
        >>> t = t.set("apple", 1).set("banana", 2).set("cherry", 3)
        >>> t["banana"]
        2
        >>> "apple" in t
        True
        >>> len(t)
        3
        >>> list(t)  # Iterate keys in sorted order
        ['apple', 'banana', 'cherry']
    """
    
    __slots__ = ('_root',)
    
    def __init__(self, root: Optional[Node[K, V]] = None):
        self._root = root
    
    # Factory methods
    
    @classmethod
    def from_dict(cls, d: dict[K, V]) -> 'Treap[K, V]':
        """Create a treap from a dictionary"""
        treap = cls()
        for key, value in d.items():
            treap = treap.set(key, value)
        return treap
    
    @classmethod
    def from_pairs(cls, pairs: list[tuple[K, V]]) -> 'Treap[K, V]':
        """Create a treap from key-value pairs"""
        treap = cls()
        for key, value in pairs:
            treap = treap.set(key, value)
        return treap
    
    # Basic operations
    
    def __len__(self) -> int:
        """Return number of items - O(1) with size caching"""
        return self._root.size if self._root else 0
    
    def __bool__(self) -> bool:
        """Check if treap is non-empty"""
        return self._root is not None
    
    def __contains__(self, key: K) -> bool:
        """Check if key exists - O(log n)"""
        node = self._root
        while node:
            if key < node.key:
                node = node.left
            elif key > node.key:
                node = node.right
            else:
                return True
        return False
    
    def __getitem__(self, key: K) -> V:
        """Get value by key - O(log n)"""
        node = self._root
        while node:
            if key < node.key:
                node = node.left
            elif key > node.key:
                node = node.right
            else:
                return node.value
        raise KeyError(key)
    
    def get(self, key: K, default: Optional[V] = None) -> Optional[V]:
        """Get value with default - O(log n)"""
        try:
            return self[key]
        except KeyError:
            return default
    
    def set(self, key: K, value: V, priority: Optional[int] = None) -> 'Treap[K, V]':
        """Set key-value pair, returning new treap - O(log n)"""
        if priority is None:
            priority = random.randint(0, 2**31 - 1)
        
        left, _, right = self._split(self._root, key)
        new_node = Node(key, value, priority, left, right)
        root = self._merge_node(left, new_node, right)
        return Treap(root)
    
    def delete(self, key: K) -> 'Treap[K, V]':
        """Delete key, returning new treap - O(log n)"""
        left, _, right = self._split(self._root, key)
        return Treap(self._join(left, right))
    
    # Min/Max operations
    
    def min_key(self) -> Optional[K]:
        """Return minimum key - O(log n)"""
        if not self._root:
            return None
        node = self._root
        while node.left:
            node = node.left
        return node.key
    
    def max_key(self) -> Optional[K]:
        """Return maximum key - O(log n)"""
        if not self._root:
            return None
        node = self._root
        while node.right:
            node = node.right
        return node.key
    
    def min_item(self) -> Optional[tuple[K, V]]:
        """Return minimum key-value pair - O(log n)"""
        if not self._root:
            return None
        node = self._root
        while node.left:
            node = node.left
        return (node.key, node.value)
    
    def max_item(self) -> Optional[tuple[K, V]]:
        """Return maximum key-value pair - O(log n)"""
        if not self._root:
            return None
        node = self._root
        while node.right:
            node = node.right
        return (node.key, node.value)
    
    # Iteration
    
    def keys(self) -> Generator[K, None, None]:
        """Iterate over keys in sorted order - O(n)"""
        def inorder(node: Optional[Node[K, V]]) -> Generator[K, None, None]:
            if node:
                yield from inorder(node.left)
                yield node.key
                yield from inorder(node.right)
        return inorder(self._root)
    
    def values(self) -> Generator[V, None, None]:
        """Iterate over values in key order - O(n)"""
        def inorder(node: Optional[Node[K, V]]) -> Generator[V, None, None]:
            if node:
                yield from inorder(node.left)
                yield node.value
                yield from inorder(node.right)
        return inorder(self._root)
    
    def items(self) -> Generator[tuple[K, V], None, None]:
        """Iterate over items in sorted order - O(n)"""
        def inorder(node: Optional[Node[K, V]]) -> Generator[tuple[K, V], None, None]:
            if node:
                yield from inorder(node.left)
                yield (node.key, node.value)
                yield from inorder(node.right)
        return inorder(self._root)
    
    def __iter__(self) -> Iterator[K]:
        """Default iteration over keys"""
        return self.keys()
    
    # Range operations
    
    def range(self, start: Optional[K] = None, end: Optional[K] = None,
              inclusive: bool = True) -> Generator[tuple[K, V], None, None]:
        """
        Iterate over items in range [start, end] or [start, end).
        
        Args:
            start: Lower bound (None for unbounded)
            end: Upper bound (None for unbounded)  
            inclusive: Whether end is inclusive
            
        Yields:
            Key-value pairs in the specified range
        """
        def range_iter(node: Optional[Node[K, V]]) -> Generator[tuple[K, V], None, None]:
            if not node:
                return
            
            # Traverse left if needed
            if start is None or node.key > start:
                yield from range_iter(node.left)
            
            # Check if current node is in range
            if (start is None or node.key >= start) and \
               (end is None or (node.key <= end if inclusive else node.key < end)):
                yield (node.key, node.value)
            
            # Traverse right if needed
            if end is None or node.key < end:
                yield from range_iter(node.right)
        
        return range_iter(self._root)
    
    # Order statistics
    
    def select(self, k: int) -> Optional[tuple[K, V]]:
        """
        Return k-th smallest item (0-indexed) - O(log n).
        Returns None if k is out of bounds.
        """
        if not self._root or k < 0 or k >= len(self):
            return None
        
        node = self._root
        while node:
            left_size = node.left.size if node.left else 0
            
            if k < left_size:
                node = node.left
            elif k > left_size:
                k -= left_size + 1
                node = node.right
            else:
                return (node.key, node.value)
        
        return None
    
    def rank(self, key: K) -> Optional[int]:
        """
        Return rank of key (number of keys less than it) - O(log n).
        Returns None if key not found.
        """
        rank = 0
        node = self._root
        
        while node:
            if key < node.key:
                node = node.left
            elif key > node.key:
                rank += 1 + (node.left.size if node.left else 0)
                node = node.right
            else:
                rank += node.left.size if node.left else 0
                return rank
        
        return None
    
    # Set operations
    
    def union(self, other: 'Treap[K, V]') -> 'Treap[K, V]':
        """Union of two treaps - O(m log(n/m + 1))"""
        if not self._root:
            return other
        if not other._root:
            return self
        return Treap(self._union(self._root, other._root))
    
    def intersect(self, other: 'Treap[K, V]') -> 'Treap[K, V]':
        """Intersection of two treaps - O(m log(n/m + 1))"""
        return Treap(self._intersect(self._root, other._root))
    
    def difference(self, other: 'Treap[K, V]') -> 'Treap[K, V]':
        """Difference (items in self but not other) - O(m log(n/m + 1))"""
        return Treap(self._difference(self._root, other._root, True))
    
    # Operator overloads
    
    def __or__(self, other: 'Treap[K, V]') -> 'Treap[K, V]':
        """Union using | operator"""
        return self.union(other)
    
    def __and__(self, other: 'Treap[K, V]') -> 'Treap[K, V]':
        """Intersection using & operator"""
        return self.intersect(other)
    
    def __sub__(self, other: 'Treap[K, V]') -> 'Treap[K, V]':
        """Difference using - operator"""
        return self.difference(other)
    
    def __eq__(self, other: object) -> bool:
        """Check equality"""
        if isinstance(other, Treap):
            return list(self.items()) == list(other.items())
        elif isinstance(other, dict):
            return dict(self.items()) == other
        return False
    
    def __repr__(self) -> str:
        """String representation"""
        if not self:
            return "Treap()"
        items = list(self.items())
        if len(items) > 10:
            display = repr(items[:5])[:-1] + ", ..., " + repr(items[-2:])[1:]
        else:
            display = repr(items)
        return f"Treap({display})"
    
    # Conversion methods
    
    def to_dict(self) -> dict[K, V]:
        """Convert to dictionary"""
        return dict(self.items())
    
    def copy(self) -> 'Treap[K, V]':
        """Return a shallow copy"""
        return Treap(self._root)
    
    # Internal methods (private)
    
    def _split(self, node: Optional[Node[K, V]], key: K) -> \
            Tuple[Optional[Node[K, V]], Optional[Node[K, V]], Optional[Node[K, V]]]:
        """Split treap at key into (left, middle, right)"""
        if not node:
            return None, None, None
        
        if node.key < key:
            left, middle, right = self._split(node.right, key)
            return Node(node.key, node.value, node.priority, node.left, left), middle, right
        elif node.key > key:
            left, middle, right = self._split(node.left, key)
            return left, middle, Node(node.key, node.value, node.priority, right, node.right)
        else:
            return node.left, node, node.right
    
    def _join(self, left: Optional[Node[K, V]], right: Optional[Node[K, V]]) -> Optional[Node[K, V]]:
        """Join two treaps where all keys in left < all keys in right"""
        if not left:
            return right
        if not right:
            return left
        
        if left.priority > right.priority:
            return Node(left.key, left.value, left.priority,
                       left.left, self._join(left.right, right))
        else:
            return Node(right.key, right.value, right.priority,
                       self._join(left, right.left), right.right)
    
    def _merge_node(self, left: Optional[Node[K, V]], middle: Node[K, V],
                    right: Optional[Node[K, V]]) -> Node[K, V]:
        """Merge three parts where left < middle < right"""
        if (not left or left.priority < middle.priority) and \
           (not right or right.priority < middle.priority):
            return Node(middle.key, middle.value, middle.priority, left, right)
        elif not right or (left and left.priority > right.priority):
            return Node(left.key, left.value, left.priority,
                       left.left, self._merge_node(left.right, middle, right))
        else:
            return Node(right.key, right.value, right.priority,
                       self._merge_node(left, middle, right.left), right.right)
    
    def _union(self, a: Optional[Node[K, V]], b: Optional[Node[K, V]]) -> Optional[Node[K, V]]:
        """Union implementation"""
        if not a:
            return b
        if not b:
            return a
        
        if a.priority < b.priority:
            a, b = b, a
        
        left, _, right = self._split(b, a.key)
        return Node(a.key, a.value, a.priority,
                   self._union(a.left, left),
                   self._union(a.right, right))
    
    def _intersect(self, a: Optional[Node[K, V]], b: Optional[Node[K, V]]) -> Optional[Node[K, V]]:
        """Intersection implementation"""
        if not a or not b:
            return None
        
        if a.priority < b.priority:
            a, b = b, a
        
        left, middle, right = self._split(b, a.key)
        
        l = self._intersect(a.left, left)
        r = self._intersect(a.right, right)
        
        if middle:
            return Node(a.key, a.value, a.priority, l, r)
        else:
            return self._join(l, r)
    
    def _difference(self, a: Optional[Node[K, V]], b: Optional[Node[K, V]],
                    subtract_b: bool) -> Optional[Node[K, V]]:
        """Difference implementation"""
        if not a or not b:
            return a if subtract_b else b
        
        if a.priority < b.priority:
            subtract_b = not subtract_b
            a, b = b, a
        
        left, middle, right = self._split(b, a.key)
        
        l = self._difference(a.left, left, subtract_b)
        r = self._difference(a.right, right, subtract_b)
        
        if not middle and subtract_b:
            return Node(a.key, a.value, a.priority, l, r)
        else:
            return self._join(l, r)


# Convenience function
def treap(*pairs: tuple, **kwargs) -> Treap:
    """
    Create a treap from positional pairs and/or keyword arguments.
    
    Examples:
        >>> t = treap((1, "a"), (2, "b"), (3, "c"))
        >>> t = treap(x=10, y=20, z=30)
        >>> t = treap(("a", 1), ("b", 2), x=24, y=25)
    """
    t = Treap()
    for key, value in pairs:
        t = t.set(key, value)
    for key, value in kwargs.items():
        t = t.set(key, value)
    return t