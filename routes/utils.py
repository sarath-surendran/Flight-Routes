from collections import deque
from .models import Airport


def in_order_traversal(node, result_list):
    """
    Perform in-order traversal of binary tree.
    
    Args:
        node: Current Airport node
        result_list: List to append nodes to
    """
    if node is None:
        return
    
    # Visit left subtree
    left_child = node.get_left_child()
    if left_child:
        in_order_traversal(left_child, result_list)
    
    # Visit current node
    result_list.append(node)
    
    # Visit right subtree
    right_child = node.get_right_child()
    if right_child:
        in_order_traversal(right_child, result_list)


def get_nth_node_in_subtree(root, direction, n):
    """
    Find the Nth node in a specific subtree using in-order traversal.
    
    Args:
        root: Root Airport node
        direction: 'left' or 'right'
        n: Position to find (1-indexed)
    """
    if direction == 'left':
        subtree_root = root.get_left_child()
    elif direction == 'right':
        subtree_root = root.get_right_child()
    else:
        return None
    
    if not subtree_root:
        return None
    
    # Perform in-order traversal
    nodes = []
    in_order_traversal(subtree_root, nodes)
    
    # Return Nth node if it exists
    if n <= len(nodes) and n > 0:
        return nodes[n - 1]
    
    return None


def find_longest_route():
    """
    Find the airport with the longest duration from its parent.
    """
    # Exclude root nodes (they don't have duration)
    longest = Airport.objects.exclude(
        position='root'
    ).order_by('-duration').first()
    
    return longest


def find_shortest_path_bfs(start_code, end_code):
    """
    Find the shortest path between two airports using Breadth-First Search.
    Considers both parent-child and child-parent connections.
    
    Args:
        start_code: Starting airport code
        end_code: Destination airport code
    """
    try:
        start = Airport.objects.get(code=start_code)
        end = Airport.objects.get(code=end_code)
    except Airport.DoesNotExist:
        return None, None
    
    if start == end:
        return [start], 0
    
    # BFS Queue: (current_node, path_taken, accumulated_duration)
    queue = deque([(start, [start], 0)])
    visited = set([start.id])
    
    while queue:
        current, path, total_duration = queue.popleft()
        
        # Check if we reached the destination
        if current.id == end.id:
            return path, total_duration
        
        # Explore neighbors
        neighbors = []
        
        # Add children (left and right)
        left_child = current.get_left_child()
        right_child = current.get_right_child()
        
        if left_child:
            neighbors.append((left_child, left_child.duration or 0))
        if right_child:
            neighbors.append((right_child, right_child.duration or 0))
        
        # Add parent (going back up the tree)
        if current.parent:
            neighbors.append((current.parent, current.duration or 0))
        
        # Process all neighbors
        for neighbor, edge_duration in neighbors:
            if neighbor.id not in visited:
                visited.add(neighbor.id)
                new_path = path + [neighbor]
                new_duration = total_duration + edge_duration
                queue.append((neighbor, new_path, new_duration))
    
    # No path found
    return None, None


def get_tree_statistics():
    """
    Calculate statistics about the airport tree structure.
    """
    all_airports = Airport.objects.all()
    
    if not all_airports.exists():
        return {
            'total_airports': 0,
            'total_routes': 0,
            'max_depth': 0,
            'leaf_nodes': 0,
            'root_nodes': 0
        }
    
    total = all_airports.count()
    roots = all_airports.filter(position='root')
    max_depth = 0
    leaf_count = 0
    
    for airport in all_airports:
        depth = airport.get_depth()
        if depth > max_depth:
            max_depth = depth
        
        if not airport.has_children():
            leaf_count += 1
    
    return {
        'total_airports': total,
        'total_routes': total - roots.count(),  # Routes are non-root nodes
        'max_depth': max_depth,
        'leaf_nodes': leaf_count,
        'root_nodes': roots.count()
    }

