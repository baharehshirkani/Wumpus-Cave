import time
import sys
from collections import deque
import gc
import psutil
import os
from typing import Tuple, Dict, Set, List, Any

# --- Memory tracking utility ---
def get_memory_usage():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / (1024 * 1024)

# --- Optimized state representation ---
class OptimizedState:
    __slots__ = ['positions', 'directions', 'visited_masks', '_hash']
    
    def __init__(self, positions, directions, visited_masks):
        self.positions = positions
        self.directions = directions
        self.visited_masks = visited_masks
        # Pre-calculate hash for significant speedup
        self._hash = hash((self.positions, self.directions, self.visited_masks))
    
    def __hash__(self):
        return self._hash
    
    def __eq__(self, other):
        if not isinstance(other, OptimizedState):
            return False
        return (self.positions == other.positions and 
                self.directions == other.directions and 
                self.visited_masks == other.visited_masks)
    
    def all_visited(self, target_mask):
        return (self.visited_masks[0] == target_mask and 
                self.visited_masks[1] == target_mask and
                self.visited_masks[2] == target_mask and
                self.visited_masks[3] == target_mask)
    
    def get_combined_visited(self):
        return (self.visited_masks[0] | self.visited_masks[1] | 
                self.visited_masks[2] | self.visited_masks[3])
    
    def get_min_remaining(self, target_mask):
        remaining = [bin(target_mask & ~vmask).count('1') for vmask in self.visited_masks]
        return min(remaining)
    
    def get_max_remaining(self, target_mask):
        remaining = [bin(target_mask & ~vmask).count('1') for vmask in self.visited_masks]
        return max(remaining)

# --- Fast grid representation ---
class FastGrid:
    def __init__(self, grid_data):
        self.height = len(grid_data)
        self.width = len(grid_data[0]) if self.height > 0 else 0
        
        # Use sets for O(1) lookup
        self.valid_cells = set()
        self.portals = {}
        self.start = None
        self.must_visit = []
        
        portal_positions = []
        
        for r in range(self.height):
            for c in range(self.width):
                cell = grid_data[r][c]
                if cell != 'X':  # Not a wall
                    self.valid_cells.add((r, c))
                    if cell == 'S':  # Start
                        self.start = (r, c)
                    elif cell == ' ':  # Must visit
                        self.must_visit.append((r, c))
                    elif cell == 'P':  # Portal
                        portal_positions.append((r, c))
        
        # Set up portal connections
        if len(portal_positions) == 2:
            a, b = portal_positions
            self.portals[a] = b
            self.portals[b] = a
    
    def is_valid(self, pos):
        return pos in self.valid_cells

# --- Fast action application ---
def apply_action_fast(state, action, grid, must_visit_indices):
    positions      = state.positions
    directions     = state.directions
    visited_masks  = state.visited_masks

    # Default: moving doesn’t change facing
    new_directions = directions

    # Handle rotations
    if action == 'L':
        new_directions = tuple((d - 1) % 4 for d in directions)
        return OptimizedState(positions, new_directions, visited_masks)
    elif action == 'R':
        new_directions = tuple((d + 1) % 4 for d in directions)
        return OptimizedState(positions, new_directions, visited_masks)

    # At this point action == 'M', and new_directions is still the original directions
    DELTAS = [(-1, 0), (0, 1), (1, 0), (0, -1)]
    new_positions = list(positions)
    new_visited_masks = list(visited_masks)

    for i in range(4):
        r, c = positions[i]
        dr, dc = DELTAS[directions[i]]
        new_pos = (r + dr, c + dc)

        if not grid.is_valid(new_pos):
            continue

        if new_pos in grid.portals:
            new_pos = grid.portals[new_pos]

        new_positions[i] = new_pos

        if new_pos in must_visit_indices:
            idx = must_visit_indices[new_pos]
            new_visited_masks[i] |= (1 << idx)

    return OptimizedState(tuple(new_positions),
                          new_directions,
                          tuple(new_visited_masks))


