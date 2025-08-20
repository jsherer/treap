# Immutable Treap Data Structure

A Python implementation of an immutable treap (tree + heap) data structure, based on the Go reference implementation.

## Overview

A treap is a randomized binary search tree that maintains both:
- **Binary search tree property**: Keys are ordered (left subtree < node < right subtree)
- **Heap property**: Each node has a random priority, with parent priority ≥ child priority

The combination of these properties ensures O(log n) expected time complexity for basic operations while maintaining simplicity of implementation.

This implementation is **immutable** - all operations return new treap instances rather than modifying existing ones, making it thread-safe and suitable for functional programming paradigms.

## Features

- **Basic Operations**: Insert/update (upsert), delete, get, min, max
- **Set Operations**: Union, intersection, subtraction
- **Iteration**: Bidirectional iterator with seek capability
- **Immutability**: All operations preserve existing treaps
- **Thread-Safe**: Due to immutability, safe for concurrent read access
- **Custom Comparators**: Support for custom key comparison functions

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd <repository-directory>

# Install dependencies
make install
```

## Usage

### Basic Operations

```python
from treap import Treap, Item

# Create a new treap
t = Treap()

# Insert/update items
t = t.upsert_random(Item(b"key1", b"value1"))
t = t.upsert_random(Item(b"key2", b"value2"))

# Get an item
item = t.get(Item(b"key1"))
if item:
    print(f"Found: {item.value}")

# Delete an item
t = t.delete(Item(b"key1"))

# Get min/max items
min_item = t.min()
max_item = t.max()
```

### Set Operations

```python
# Create two treaps
t1 = Treap()
t1 = t1.upsert_random(Item(b"a", b"1"))
t1 = t1.upsert_random(Item(b"b", b"2"))

t2 = Treap()
t2 = t2.upsert_random(Item(b"b", b"3"))
t2 = t2.upsert_random(Item(b"c", b"4"))

# Union - combines all items from both treaps
t_union = t1.union(t2)

# Intersection - only items present in both treaps
t_intersect = t1.intersect(t2)

# Subtraction - items in t1 but not in t2
t_diff = t1.subtract(t2)
```

### Iteration

```python
# Create iterator
iter = t.iterator()

# Iterate forward
if iter.first():
    while iter.valid():
        item = iter.current()
        print(f"Key: {item.key}, Value: {item.value}")
        if not iter.next():
            break

# Iterate backward
if iter.last():
    while iter.valid():
        item = iter.current()
        print(f"Key: {item.key}, Value: {item.value}")
        if not iter.prev():
            break

# Seek to specific key or next greater
target = Item(b"target_key")
if iter.seek(target):
    item = iter.current()
    print(f"Found at or after target: {item.key}")
```

### Visiting Items

```python
# Visit all items >= pivot in ascending order
def visitor(item):
    print(f"Visiting: {item.key}")
    return True  # Continue visiting

pivot = Item(b"m")
t.visit_ascend(pivot, visitor)
```

## Testing

Run the test suite:

```bash
make test
```

## Implementation Details

### Time Complexity (Expected)

- **Insert/Delete/Get**: O(log n)
- **Union/Intersection/Subtraction**: O(m log(n/m + 1)) where m ≤ n
- **Min/Max**: O(log n)
- **Iteration**: O(1) per step, O(n) total

### Space Complexity

- **Per Operation**: O(log n) new nodes created
- **Total Structure**: O(n)

### Immutability Benefits

1. **Thread Safety**: Multiple threads can read the same treap safely
2. **Persistence**: Previous versions remain accessible
3. **Undo/Redo**: Easy to implement by keeping references
4. **Debugging**: State changes are explicit and traceable

## Algorithm Reference

The implementation is based on the paper:
["Fast Set Operations Using Treaps"](http://www.cs.cmu.edu/~scandal/papers/treaps-spaa98.pdf)
by Guy E. Blelloch and Margaret Reid-Miller

## License

This Python implementation follows the MIT License from the original Go implementation.

Original Go implementation:
- Copyright (C) 2012 Steve Yen
- Copyright (C) 2014 Jordan Sherer

## Contributing

Contributions are welcome! Please ensure:
1. All tests pass (`make test`)
2. New features include tests
3. Code follows existing style conventions