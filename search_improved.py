from time import time
import sys
from parser import parse_dimacs_graph

def is_clique(graph, nodes):
    """Check if the given nodes form a clique."""
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            if nodes[j] not in graph[nodes[i]]:
                return False
    return True

def greedy_clique_heuristic(graph):
    """
    Simple greedy heuristic to find initial clique.
    Improvement from Batsyn et al. (2013) - using heuristic for initial solution.
    """
    vertices = list(graph.keys())
    # Sort by degree (descending)
    vertices.sort(key=lambda v: len(graph[v]), reverse=True)
    
    clique = []
    for v in vertices:
        # Check if v connects to all vertices in current clique
        if all(u in graph[v] for u in clique):
            clique.append(v)
    
    return clique

def greedy_coloring(graph, candidates):
    """
    Greedy sequential coloring as in Tomita/Batsyn algorithms.
    Returns: dictionary mapping vertex to color number.
    """
    colors = {}
    for v in candidates:
        # Find smallest color not used by neighbors
        neighbor_colors = {colors[u] for u in graph[v] if u in colors}
        color = 1
        while color in neighbor_colors:
            color += 1
        colors[v] = color
    return colors

def search_max_clique(graph):
    """Enhanced search algorithm with Batsyn et al. improvements."""
    n = len(graph)
    vertices = list(graph.keys())
    
    # ===== IMPROVEMENT: Initial Heuristic Solution =====
    # Batsyn et al. (2013): Use heuristic to get good initial bound
    max_clique = greedy_clique_heuristic(graph)
    print(f"Initial heuristic found clique of size: {len(max_clique)}")
    
    # ===== IMPROVEMENT: Better Heuristic using Coloring =====
    def heuristic(current, remaining):
        """
        Coloring-based upper bound (similar to Tomita/Batsyn).
        Number of colors needed is upper bound on clique size.
        """
        if not remaining:
            return len(current)
        
        # Use greedy coloring to get upper bound
        subgraph = {v: graph[v] & set(remaining) for v in remaining}
        colors = greedy_coloring(subgraph, remaining)
        num_colors = max(colors.values()) if colors else 0
        
        return len(current) + num_colors
    
    # ===== IMPROVEMENT: Initial vertex ordering (Carraghan-Pardalos) =====
    # Sort by minimum degree in induced subgraph
    ordered_vertices = []
    remaining = set(vertices)
    
    while remaining:
        # Find vertex with minimum degree in remaining graph
        min_vertex = min(remaining, 
                        key=lambda v: len(graph[v] & remaining))
        ordered_vertices.append(min_vertex)
        remaining.remove(min_vertex)
    
    ordered_vertices.reverse()  # Process in reverse order
    
    def backtrack(current, remaining, depth=0):
        nonlocal max_clique
        
        # Update max clique if current is better
        if len(current) > len(max_clique):
            max_clique = current[:]
        
        # ===== IMPROVEMENT: Early pruning =====
        # Batsyn et al.: Check bound before loop
        if heuristic(current, remaining) <= len(max_clique):
            return
        
        # ===== IMPROVEMENT: Detect complete clique =====
        # If remaining vertices form a clique, add all and return
        if remaining:
            # Quick check: if |remaining| vertices colored in |remaining| colors, it's a clique
            subgraph = {v: graph[v] & set(remaining) for v in remaining}
            colors = greedy_coloring(subgraph, remaining)
            if colors and max(colors.values()) == len(remaining):
                # All vertices have different colors = complete clique
                candidate_clique = current + remaining
                if len(candidate_clique) > len(max_clique):
                    max_clique = candidate_clique
                return
        
        # ===== IMPROVEMENT: Detect vertices adjacent to all candidates =====
        # Batsyn et al. Proposition 3-4: vertices with unique color are candidates
        if remaining:
            subgraph = {v: graph[v] & set(remaining) for v in remaining}
            colors = greedy_coloring(subgraph, remaining)
            
            # Check vertices with unique colors
            color_counts = {}
            for v, c in colors.items():
                color_counts[c] = color_counts.get(c, 0) + 1
            
            for v in list(remaining):
                if color_counts[colors[v]] == 1:
                    # Check if adjacent to all other remaining vertices
                    if all(u in graph[v] for u in remaining if u != v):
                        # Add to current clique without branching
                        current.append(v)
                        remaining.remove(v)
                        if len(current) > len(max_clique):
                            max_clique = current[:]
        
        # Try adding each remaining vertex
        for i in range(len(remaining)):
            vertex = remaining[i]
            
            # Check if vertex is connected to all vertices in current clique
            can_add = all(neighbor in graph[vertex] for neighbor in current)
            
            if can_add:
                # ===== IMPROVEMENT: Efficient candidate filtering =====
                # Only keep vertices that connect to new vertex
                new_remaining = [v for v in remaining[i+1:] if v in graph[vertex]]
                
                # Simple bound check
                if len(current) + 1 + len(new_remaining) > len(max_clique):
                    backtrack(current + [vertex], new_remaining, depth + 1)
    
    backtrack([], ordered_vertices)
    return max_clique

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python search_enhanced.py <graph_file>")
        sys.exit(1)
    
    filename = sys.argv[1]
    num_vertices, edges = parse_dimacs_graph(filename)
    
    # Convert edges to adjacency list representation
    graph = {i: set() for i in range(1, num_vertices + 1)}
    for u, v in edges:
        graph[u].add(v)
        graph[v].add(u)
        
    start_time = time()

    result = search_max_clique(graph)
    
    end_time = time()
    elapsed_time = end_time - start_time
    print(f"Maximum clique size: {len(result)}")
    print(f"Maximum clique: {sorted(result)}")
    print(f"Time taken: {elapsed_time:.4f} seconds")