"""
Test suite for immutable treap implementation
"""

import random
import struct
import unittest
from threading import Thread, Lock
from treap import GoTreap as Treap, Item, GoNode as Node


class TestTreap(unittest.TestCase):
    
    def test_basic_operations(self):
        """Test basic treap operations"""
        x = Treap()
        self.assertIsNotNone(x)
        
        # Test sequence of operations
        tests = [
            ("get", "not-there", -1, "NIL"),
            ("ups", "a", 100, ""),
            ("get", "a", -1, "a"),
            ("ups", "b", 200, ""),
            ("get", "a", -1, "a"),
            ("get", "b", -1, "b"),
            ("ups", "c", 300, ""),
            ("get", "a", -1, "a"),
            ("get", "b", -1, "b"),
            ("get", "c", -1, "c"),
            ("get", "not-there", -1, "NIL"),
            ("ups", "a", 400, ""),
            ("get", "a", -1, "a"),
            ("get", "b", -1, "b"),
            ("get", "c", -1, "c"),
            ("get", "not-there", -1, "NIL"),
            ("del", "a", -1, ""),
            ("get", "a", -1, "NIL"),
            ("get", "b", -1, "b"),
            ("get", "c", -1, "c"),
            ("get", "not-there", -1, "NIL"),
            ("ups", "a", 10, ""),
            ("get", "a", -1, "a"),
            ("get", "b", -1, "b"),
            ("get", "c", -1, "c"),
            ("get", "not-there", -1, "NIL"),
            ("del", "a", -1, ""),
            ("del", "b", -1, ""),
            ("del", "c", -1, ""),
            ("get", "a", -1, "NIL"),
            ("get", "b", -1, "NIL"),
            ("get", "c", -1, "NIL"),
            ("get", "not-there", -1, "NIL"),
        ]
        
        for test_idx, (op, val, pri, exp) in enumerate(tests):
            if op == "get":
                i = x.get(Item(val.encode()))
                if (i is None or i.value is None) and exp != "NIL":
                    self.fail(f"test {test_idx}: on Get, expected: {exp}, got: {i}")
                
                if i is not None and i.value is not None:
                    if i.value.decode() != exp:
                        self.fail(f"test {test_idx}: on Get, expected: {exp}, got: {i.value.decode()}")
            
            elif op == "ups":
                value = None if exp == "NIL" else val.encode()
                x = x.upsert(Item(val.encode(), value), pri)
            
            elif op == "del":
                x = x.delete(Item(val.encode()))
    
    def test_visit(self):
        """Test visit functionality"""
        x = Treap()
        
        # Test empty treap
        visited = []
        x.visit_ascend(Item(b"a"), lambda item: visited.append(item.key.decode()) or True)
        self.assertEqual(visited, [])
        
        # Load data
        for i, s in enumerate(["e", "d", "c", "c", "a", "b", "a"]):
            x = x.upsert(Item(s.encode()), i)
        
        # Test various visit scenarios
        test_cases = [
            ("a", ["a", "b", "c", "d", "e"]),
            ("a1", ["b", "c", "d", "e"]),
            ("b", ["b", "c", "d", "e"]),
            ("b1", ["c", "d", "e"]),
            ("c", ["c", "d", "e"]),
            ("c1", ["d", "e"]),
            ("d", ["d", "e"]),
            ("d1", ["e"]),
            ("e", ["e"]),
            ("f", []),
        ]
        
        for start, expected in test_cases:
            visited = []
            x.visit_ascend(Item(start.encode()), lambda item: visited.append(item.key.decode()) or True)
            self.assertEqual(visited, expected, f"Visit from {start} failed")
        
        # Test min/max
        self.assertEqual(x.min().key.decode(), "a")
        self.assertEqual(x.max().key.decode(), "e")
        
        # Test modifications preserve immutability
        y = x.upsert(Item(b"f"), 1)
        y = y.delete(Item(b"a"))
        y = y.upsert(Item(b"cc"), 2)
        y = y.delete(Item(b"c"))
        
        # Verify y has expected items
        visited = []
        y.visit_ascend(Item(b"a"), lambda item: visited.append(item.key.decode()) or True)
        self.assertEqual(visited, ["b", "cc", "d", "e", "f"])
        
        # Verify x is unchanged
        visited = []
        x.visit_ascend(Item(b"a"), lambda item: visited.append(item.key.decode()) or True)
        self.assertEqual(visited, ["a", "b", "c", "d", "e"])
    
    def test_heap_property(self):
        """Test that heap property is maintained"""
        count = 10000
        tree = Treap()
        
        for i in range(count):
            buf = struct.pack('>Q', i)
            tree = tree.upsert_random(Item(buf))
        
        for i in range(0, count, 2):
            buf = struct.pack('>Q', -i & 0xFFFFFFFFFFFFFFFF)
            tree = tree.upsert_random(Item(buf))
        
        root = tree.get_root()
        if root:
            self._verify_heap_property(root, root.priority)
    
    def _verify_heap_property(self, node: Node, parent_priority: int):
        """Verify heap property recursively"""
        self.assertLessEqual(node.priority, parent_priority,
                           f"node.priority = {node.priority}, want <= {parent_priority}")
        if node.left:
            self._verify_heap_property(node.left, node.priority)
        if node.right:
            self._verify_heap_property(node.right, node.priority)
    
    def test_immediate_consistency(self):
        """Test immediate consistency after upsert"""
        count = 10000
        tree = Treap()
        
        for i in range(count):
            buf = struct.pack('>Q', i)
            buf2 = struct.pack('>Q', i)
            tree = tree.upsert_random(Item(buf, buf2))
            
            item = tree.get(Item(buf))
            self.assertEqual(item.value, buf2,
                           f"expected v = {buf2}, got {item.value}")
    
    def test_upsert(self):
        """Test upsert replaces values"""
        tree = Treap()
        
        t2 = tree.upsert_random(Item(b"a", b"a"))
        item2 = t2.get(Item(b"a"))
        self.assertEqual(item2.value, b"a")
        
        t3 = t2.upsert_random(Item(b"a", b"b"))
        item3 = t3.get(Item(b"a"))
        self.assertEqual(item3.value, b"b")
        
        t4 = t3.upsert_random(Item(b"a", b"c"))
        item4 = t4.get(Item(b"a"))
        self.assertEqual(item4.value, b"c")
    
    def test_iterator(self):
        """Test iterator functionality"""
        x = Treap()
        count = 10000
        
        for i in range(count):
            buf = struct.pack('>Q', i)
            x = x.upsert_random(Item(buf))
        
        iter = x.iterator()
        
        # Test first
        self.assertTrue(iter.first())
        self.assertTrue(iter.valid())
        first = struct.unpack('>Q', iter.current().key)[0]
        self.assertEqual(first, 0)
        
        # Test last
        self.assertTrue(iter.last())
        last = struct.unpack('>Q', iter.current().key)[0]
        self.assertEqual(last, count - 1)
        
        # Test forward iteration
        i = 0
        iter.first()
        while iter.valid():
            j = struct.unpack('>Q', iter.current().key)[0]
            self.assertEqual(j, i, f"expected i={i}, got j={j}")
            i += 1
            if not iter.next():
                break
        self.assertEqual(i, count)
        
        # Test backward iteration
        i = count - 1
        iter.last()
        while iter.valid():
            j = struct.unpack('>Q', iter.current().key)[0]
            self.assertEqual(j, i, f"expected i={i}, got j={j}")
            i -= 1
            if not iter.prev():
                break
        self.assertEqual(i, -1)
        
        # Test seek
        mid = count // 2
        buf = struct.pack('>Q', mid)
        self.assertTrue(iter.seek(Item(buf)))
        j = struct.unpack('>Q', iter.current().key)[0]
        self.assertEqual(j, mid)
    
    def test_union(self):
        """Test union operation"""
        count = 1000
        
        a = Treap()
        b = Treap()
        c = Treap()
        
        # Build a with [1, count/2)
        for i in range(count // 2):
            buf = struct.pack('>Q', i + 1)
            a = a.upsert_random(Item(buf))
        
        # Build b with [0, count)
        for i in range(count):
            buf = struct.pack('>Q', i)
            b = b.upsert_random(Item(buf))
        
        # Build c with [2, count/2 + 2)
        for i in range(count // 2):
            buf = struct.pack('>Q', i + 2)
            c = c.upsert_random(Item(buf))
        
        d = a.union(b).union(c)
        
        iter = d.iterator()
        
        # Verify first and last
        self.assertTrue(iter.first())
        first = struct.unpack('>Q', iter.current().key)[0]
        self.assertEqual(first, 0)
        
        self.assertTrue(iter.last())
        last = struct.unpack('>Q', iter.current().key)[0]
        self.assertEqual(last, count - 1)
        
        # Verify all elements
        i = 0
        iter.first()
        while iter.valid():
            val = struct.unpack('>Q', iter.current().key)[0]
            self.assertEqual(val, i, f"expected {i}, got {val}")
            i += 1
            if not iter.next():
                break
        self.assertEqual(i, count)
    
    def test_intersect(self):
        """Test intersect operation"""
        count = 1000
        
        a = Treap()
        b = Treap()
        
        # Build a with [0, count/2)
        for i in range(count // 2):
            buf = struct.pack('>Q', i)
            a = a.upsert_random(Item(buf))
        
        # Build b with even numbers [0, count) step 2
        for i in range(0, count, 2):
            buf = struct.pack('>Q', i)
            b = b.upsert_random(Item(buf))
        
        c = a.intersect(b)
        
        iter = c.iterator()
        
        # Count elements
        count_result = 0
        iter.first()
        while iter.valid():
            count_result += 1
            if not iter.next():
                break
        
        self.assertEqual(count_result, count // 2 // 2)
    
    def test_subtract(self):
        """Test subtract operation"""
        count = 1000
        
        a = Treap()
        b = Treap()
        
        # Build a with [0, count/2)
        for i in range(count // 2):
            buf = struct.pack('>Q', i)
            a = a.upsert_random(Item(buf))
        
        # Build b with even numbers [0, count) step 2
        for i in range(0, count, 2):
            buf = struct.pack('>Q', i)
            b = b.upsert_random(Item(buf))
        
        c = a.subtract(b)
        
        iter = c.iterator()
        
        # Verify first element is 1 (first odd)
        self.assertTrue(iter.first())
        first = struct.unpack('>Q', iter.current().key)[0]
        self.assertEqual(first, 1)
        
        # Count elements
        count_result = 0
        iter.first()
        while iter.valid():
            count_result += 1
            if not iter.next():
                break
        
        self.assertEqual(count_result, count // 2 // 2)
    
    def test_snapshot_mutation(self):
        """Test that snapshots are immutable"""
        count = 1000
        tree = Treap()
        
        for i in range(count):
            buf = struct.pack('>Q', i)
            tree = tree.upsert_random(Item(buf, buf))
        
        # Create a copy
        u = tree.copy()
        
        # Delete even numbers from copy
        for i in range(0, count, 2):
            buf = struct.pack('>Q', i)
            u = u.delete(Item(buf))
        
        # Verify original tree is unchanged
        j = 0
        iter = tree.iterator()
        iter.first()
        while iter.valid():
            j += 1
            if not iter.next():
                break
        
        self.assertEqual(j, count, f"j = {j}, want {count}")
    
    def test_concurrency(self):
        """Test concurrent operations (simulated)"""
        lock = Lock()
        tree = Treap()
        
        total = 10000
        keyspace = 10000
        jobs = 10
        
        written = set()
        
        def worker():
            nonlocal tree
            for _ in range(total // jobs):
                vs = f"{random.randint(0, keyspace-1):012d}"
                v = vs.encode()
                with lock:
                    tree = tree.upsert_random(Item(v, v))
                    written.add(vs)
        
        threads = []
        for _ in range(jobs):
            t = Thread(target=worker)
            threads.append(t)
            t.start()
        
        for t in threads:
            t.join()
        
        total_written = len(written)
        
        # Verify all written items are in treap
        count = 0
        iter = tree.iterator()
        iter.first()
        while iter.valid():
            kv = iter.current()
            key_str = kv.key.decode()
            self.assertIn(key_str, written, f"{key_str} found but not written")
            count += 1
            if not iter.next():
                break
        
        self.assertEqual(count, total_written, f"{count} found, {total_written} written")


if __name__ == "__main__":
    unittest.main()