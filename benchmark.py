"""
Benchmark: Original vs Improved Maximum Clique Algorithm
Usage: python benchmark.py DIMACS 60
"""

import sys
import time
import os
import csv
import signal

class TimeoutError(Exception):
    pass

def timeout_handler(signum, frame):
    raise TimeoutError()

def run_with_timeout(func, graph, timeout):
    """Run algorithm with timeout. Returns (clique_size, time, timed_out)"""
    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(timeout)
    
    start = time.time()
    try:
        result = func(graph)
        signal.alarm(0)
        return len(result), time.time() - start, False
    except TimeoutError:
        signal.alarm(0)
        return None, timeout, True
    except Exception as e:
        signal.alarm(0)
        return None, time.time() - start, True

def round_to_precision(value, decimals=4):
    """Round to specified decimal places, return None if value is None"""
    if value is None:
        return None
    return round(value, decimals)

def benchmark(dimacs_folder, timeout=60):
    """Run benchmark on all .clq files"""
    
    # Find all test files
    files = []
    for root, dirs, filenames in os.walk(dimacs_folder):
        files.extend([os.path.join(root, f) for f in filenames if f.endswith('.clq')])
    files.sort()
    
    if not files:
        print(f"No .clq files found in {dimacs_folder}")
        return
    
    print(f"\n{'='*80}")
    print(f"BENCHMARK: {len(files)} instances, {timeout}s timeout")
    print(f"{'='*80}\n")
    
    # Import algorithms
    from search import search_max_clique as original
    from search_improved import search_max_clique as improved
    from parser import parse_dimacs_graph
    
    results = []
    
    for i, filepath in enumerate(files, 1):
        filename = os.path.basename(filepath)
        print(f"[{i}/{len(files)}] {filename:<30}", end=" ")
        
        # Parse graph
        num_vertices, edges = parse_dimacs_graph(filepath)
        graph = {v: set() for v in range(1, num_vertices + 1)}
        for u, v in edges:
            graph[u].add(v)
            graph[v].add(u)
        
        # Run original
        orig_size, orig_time, orig_timeout = run_with_timeout(original, graph, timeout)
        
        # Run improved  
        impr_size, impr_time, impr_timeout = run_with_timeout(improved, graph, timeout)
        
        # Calculate speedup and time saved with proper precision
        if not orig_timeout and not impr_timeout:
            speedup = round_to_precision(orig_time / impr_time if impr_time > 0 else 0, 2)
            time_saved = round_to_precision(orig_time - impr_time, 4)
            status = "✓"
        elif orig_timeout and not impr_timeout:
            speedup = None
            time_saved = None
            status = "✓ SOLVED!"
        else:
            speedup = None
            time_saved = None
            status = "TIMEOUT"
        
        # Check correctness
        if orig_size and impr_size and orig_size != impr_size:
            status = "✗ WRONG!"
        
        # Print result
        if not orig_timeout and not impr_timeout:
            print(f"{orig_time:6.2f}s → {impr_time:6.2f}s  {speedup:6.2f}x  {status}")
        elif orig_timeout and not impr_timeout:
            print(f"TIMEOUT → {impr_time:6.2f}s          {status}")
        else:
            print(f"TIMEOUT → TIMEOUT          {status}")
        
        # Save result with proper precision for CSV
        results.append({
            'instance': filename,
            'vertices': num_vertices,
            'edges': len(edges),
            'original_time': orig_time if not orig_timeout else None,  # Full precision
            'original_size': orig_size,
            'improved_time': impr_time if not impr_timeout else None,  # Full precision
            'improved_size': impr_size,
            'speedup': speedup,  # 2 decimal places
            'time_saved': time_saved  # 4 decimal places
        })
        
        # Save after each instance
        with open('benchmark_results.csv', 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=results[0].keys())
            writer.writeheader()
            writer.writerows(results)
    
    # Print summary
    print(f"\n{'='*80}")
    both_solved = [r for r in results if r['speedup']]
    if both_solved:
        speedups = [r['speedup'] for r in both_solved]
        times_saved = [r['time_saved'] for r in both_solved if r['time_saved'] is not None]
        print(f"Average speedup: {sum(speedups)/len(speedups):.2f}x")
        print(f"Max speedup: {max(speedups):.2f}x")
        if times_saved:
            print(f"Total time saved: {sum(times_saved):.4f}s")
            print(f"Average time saved: {sum(times_saved)/len(times_saved):.4f}s")
    print(f"Results saved to: benchmark_results.csv")
    print(f"{'='*80}\n")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python benchmark.py <folder> [timeout]")
        print("Example: python benchmark.py DIMACS 60")
        sys.exit(1)
    
    folder = sys.argv[1]
    timeout = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    benchmark(folder, timeout)