# --- Intelligent beam search with better heuristics ---
def intelligent_beam_search(grid, beam_width=20000, max_depth=500, print_interval=25):
    start_time = time.time()
    memory_start = get_memory_usage()
    
    # Setup
    must_visit_indices = {pos: i for i, pos in enumerate(grid.must_visit)}
    target_mask = (1 << len(grid.must_visit)) - 1
    total_cells = len(grid.must_visit)
    
    # Initial state
    init_mask = 0
    if grid.start in must_visit_indices:
        init_mask = 1 << must_visit_indices[grid.start]
    
    init_positions = (grid.start, grid.start, grid.start, grid.start)
    init_directions = (0, 1, 2, 3)  # N, E, S, W
    init_masks = (init_mask, init_mask, init_mask, init_mask)
    init_state = OptimizedState(init_positions, init_directions, init_masks)
    
    # Beam: list of (heuristic_score, state, path)
    current_beam = [(init_state.get_max_remaining(target_mask), init_state, "")]
    actions = ['L', 'R', 'M']
    
    # Global seen states to avoid cycles
    global_seen = set()
    
    for depth in range(1, max_depth + 1):
        if not current_beam:
            break
            
        next_beam = []
        
        if depth % print_interval == 0:
            elapsed = time.time() - start_time
            memory_current = get_memory_usage()
            best_progress = min(score for score, _, _ in current_beam)
            
            
            # Garbage collection every so often
            if depth % (print_interval * 4) == 0:
                gc.collect()
        
        # Process current beam
        for _, state, path in current_beam:
            
            # Try each action
            for action in actions:
                new_state = apply_action_fast(state, action, grid, must_visit_indices)
                
                # Skip if no change
                if new_state == state:
                    continue
                
                # Check for solution
                if new_state.all_visited(target_mask):
                    elapsed = time.time() - start_time
                    memory_used = get_memory_usage() - memory_start
                    
                    return path + action
                
                # Create state key for cycle detection
                state_key = (new_state.positions, new_state.directions, new_state.visited_masks)
                
                # Skip if we've seen this exact state before
                if state_key in global_seen:
                    continue
                
                # Add to global seen
                global_seen.add(state_key)
                
                # Calculate heuristic (remaining cells for the worst robot)
                remaining = new_state.get_max_remaining(target_mask)
                
                # Add to next beam
                next_beam.append((remaining, new_state, path + action))
        
        # Sort by heuristic (fewer remaining cells is better) and keep best states
        next_beam.sort(key=lambda x: (x[0], len(x[2])))  # Sort by remaining, then path length
        current_beam = next_beam[:beam_width]
        
        # Clean up global_seen periodically to prevent memory explosion
        if depth % 100 == 0 and len(global_seen) > 500000:
            
            global_seen.clear()
    
    
    return None

# --- Progressive beam search ---
def progressive_beam_search(grid, max_time=300):
    start_time = time.time()
    
    # Try different beam widths
    beam_widths = [5000, 10000, 20000, 40000, 80000]
    max_depths = [200, 300, 400, 500, 600]
    
    for i, (beam_width, max_depth) in enumerate(zip(beam_widths, max_depths)):
        elapsed = time.time() - start_time
        if elapsed > max_time:
        
            break
            
        
        
        result = intelligent_beam_search(grid, beam_width=beam_width, max_depth=max_depth)
        if result:
            return result
        
        # Force garbage collection between attempts
        gc.collect()
    
    return None

# --- BFS with smart pruning (for comparison) ---
def smart_bfs(grid, max_iterations=2000000, print_interval=100000):
    
    start_time = time.time()
    memory_start = get_memory_usage()
    
    # Setup
    must_visit_indices = {pos: i for i, pos in enumerate(grid.must_visit)}
    target_mask = (1 << len(grid.must_visit)) - 1
    total_cells = len(grid.must_visit)
    
    # Initial state
    init_mask = 0
    if grid.start in must_visit_indices:
        init_mask = 1 << must_visit_indices[grid.start]
    
    init_positions = (grid.start, grid.start, grid.start, grid.start)
    init_directions = (0, 1, 2, 3)
    init_masks = (init_mask, init_mask, init_mask, init_mask)
    init_state = OptimizedState(init_positions, init_directions, init_masks)
    
    # BFS queue: (state, path)
    queue = deque([(init_state, "")])
    visited = {init_state}
    
    actions = ['L', 'R', 'M']
    iterations = 0
    
    while queue and iterations < max_iterations:
        iterations += 1
        
        if iterations % print_interval == 0:
            elapsed = time.time() - start_time
            memory_current = get_memory_usage()
            
            
            # Garbage collection
            if iterations % (print_interval * 5) == 0:
                gc.collect()
        
        state, path = queue.popleft()
        
        # Check for solution
        if state.all_visited(target_mask):
            elapsed = time.time() - start_time
            memory_used = get_memory_usage() - memory_start
            
            return path
        
        # Generate successors
        for action in actions:
            new_state = apply_action_fast(state, action, grid, must_visit_indices)
            
            # Skip if no change or already visited
            if new_state == state or new_state in visited:
                continue
            
            visited.add(new_state)
            queue.append((new_state, path + action))
    
    
    return None

# --- Load map ---
def load_map_fast(file_path):
    """Fast map loading"""
    with open(file_path) as f:
        lines = f.read().splitlines()
    
    # Skip first line (metadata)
    grid_data = [list(row) for row in lines[1:]]
    return FastGrid(grid_data)

# --- Main execution ---
if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description="Fast Robot Planner")
    parser.add_argument('file', nargs='?', default='problem_f_08.txt', 
                        help='Path to the problem file')
    parser.add_argument('--algorithm', '-a', 
                        choices=['beam', 'progressive', 'bfs'],
                        default='progressive', 
                        help='Search algorithm to use')
    parser.add_argument('--beam-width', '-b', type=int, default=20000,
                        help='Beam width for beam search')
    parser.add_argument('--max-time', '-t', type=int, default=300,
                        help='Maximum time in seconds')
    args = parser.parse_args()
    
    # Load map
    
    grid = load_map_fast(args.file)
    
    # Run selected algorithm
    start_time = time.time()
    
    if args.algorithm == 'beam':
        plan = intelligent_beam_search(grid, beam_width=args.beam_width, max_depth=500)
    elif args.algorithm == 'bfs':
        plan = smart_bfs(grid, max_iterations=5000000)
    else:  # progressive
        plan = progressive_beam_search(grid, max_time=args.max_time)
    
    total_time = time.time() - start_time
    
    if plan:
        print(plan)
    else:
        print(f"\nNo plan found")
        