# Maximum Clique Solver: Algorithmic Optimization & Graph Coloring

An exploration of algorithmic optimization techniques for the Maximum Clique problem. This project demonstrates how applying advanced heuristics and graph theory concepts can drastically reduce the search space and execution time of an NP-hard problem.

## Overview

The Maximum Clique problem asks for the largest complete subgraph within a given undirected graph. Because the problem is NP-hard, a naive backtracking search will fail to scale on larger instances.

This repository contains a baseline inefficient search algorithm and an aggressively optimized version that implements sophisticated branch-and-bound techniques, vertex ordering, and graph coloring heuristics inspired by Tomita and Batsyn et al.

## Key Optimizations Implemented

The enhanced solver (`search_enhanced.py`) introduces several critical algorithmic improvements over the baseline:

* **Initial Greedy Heuristic:** Establishes a strong initial lower bound by sorting vertices by degree and forming a quick baseline clique, allowing for earlier pruning.
* **Greedy Graph Coloring Bound:** Implements sequential vertex coloring to determine a tight upper bound on potential clique sizes. If the number of required colors plus the current clique size is less than or equal to the best-known clique, the branch is pruned.
* **Carraghan-Pardalos Vertex Ordering:** Sorts vertices dynamically by minimum degree within the induced subgraph to process the most constrained nodes first.
* **Complete Clique Detection:** Identifies if the remaining candidates already form a complete clique (where number of colors equals number of vertices), adding them instantly without further branching.
* **Efficient Candidate Filtering:** Replaces nested loops with highly optimized list comprehensions and set lookups to filter candidates at each depth level.

## Files

* `search.py`: The baseline implementation using naive backtracking and a weak heuristic (`current_size + remaining_count`).
* `search_enhanced.py`: The optimized solver utilizing graph coloring bounds and early pruning techniques.
* `parser.py`: Utility to parse standard DIMACS graph format files.

## Usage

You can run either solver against a DIMACS-formatted graph file:

**Run the baseline solver:**

```bash
python search.py data/your_graph.dimacs

```

**Run the optimized solver:**

```bash
python search_enhanced.py data/your_graph.dimacs

```

Both scripts will output the size of the maximum clique found, the exact vertices composing it, and the total execution time for direct comparison.