"""
Immutable Treap Data Structure Package

A Pythonic implementation of the treap (tree + heap) data structure that combines
the properties of a binary search tree and a heap for O(log n) expected operations.
"""

from .treap import Treap, Node, treap

__all__ = ['Treap', 'Node', 'treap']
__version__ = '1.0.0'