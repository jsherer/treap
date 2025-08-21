"""
Immutable Treap Data Structure Package

This package provides both a Go-style API (for compatibility with the 
reference implementation) and a Pythonic API for ease of use.
"""

# Original Go-style API (kept for reference/compatibility)
from .treap import Treap as GoTreap, Item, Node as GoNode, NodeStack, Iterator, default_comparator

# Pythonic API (recommended)
from .pytreap import Treap, Node, treap

__all__ = [
    # Pythonic API (recommended)
    'Treap', 'Node', 'treap',
    # Go-style API (for compatibility)
    'GoTreap', 'Item', 'GoNode', 'NodeStack', 'Iterator', 'default_comparator',
]
__version__ = '1.0.0'