"""
Immutable Treap Data Structure

Based on fast set operations on immutable treaps:
http://www.cs.cmu.edu/~scandal/papers/treaps-spaa98.pdf

Copyright (C) 2024 - Python implementation
Original Go implementation:
Copyright (C) 2012 Steve Yen
Copyright (C) 2014 Jordan Sherer <jordan@widefido.com>
"""

import random
from typing import Optional, Callable, Any, Tuple


class Item:
    """Container for key-value pairs"""
    
    def __init__(self, key: bytes, value: Optional[bytes] = None):
        self.key = key
        self.value = value


def default_comparator(a: Item, b: Item) -> int:
    """
    Default comparator for items using byte comparison.
    Returns -1 if a < b, 0 if a == b, 1 if a > b
    """
    if a.key < b.key:
        return -1
    elif a.key > b.key:
        return 1
    else:
        return 0


class Node:
    """Immutable treap node"""
    
    def __init__(self, item: Optional[Item] = None, priority: int = 0, 
                 left: Optional['Node'] = None, right: Optional['Node'] = None):
        self.item = item
        self.priority = priority
        self.left = left
        self.right = right
    
    def init(self, item: Item, priority: int, 
             left: Optional['Node'] = None, right: Optional['Node'] = None) -> 'Node':
        """Initialize node with values and return self for chaining"""
        self.item = item
        self.priority = priority
        self.left = left
        self.right = right
        return self


class NodeStack:
    """Stack implementation for iterator traversal"""
    
    def __init__(self):
        self.stack = []
        self.size = 0
    
    def clear(self):
        """Clear the stack"""
        self.stack = []
        self.size = 0
    
    def push(self, node: Node):
        """Push a node onto the stack"""
        self.stack.append(node)
        self.size += 1
    
    def pop(self) -> Optional[Node]:
        """Pop a node from the stack"""
        if self.size <= 0:
            return None
        node = self.stack.pop()
        self.size -= 1
        return node
    
    def peek(self) -> Optional[Node]:
        """Peek at the top node without removing it"""
        if self.size <= 0:
            return None
        return self.stack[-1]


class Iterator:
    """Iterator for treap traversal"""
    
    def __init__(self, treap: 'Treap'):
        self.treap = treap
        self.stack = NodeStack()
        self.skips = NodeStack()
    
    def first(self) -> bool:
        """Seek to the first item in the treap"""
        current = self.treap.root
        self.stack.clear()
        self.skips.clear()
        
        while current is not None:
            self.stack.push(current)
            current = current.left
        
        return self.stack.peek() is not None
    
    def last(self) -> bool:
        """Seek to the last item in the treap"""
        current = self.treap.root
        self.stack.clear()
        self.skips.clear()
        
        while current is not None:
            self.stack.push(current)
            current = current.right
        
        return self.stack.peek() is not None
    
    def seek(self, target: Item) -> bool:
        """Seek to the target item, or the next largest item if target doesn't exist"""
        self.stack.clear()
        self.skips.clear()
        
        current = self.treap.root
        
        while current is not None:
            c = self.treap.compare(target, current.item)
            if c < 0:
                self.stack.push(current)
                current = current.left
            elif c > 0:
                self.stack.push(current)
                self.skips.push(current)
                current = current.right
            else:
                self.stack.push(current)
                return True
        
        # Pop nodes that are less than target to get "next greatest"
        while self.skips.peek() is not None and self.stack.peek() is not None:
            if self.skips.peek() != self.stack.peek():
                break
            self.skips.pop()
            self.stack.pop()
        
        return self.stack.peek() is not None
    
    def prev(self) -> bool:
        """Move to the previous item"""
        node = self.stack.peek()
        if node is None:
            return False
        
        if node.left is None:
            tn = self.stack.pop()
            while True:
                peek = self.stack.peek()
                if peek is None or peek.left != tn:
                    break
                tn = self.stack.pop()
        else:
            tn = node.left
            while tn is not None:
                self.stack.push(tn)
                tn = tn.right
        
        return self.stack.peek() is not None
    
    def next(self) -> bool:
        """Move to the next item"""
        node = self.stack.peek()
        if node is None:
            return False
        
        if node.right is None:
            tn = self.stack.pop()
            while True:
                peek = self.stack.peek()
                if peek is None or peek.right != tn:
                    break
                tn = self.stack.pop()
        else:
            tn = node.right
            while tn is not None:
                self.stack.push(tn)
                tn = tn.left
        
        return self.stack.peek() is not None
    
    def valid(self) -> bool:
        """Return whether the cursor is pointing to a valid location"""
        return self.stack.peek() is not None
    
    def current(self) -> Optional[Item]:
        """Return the current item, if one exists"""
        current = self.stack.peek()
        if current is None:
            return None
        return current.item


