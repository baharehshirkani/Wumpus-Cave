from collections import deque
import os
import re
# Direction setup
DIRECTIONS = ['North', 'East', 'South', 'West']
DIR_DELTAS = {
    'North': (-1, 0),
    'East':  (0, 1),
    'South': (1, 0),
    'West':  (0, -1)
}
SYMBOL_TO_DIR = {'<': 'West', '>': 'East', '^': 'North', 'v': 'South'}

# Turn calculator
def turn_to(current_dir, target_dir):
    c_idx = DIRECTIONS.index(current_dir)
    t_idx = DIRECTIONS.index(target_dir)
    diff = (t_idx - c_idx) % 4
    if diff == 0: return []
    if diff == 1: return ['R']
    if diff == 2: return ['R', 'R']
    if diff == 3: return ['L']

# BFS to shortest path
def bfs(start, goal, grid):
    queue = deque([(start, [])])
    visited = set([start])
    while queue:
        (r, c), path = queue.popleft()
        if (r, c) == goal:
            return path
        for dir_name in DIRECTIONS:
            dr, dc = DIR_DELTAS[dir_name]
            nr, nc = r + dr, c + dc
            if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]):
                if (nr, nc) not in visited and grid[nr][nc] in (' ', '<', '>', '^', 'v'):
                    visited.add((nr, nc))
                    queue.append(((nr, nc), path + [((nr, nc), dir_name)]))
    return []

# Convert position path to commands
def path_to_commands(path, start_dir):
    commands = []
    current_dir = start_dir
    for (_, dir_name) in path:
        commands += turn_to(current_dir, dir_name)
        commands.append('M')
        current_dir = dir_name
    return commands

# Detect start position and facing direction
def find_start(grid):
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            if cell in SYMBOL_TO_DIR:
                return (r, c), SYMBOL_TO_DIR[cell]
    raise ValueError("Start symbol (<, >, ^, v) not found in map")

# Main function to call
def generate_commands(map_str, must_visit):
    grid = [list(row) for row in map_str]
    start_pos, start_dir = find_start(grid)

    visited = set([start_pos])
    current_pos = start_pos
    current_dir = start_dir
    commands = []

    while must_visit - visited:
        targets = list(must_visit - visited)
        paths = [(bfs(current_pos, target, grid), target) for target in targets]
        paths = [p for p in paths if p[0]]
        if not paths:
            raise ValueError("Unreachable target cell found")
        path, target = min(paths, key=lambda x: len(x[0]))
        commands += path_to_commands(path, current_dir)
        for (pos, dir_name) in path:
            visited.add(pos)
            current_pos = pos
            current_dir = dir_name

    return commands



if __name__ == '__main__':
    base_dir = "problems"
    output_dir = "My_Problem_Solutions"

    # Ensure the output directory exists
    os.makedirs(output_dir, exist_ok=True)

    for number in range(20):
        number_str = f"{number:02}"
        file_path = os.path.join(base_dir, f"problem_d_{number_str}.txt")

        with open(file_path, 'r') as file:
            lines = file.read().splitlines()

        # Skip first line
        map_from_file = lines[1:]

        # Extract must-visit cells
        must_visit_from_file = set()
        for r, row in enumerate(map_from_file):
            for c, cell in enumerate(row):
                if cell in (' ', '<', '>', '^', 'v'):
                    must_visit_from_file.add((r, c))

        # Generate movement commands
        commands = generate_commands(map_from_file, must_visit_from_file)

        # Prepare output file path
        output_filename = os.path.join(output_dir, f"solution_d_{number_str}.txt")

        # Write to output file
        with open(output_filename, 'w') as f_out:
            f_out.write(''.join(commands))

        print(f"Wrote: {output_filename}")

