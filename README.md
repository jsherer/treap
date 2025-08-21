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

The package provides a Pythonic API that works with any comparable type:

### Basic Operations

```python
from treap import Treap, treap

# Create a new treap
t = Treap()

# Add items
t = t.set("apple", 1)
t = t.set("banana", 2)
t = t.set("cherry", 3)

# Get items (dict-like access)
print(t["apple"])  # 1
print(t.get("date", 0))  # 0 (default)

# Check membership
if "banana" in t:
    print("Found banana!")

# Delete items
t = t.delete("apple")

# Get min/max
print(t.min_key())  # "banana"
print(t.max_key())  # "cherry"
```

### Creation Methods

```python
# From dict
t = Treap.from_dict({"x": 10, "y": 20, "z": 30})

# From pairs
t = Treap.from_pairs([(1, "one"), (2, "two"), (3, "three")])

# Convenience function
t = treap((1, "a"), (2, "b"), (3, "c"))
t = treap(x=10, y=20, z=30)
```

### Set Operations

```python
t1 = treap((1, "a"), (2, "b"), (3, "c"))
t2 = treap((2, "B"), (3, "C"), (4, "D"))

# Union with | operator
t_union = t1 | t2

# Intersection with & operator
t_intersect = t1 & t2

# Difference with - operator
t_diff = t1 - t2
```

### Iteration

```python
t = treap((3, "three"), (1, "one"), (4, "four"), (2, "two"))

# Iterate keys in sorted order
for key in t:
    print(key)  # 1, 2, 3, 4

# Get all keys/values/items
keys = list(t.keys())     # [1, 2, 3, 4]
values = list(t.values())  # ["one", "two", "three", "four"]
items = list(t.items())    # [(1, "one"), (2, "two"), ...]
```

### Range Queries

```python
t = Treap()
for i in range(10):
    t = t.set(i, str(i))

# Get items in range [3, 6]
for key, value in t.range(3, 6):
    print(f"{key}: {value}")

# Exclusive range [3, 6)
for key, value in t.range(3, 6, inclusive=False):
    print(f"{key}: {value}")
```

### Order Statistics

```python
# Get k-th smallest item (0-indexed)
item = t.select(5)  # 6th smallest item

# Get rank of key (number of items less than it)
rank = t.rank(7)  # Number of items < 7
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