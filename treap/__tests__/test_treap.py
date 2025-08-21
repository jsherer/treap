"""
Test suite for Pythonic treap implementation
"""

import unittest
from treap import Treap, treap


class TestTreap(unittest.TestCase):
    
    def test_basic_operations(self):
        """Test basic treap operations with Pythonic API"""
        # Create empty treap
        t = Treap()
        self.assertEqual(len(t), 0)
        self.assertFalse(t)
        
        # Add items
        t = t.set("apple", 1)
        t = t.set("banana", 2)
        t = t.set("cherry", 3)
        
        # Test len and bool
        self.assertEqual(len(t), 3)
        self.assertTrue(t)
        
        # Test get operations
        self.assertEqual(t["apple"], 1)
        self.assertEqual(t["banana"], 2)
        self.assertEqual(t.get("cherry"), 3)
        self.assertEqual(t.get("date", 0), 0)
        
        # Test contains
        self.assertIn("apple", t)
        self.assertNotIn("date", t)
        
        # Test KeyError
        with self.assertRaises(KeyError):
            _ = t["date"]
        
        # Test delete
        t2 = t.delete("banana")
        self.assertEqual(len(t2), 2)
        self.assertNotIn("banana", t2)
        self.assertIn("banana", t)  # Original unchanged
    
    def test_from_dict(self):
        """Test creating treap from dict"""
        d = {"x": 10, "y": 20, "z": 30}
        t = Treap.from_dict(d)
        
        self.assertEqual(len(t), 3)
        self.assertEqual(t["x"], 10)
        self.assertEqual(t["y"], 20)
        self.assertEqual(t["z"], 30)
        
        # Test to_dict
        self.assertEqual(t.to_dict(), d)
    
    def test_from_pairs(self):
        """Test creating treap from pairs"""
        pairs = [(1, "one"), (2, "two"), (3, "three")]
        t = Treap.from_pairs(pairs)
        
        self.assertEqual(len(t), 3)
        self.assertEqual(t[1], "one")
        self.assertEqual(t[2], "two")
        self.assertEqual(t[3], "three")
    
    def test_convenience_function(self):
        """Test treap() convenience function"""
        # From pairs
        t1 = treap((1, "a"), (2, "b"), (3, "c"))
        self.assertEqual(t1[1], "a")
        self.assertEqual(t1[2], "b")
        
        # From kwargs (string keys)
        t2 = treap(x=10, y=20, z=30)
        self.assertEqual(t2["x"], 10)
        self.assertEqual(t2["y"], 20)
        
        # Mixed with consistent types (all string keys)
        t3 = treap(("a", "alpha"), ("b", "beta"), x="chi", y="upsilon")
        self.assertEqual(len(t3), 4)
        self.assertEqual(t3["a"], "alpha")
        self.assertEqual(t3["x"], "chi")
    
    def test_min_max(self):
        """Test min/max operations"""
        t = treap((5, "five"), (3, "three"), (7, "seven"), (1, "one"), (9, "nine"))
        
        self.assertEqual(t.min_key(), 1)
        self.assertEqual(t.max_key(), 9)
        self.assertEqual(t.min_item(), (1, "one"))
        self.assertEqual(t.max_item(), (9, "nine"))
        
        # Empty treap
        empty = Treap()
        self.assertIsNone(empty.min_key())
        self.assertIsNone(empty.max_key())
    
    def test_iteration(self):
        """Test iteration methods"""
        t = treap((3, "three"), (1, "one"), (4, "four"), (2, "two"))
        
        # Keys in sorted order
        self.assertEqual(list(t.keys()), [1, 2, 3, 4])
        
        # Values in key order
        self.assertEqual(list(t.values()), ["one", "two", "three", "four"])
        
        # Items in sorted order
        self.assertEqual(list(t.items()), [(1, "one"), (2, "two"), (3, "three"), (4, "four")])
        
        # Iteration
        keys = list(t)
        self.assertEqual(keys, [1, 2, 3, 4])
        
        items = list(t.items())
        self.assertEqual(items, [(1, "one"), (2, "two"), (3, "three"), (4, "four")])
    
    def test_range_queries(self):
        """Test range query functionality"""
        t = Treap()
        for i in range(10):
            t = t.set(i, str(i))
        
        # Inclusive range
        self.assertEqual(list(t.range(3, 6, inclusive=True)),
                        [(3, "3"), (4, "4"), (5, "5"), (6, "6")])
        
        # Exclusive range
        self.assertEqual(list(t.range(3, 6, inclusive=False)),
                        [(3, "3"), (4, "4"), (5, "5")])
        
        # Open-ended ranges
        self.assertEqual(list(t.range(7, None)), 
                        [(7, "7"), (8, "8"), (9, "9")])
        
        self.assertEqual(list(t.range(None, 2)),
                        [(0, "0"), (1, "1"), (2, "2")])
    
    def test_set_operations(self):
        """Test set operations with operators"""
        t1 = treap((1, "a"), (2, "b"), (3, "c"))
        t2 = treap((2, "B"), (3, "C"), (4, "D"))
        
        # Union with |
        union = t1 | t2
        self.assertEqual(set(union.keys()), {1, 2, 3, 4})
        # Note: with current implementation, higher priority wins for duplicate keys
        # So we just check that the key exists
        self.assertIn(2, union)
        
        # Intersection with &
        intersect = t1 & t2
        self.assertEqual(set(intersect.keys()), {2, 3})
        
        # Difference with -
        diff = t1 - t2
        self.assertEqual(set(diff.keys()), {1})
        
        diff2 = t2 - t1
        self.assertEqual(set(diff2.keys()), {4})
    
    def test_equality(self):
        """Test equality comparisons"""
        t1 = treap((1, "a"), (2, "b"), (3, "c"))
        t2 = treap((1, "a"), (2, "b"), (3, "c"))
        t3 = treap((1, "a"), (2, "b"))
        
        # Treap equality
        self.assertEqual(t1, t2)
        self.assertNotEqual(t1, t3)
        
        # Dict equality
        d = {1: "a", 2: "b", 3: "c"}
        self.assertEqual(t1, d)
        self.assertNotEqual(t3, d)
    
    def test_immutability(self):
        """Test that operations don't modify original"""
        t1 = treap((1, "a"), (2, "b"))
        t2 = t1.set(3, "c")
        t3 = t2.delete(1)
        
        # Check all are different
        self.assertEqual(len(t1), 2)
        self.assertEqual(len(t2), 3)
        self.assertEqual(len(t3), 2)
        
        # Check contents
        self.assertIn(1, t1)
        self.assertIn(1, t2)
        self.assertNotIn(1, t3)
        
        self.assertNotIn(3, t1)
        self.assertIn(3, t2)
        self.assertIn(3, t3)
    
    def test_string_keys(self):
        """Test with string keys"""
        t = Treap()
        t = t.set("zebra", 26)
        t = t.set("alpha", 1)
        t = t.set("beta", 2)
        t = t.set("gamma", 3)
        
        # Check sorted order
        self.assertEqual(list(t.keys()), ["alpha", "beta", "gamma", "zebra"])
        
        # Range query with strings
        self.assertEqual(list(t.range("beta", "gamma")),
                        [("beta", 2), ("gamma", 3)])
    
    def test_repr(self):
        """Test string representation"""
        # Empty
        t0 = Treap()
        self.assertEqual(repr(t0), "Treap()")
        
        # Small treap
        t1 = treap((1, "a"), (2, "b"), (3, "c"))
        self.assertIn("(1, 'a')", repr(t1))
        self.assertIn("(2, 'b')", repr(t1))
        
        # Large treap (should truncate)
        t2 = Treap()
        for i in range(20):
            t2 = t2.set(i, str(i))
        rep = repr(t2)
        self.assertIn("...", rep)
        self.assertIn("(0, '0')", rep)
        self.assertIn("(19, '19')", rep)


if __name__ == "__main__":
    unittest.main()