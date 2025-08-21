#!/usr/bin/env python3
"""
Benchmark tool for comparing treap performance against native Python dict
"""

import sys
import time
import random
import struct
import gc
from collections import OrderedDict
from typing import List, Tuple, Dict, Any
import tracemalloc

# Add parent directory to path to import treap
sys.path.insert(0, '..')
from treap import Treap, Item


class BenchmarkSuite:
    """Benchmark suite for comparing treap and dict performance"""
    
    def __init__(self):
        self.results = []
    
    def format_time(self, seconds: float) -> str:
        """Format time in appropriate units"""
        if seconds < 0.001:
            return f"{seconds * 1_000_000:.2f} μs"
        elif seconds < 1:
            return f"{seconds * 1000:.2f} ms"
        else:
            return f"{seconds:.2f} s"
    
    def format_memory(self, bytes_val: int) -> str:
        """Format memory in appropriate units"""
        if bytes_val < 1024:
            return f"{bytes_val} B"
        elif bytes_val < 1024 * 1024:
            return f"{bytes_val / 1024:.2f} KB"
        elif bytes_val < 1024 * 1024 * 1024:
            return f"{bytes_val / (1024 * 1024):.2f} MB"
        else:
            return f"{bytes_val / (1024 * 1024 * 1024):.2f} GB"
    
    def generate_keys(self, n: int, key_type: str = "sequential") -> List[bytes]:
        """Generate test keys"""
        if key_type == "sequential":
            return [struct.pack('>Q', i) for i in range(n)]
        elif key_type == "random":
            keys = []
            seen = set()
            while len(keys) < n:
                val = random.randint(0, n * 10)
                if val not in seen:
                    seen.add(val)
                    keys.append(struct.pack('>Q', val))
            return keys
        else:
            raise ValueError(f"Unknown key type: {key_type}")
    
    def benchmark_insert(self, n: int, key_type: str = "sequential"):
        """Benchmark insertion performance"""
        keys = self.generate_keys(n, key_type)
        
        # Benchmark treap
        gc.collect()
        treap = Treap()
        start = time.perf_counter()
        for key in keys:
            treap = treap.upsert_random(Item(key, key))
        treap_time = time.perf_counter() - start
        
        # Benchmark dict
        gc.collect()
        d = {}
        start = time.perf_counter()
        for key in keys:
            d[key] = key
        dict_time = time.perf_counter() - start
        
        return {
            "operation": f"Insert {key_type}",
            "n": n,
            "treap_time": treap_time,
            "dict_time": dict_time,
            "treap_ops_per_sec": n / treap_time,
            "dict_ops_per_sec": n / dict_time,
            "ratio": treap_time / dict_time
        }
    
    def benchmark_lookup(self, n: int, hit_rate: float = 1.0):
        """Benchmark lookup performance"""
        keys = self.generate_keys(n, "sequential")
        
        # Build structures
        treap = Treap()
        d = {}
        for key in keys:
            treap = treap.upsert_random(Item(key, key))
            d[key] = key
        
        # Generate lookup keys (mix of hits and misses)
        lookup_keys = []
        for i in range(n):
            if random.random() < hit_rate:
                lookup_keys.append(keys[random.randint(0, n-1)])
            else:
                lookup_keys.append(struct.pack('>Q', n + i))
        
        # Benchmark treap lookups
        gc.collect()
        start = time.perf_counter()
        for key in lookup_keys:
            _ = treap.get(Item(key))
        treap_time = time.perf_counter() - start
        
        # Benchmark dict lookups
        gc.collect()
        start = time.perf_counter()
        for key in lookup_keys:
            _ = d.get(key)
        dict_time = time.perf_counter() - start
        
        return {
            "operation": f"Lookup ({int(hit_rate*100)}% hit)",
            "n": n,
            "treap_time": treap_time,
            "dict_time": dict_time,
            "treap_ops_per_sec": n / treap_time,
            "dict_ops_per_sec": n / dict_time,
            "ratio": treap_time / dict_time
        }
    
    def benchmark_delete(self, n: int):
        """Benchmark deletion performance"""
        keys = self.generate_keys(n, "sequential")
        
        # Build structures
        treap = Treap()
        d = {}
        for key in keys:
            treap = treap.upsert_random(Item(key, key))
            d[key] = key
        
        # Delete half the keys
        delete_keys = keys[:n//2]
        
        # Benchmark treap deletions
        gc.collect()
        start = time.perf_counter()
        for key in delete_keys:
            treap = treap.delete(Item(key))
        treap_time = time.perf_counter() - start
        
        # Benchmark dict deletions
        gc.collect()
        d_copy = d.copy()
        start = time.perf_counter()
        for key in delete_keys:
            del d_copy[key]
        dict_time = time.perf_counter() - start
        
        return {
            "operation": "Delete",
            "n": n // 2,
            "treap_time": treap_time,
            "dict_time": dict_time,
            "treap_ops_per_sec": (n // 2) / treap_time,
            "dict_ops_per_sec": (n // 2) / dict_time,
            "ratio": treap_time / dict_time
        }
    
    def benchmark_iteration(self, n: int):
        """Benchmark iteration performance"""
        keys = self.generate_keys(n, "random")
        
        # Build structures
        treap = Treap()
        d = {}
        for key in keys:
            treap = treap.upsert_random(Item(key, key))
            d[key] = key
        
        # Benchmark treap iteration (in-order)
        gc.collect()
        start = time.perf_counter()
        count = 0
        iter = treap.iterator()
        if iter.first():
            while iter.valid():
                _ = iter.current()
                count += 1
                if not iter.next():
                    break
        treap_time = time.perf_counter() - start
        
        # Benchmark dict iteration (sorted)
        gc.collect()
        start = time.perf_counter()
        count = 0
        for key in sorted(d.keys()):
            _ = d[key]
            count += 1
        dict_time = time.perf_counter() - start
        
        return {
            "operation": "Iteration (sorted)",
            "n": n,
            "treap_time": treap_time,
            "dict_time": dict_time,
            "treap_ops_per_sec": n / treap_time,
            "dict_ops_per_sec": n / dict_time,
            "ratio": treap_time / dict_time
        }
    
    def benchmark_range_query(self, n: int, range_size: float = 0.1):
        """Benchmark range query performance"""
        keys = self.generate_keys(n, "sequential")
        
        # Build structures
        treap = Treap()
        d = {}
        for key in keys:
            treap = treap.upsert_random(Item(key, key))
            d[key] = key
        
        # Define range
        start_idx = int(n * 0.4)
        end_idx = int(n * (0.4 + range_size))
        pivot = keys[start_idx]
        
        # Benchmark treap range query
        gc.collect()
        start = time.perf_counter()
        count = 0
        def visitor(item):
            nonlocal count
            if item.key <= keys[end_idx]:
                count += 1
                return True
            return False
        treap.visit_ascend(Item(pivot), visitor)
        treap_time = time.perf_counter() - start
        
        # Benchmark dict range query (with sorted keys)
        gc.collect()
        start = time.perf_counter()
        count = 0
        sorted_keys = sorted(d.keys())
        for key in sorted_keys:
            if key >= pivot and key <= keys[end_idx]:
                _ = d[key]
                count += 1
            elif key > keys[end_idx]:
                break
        dict_time = time.perf_counter() - start
        
        return {
            "operation": f"Range query ({int(range_size*100)}%)",
            "n": count,
            "treap_time": treap_time,
            "dict_time": dict_time,
            "treap_ops_per_sec": count / treap_time if treap_time > 0 else 0,
            "dict_ops_per_sec": count / dict_time if dict_time > 0 else 0,
            "ratio": treap_time / dict_time if dict_time > 0 else 0
        }
    
    def benchmark_set_operations(self, n: int, operation: str = "union"):
        """Benchmark set operations (union, intersect, subtract)"""
        # Generate two overlapping sets of keys
        keys_a = self.generate_keys(n, "sequential")
        keys_b = self.generate_keys(n // 2, "sequential")
        # Add some unique keys to b
        for i in range(n // 2, n):
            keys_b.append(struct.pack('>Q', i + n // 4))
        
        # Build treaps
        treap_a = Treap()
        treap_b = Treap()
        for key in keys_a:
            treap_a = treap_a.upsert_random(Item(key, key))
        for key in keys_b:
            treap_b = treap_b.upsert_random(Item(key, key))
        
        # Build sets
        set_a = set(keys_a)
        set_b = set(keys_b)
        
        # Benchmark based on operation
        if operation == "union":
            # Treap union
            gc.collect()
            start = time.perf_counter()
            result = treap_a.union(treap_b)
            treap_time = time.perf_counter() - start
            
            # Set union
            gc.collect()
            start = time.perf_counter()
            result = set_a | set_b
            set_time = time.perf_counter() - start
            
        elif operation == "intersect":
            # Treap intersect
            gc.collect()
            start = time.perf_counter()
            result = treap_a.intersect(treap_b)
            treap_time = time.perf_counter() - start
            
            # Set intersection
            gc.collect()
            start = time.perf_counter()
            result = set_a & set_b
            set_time = time.perf_counter() - start
            
        elif operation == "subtract":
            # Treap subtract
            gc.collect()
            start = time.perf_counter()
            result = treap_a.subtract(treap_b)
            treap_time = time.perf_counter() - start
            
            # Set difference
            gc.collect()
            start = time.perf_counter()
            result = set_a - set_b
            set_time = time.perf_counter() - start
        
        return {
            "operation": f"Set {operation}",
            "n": n,
            "treap_time": treap_time,
            "set_time": set_time,
            "treap_ops_per_sec": 1 / treap_time if treap_time > 0 else 0,
            "set_ops_per_sec": 1 / set_time if set_time > 0 else 0,
            "ratio": treap_time / set_time if set_time > 0 else 0
        }
    
    def benchmark_memory(self, n: int):
        """Benchmark memory usage"""
        keys = self.generate_keys(n, "sequential")
        
        # Measure treap memory
        gc.collect()
        tracemalloc.start()
        treap = Treap()
        for key in keys:
            treap = treap.upsert_random(Item(key, key))
        treap_snapshot = tracemalloc.take_snapshot()
        treap_memory = sum(stat.size for stat in treap_snapshot.statistics('lineno'))
        tracemalloc.stop()
        
        # Measure dict memory
        gc.collect()
        tracemalloc.start()
        d = {}
        for key in keys:
            d[key] = key
        dict_snapshot = tracemalloc.take_snapshot()
        dict_memory = sum(stat.size for stat in dict_snapshot.statistics('lineno'))
        tracemalloc.stop()
        
        return {
            "operation": "Memory usage",
            "n": n,
            "treap_memory": treap_memory,
            "dict_memory": dict_memory,
            "ratio": treap_memory / dict_memory if dict_memory > 0 else 0
        }
    
    def print_results(self, results: List[Dict[str, Any]]):
        """Print benchmark results in a formatted table"""
        print("\n" + "=" * 100)
        print(f"{'Operation':<25} {'N':<10} {'Treap':<15} {'Compare':<15} {'Ratio':<10} {'Treap ops/s':<15} {'Compare ops/s':<15}")
        print("-" * 100)
        
        for r in results:
            if "treap_memory" in r:
                # Memory benchmark
                print(f"{r['operation']:<25} {r['n']:<10} "
                      f"{self.format_memory(r['treap_memory']):<15} "
                      f"{self.format_memory(r['dict_memory']):<15} "
                      f"{r['ratio']:.2f}x")
            elif "set_time" in r:
                # Set operation benchmark
                print(f"{r['operation']:<25} {r['n']:<10} "
                      f"{self.format_time(r['treap_time']):<15} "
                      f"{self.format_time(r['set_time']):<15} "
                      f"{r['ratio']:.2f}x{'':<10} "
                      f"{r['treap_ops_per_sec']:.0f}{'':<15} "
                      f"{r['set_ops_per_sec']:.0f}")
            else:
                # Time benchmark against dict
                print(f"{r['operation']:<25} {r['n']:<10} "
                      f"{self.format_time(r['treap_time']):<15} "
                      f"{self.format_time(r['dict_time']):<15} "
                      f"{r['ratio']:.2f}x{'':<10} "
                      f"{r['treap_ops_per_sec']:.0f}{'':<15} "
                      f"{r['dict_ops_per_sec']:.0f}")
        print("=" * 100)
    
    def run_suite(self, sizes: List[int] = None):
        """Run complete benchmark suite"""
        if sizes is None:
            sizes = [1000, 10000, 100000]
        
        for size in sizes:
            print(f"\n\nBenchmarking with {size:,} items")
            print("=" * 60)
            
            results = []
            
            # Insert benchmarks
            print("Running insert benchmarks...")
            results.append(self.benchmark_insert(size, "sequential"))
            results.append(self.benchmark_insert(size, "random"))
            
            # Lookup benchmarks
            print("Running lookup benchmarks...")
            results.append(self.benchmark_lookup(size, 1.0))
            results.append(self.benchmark_lookup(size, 0.5))
            
            # Delete benchmark
            print("Running delete benchmark...")
            results.append(self.benchmark_delete(size))
            
            # Iteration benchmark
            print("Running iteration benchmark...")
            results.append(self.benchmark_iteration(size))
            
            # Range query benchmark
            print("Running range query benchmarks...")
            results.append(self.benchmark_range_query(size, 0.1))
            results.append(self.benchmark_range_query(size, 0.01))
            
            # Set operation benchmarks
            print("Running set operation benchmarks...")
            results.append(self.benchmark_set_operations(size, "union"))
            results.append(self.benchmark_set_operations(size, "intersect"))
            results.append(self.benchmark_set_operations(size, "subtract"))
            
            # Memory benchmark
            print("Running memory benchmark...")
            results.append(self.benchmark_memory(size))
            
            self.print_results(results)
            
            # Summary
            print(f"\nSummary for {size:,} items:")
            print("-" * 40)
            avg_ratio = sum(r['ratio'] for r in results if 'ratio' in r) / len(results)
            print(f"Average time ratio (treap/dict): {avg_ratio:.2f}x")
            
            # Find best and worst cases
            time_results = [r for r in results if 'treap_time' in r]
            if time_results:
                best = min(time_results, key=lambda x: x['ratio'])
                worst = max(time_results, key=lambda x: x['ratio'])
                print(f"Best case for treap: {best['operation']} ({best['ratio']:.2f}x)")
                print(f"Worst case for treap: {worst['operation']} ({worst['ratio']:.2f}x)")


def main():
    """Main entry point"""
    print("Treap vs Dictionary Performance Benchmark")
    print("=" * 60)
    print("\nThis benchmark compares the performance of an immutable treap")
    print("data structure against Python's native dictionary.")
    print("\nNote: Treap provides additional features like:")
    print("  - Ordered iteration")
    print("  - Range queries")
    print("  - Immutability/persistence")
    print("  - Set operations (union, intersect, subtract)")
    
    suite = BenchmarkSuite()
    
    # Parse command line arguments
    if len(sys.argv) > 1:
        sizes = [int(arg) for arg in sys.argv[1:]]
    else:
        sizes = [1000, 10000, 100000]
    
    suite.run_suite(sizes)
    
    print("\n" + "=" * 60)
    print("Benchmark complete!")
    print("\nInterpretation:")
    print("- Ratio > 1.0 means treap is slower than dict")
    print("- Ratio < 1.0 means treap is faster than dict")
    print("- Treap maintains O(log n) complexity for all operations")
    print("- Dict has O(1) average case but doesn't maintain order")


if __name__ == "__main__":
    main()