class Treap:
    """Immutable treap data structure"""
    
    def __init__(self, compare: Optional[Callable[[Item, Item], int]] = None,
                 alloc: Optional[Callable[[], Node]] = None,
                 root: Optional[Node] = None):
        self.compare = compare or default_comparator
        self.alloc = alloc or Node
        self.root = root
    
    def get_root(self) -> Optional[Node]:
        """Return the root node"""
        return self.root
    
    def min(self) -> Optional[Item]:
        """Return the smallest item from the treap"""
        n = self.root
        if n is None:
            return None
        
        while n.left is not None:
            n = n.left
        return n.item
    
    def max(self) -> Optional[Item]:
        """Return the largest item from the treap"""
        n = self.root
        if n is None:
            return None
        
        while n.right is not None:
            n = n.right
        return n.item
    
    def get(self, target: Item) -> Optional[Item]:
        """Get an item from the treap, if it exists"""
        n = self.root
        while n is not None:
            c = self.compare(target, n.item)
            if c < 0:
                n = n.left
            elif c > 0:
                n = n.right
            else:
                return n.item
        return None
    
    def upsert(self, item: Item, priority: int) -> 'Treap':
        """Insert or update an item with given priority, returning new treap"""
        # Split the treap (ignoring existing item)
        left, _, right = self._split(self.root, item)
        
        # Union the two treaps
        r = self._union(left, right)
        
        # Then union the new node into the treap
        r = self._union(r, self.alloc().init(item, priority, None, None))
        
        return Treap(self.compare, self.alloc, r)
    
    def upsert_random(self, item: Item) -> 'Treap':
        """Upsert with a random priority"""
        return self.upsert(item, random.randint(0, 2**31 - 1))
    
    def delete(self, target: Item) -> 'Treap':
        """Delete an item from the treap if it exists"""
        left, _, right = self._split(self.root, target)
        return Treap(self.compare, self.alloc, self._join(left, right))
    
    def copy(self) -> 'Treap':
        """Return a copy of the current treap"""
        return Treap(self.compare, self.alloc, self.root)
    
    def union(self, other: 'Treap') -> 'Treap':
        """Union two treaps to create a new treap"""
        return Treap(self.compare, self.alloc, self._union(self.root, other.root))
    
    def intersect(self, other: 'Treap') -> 'Treap':
        """Intersect two treaps to create a new treap"""
        return Treap(self.compare, self.alloc, self._intersect(self.root, other.root))
    
    def subtract(self, other: 'Treap') -> 'Treap':
        """Subtract two treaps to create a new treap"""
        return Treap(self.compare, self.alloc, self._diff(self.root, other.root, True))
    
    def visit_ascend(self, pivot: Item, visitor: Callable[[Item], bool]):
        """Visit items greater-than-or-equal to the pivot"""
        self._visit_ascend(self.root, pivot, visitor)
    
    def _visit_ascend(self, n: Optional[Node], pivot: Item, 
                      visitor: Callable[[Item], bool]) -> bool:
        """Internal recursive visit implementation"""
        if n is None:
            return True
        
        if self.compare(pivot, n.item) <= 0:
            if not self._visit_ascend(n.left, pivot, visitor):
                return False
            if not visitor(n.item):
                return False
        
        return self._visit_ascend(n.right, pivot, visitor)
    
    def _split(self, n: Optional[Node], s: Item) -> Tuple[Optional[Node], Optional[Node], Optional[Node]]:
        """
        Split a treap into two treaps based on split item s.
        Returns (left, middle, right) where:
        - left has items < s
        - middle is the node with item s (or None)
        - right has items > s
        """
        if n is None:
            return None, None, None
        
        c = self.compare(n.item, s)
        if c < 0:
            left, middle, right = self._split(n.right, s)
            return self.alloc().init(n.item, n.priority, n.left, left), middle, right
        elif c > 0:
            left, middle, right = self._split(n.left, s)
            return left, middle, self.alloc().init(n.item, n.priority, right, n.right)
        else:
            return n.left, n, n.right
    
    def _join(self, this: Optional[Node], that: Optional[Node]) -> Optional[Node]:
        """Join two treaps assuming all items in 'this' are < items in 'that'"""
        if this is None:
            return that
        if that is None:
            return this
        
        if this.priority < that.priority:
            return self.alloc().init(
                this.item, this.priority,
                this.left, self._join(this.right, that)
            )
        else:
            return self.alloc().init(
                that.item, that.priority,
                self._join(this, that.left), that.right
            )
    
    def _union(self, this: Optional[Node], that: Optional[Node]) -> Optional[Node]:
        """Union two treaps into one rooted at the highest priority"""
        if this is None:
            return that
        if that is None:
            return this
        
        if this.priority < that.priority:
            this, that = that, this
        
        left, _, right = self._split(that, this.item)
        
        return self.alloc().init(
            this.item, this.priority,
            self._union(this.left, left),
            self._union(this.right, right)
        )
    
    def _intersect(self, this: Optional[Node], that: Optional[Node]) -> Optional[Node]:
        """Intersect two treaps into one rooted at the highest priority"""
        if this is None or that is None:
            return None
        
        if this.priority < that.priority:
            this, that = that, this
        
        left, middle, right = self._split(that, this.item)
        
        l = self._intersect(this.left, left)
        r = self._intersect(this.right, right)
        
        if middle is None:
            return self._join(l, r)
        else:
            return self.alloc().init(this.item, this.priority, l, r)
    
    def _diff(self, this: Optional[Node], that: Optional[Node], subtract_that: bool) -> Optional[Node]:
        """Subtract two treaps into one rooted at the highest priority"""
        if this is None or that is None:
            if subtract_that:
                return this
            else:
                return that
        
        if this.priority < that.priority:
            subtract_that = not subtract_that
            this, that = that, this
        
        left, middle, right = self._split(that, this.item)
        
        l = self._diff(this.left, left, subtract_that)
        r = self._diff(this.right, right, subtract_that)
        
        # Keep this if no dup and subtract that
        if middle is None and subtract_that:
            return self.alloc().init(this.item, this.priority, l, r)
        else:
            return self._join(l, r)
    
    def iterator(self) -> Iterator:
        """Create a new iterator for this treap"""
        return Iterator(self)