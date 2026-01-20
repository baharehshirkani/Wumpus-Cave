from collections import deque
import os
import re
import sys

# Direction setup
directions = ['North', 'East', 'South', 'West']
dir_deltas = {'North': (-1, 0), 'East': (0, 1), 'South': (1, 0), 'West': (0, -1)}
symbol_to_dir = {'<': 'West', '>': 'East', '^': 'North', 'v': 'South'}

# Turn calculator
def turn_to(curr, target):
    ci = directions.index(curr)
    ti = directions.index(target)
    d = (ti - ci) % 4
    if d == 0:
        return []
    if d == 1:
        return ['R']
    if d == 2:
        return ['R', 'R']
    return ['L']

# Portals
def find_portals(grid):
    return [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == 'P']

def portal_dest(pos, portals):
    if len(portals) != 2:
        return None
    return portals[1] if pos == portals[0] else portals[0]

# BFS with portals
def bfs_with_portals(start, goal, grid, portals):
    queue = deque([(start, [])])
    visited = {start}
    while queue:
        (r, c), path = queue.popleft()
        if (r, c) == goal:
            return path
        for dname in directions:
            dr, dc = dir_deltas[dname]
            nr, nc = r + dr, c + dc
            if not (0 <= nr < len(grid) and 0 <= nc < len(grid[0])):
                continue
            cell = grid[nr][nc]
            if cell not in (' ', '<', '>', '^', 'v', 'P'):
                continue
            npos = (nr, nc)
            if cell != 'P':
                if npos not in visited:
                    visited.add(npos)
                    queue.append((npos, path + [(npos, dname)]))
            else:
                dest = portal_dest(npos, portals)
                if dest and dest not in visited:
                    visited.add(dest)
                    queue.append((dest, path + [(npos, dname), (dest, dname)]))
    return []

# Convert path to movement commands, skipping teleport hops
def path_to_commands(path, start_dir):
    commands = []
    curr_dir = start_dir
    i = 0
    while i < len(path):
        pos, dname = path[i]
        commands += turn_to(curr_dir, dname)
        commands.append('M')
        curr_dir = dname
        # detect teleport: next step same dir but non-adjacent
        if i + 1 < len(path) and path[i+1][1] == dname:
            dr = path[i+1][0][0] - pos[0]
            dc = path[i+1][0][1] - pos[1]
            if (dr, dc) != dir_deltas[dname]:
                i += 1
        i += 1
    return commands

# Find starting position and facing direction
def find_start(grid):
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in symbol_to_dir:
                return (r, c), symbol_to_dir[ch]
    raise ValueError("No start symbol found in map")

# Compute reachable cells including portal jumps
def compute_reachable(start, grid, portals):
    visited = {start}
    queue = deque([start])
    allowed = {' ', '<', '>', '^', 'v', 'P'}
    while queue:
        r, c = queue.popleft()
        for dr, dc in dir_deltas.values():
            nr, nc = r + dr, c + dc
            if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]):
                cell = grid[nr][nc]
                if cell in allowed:
                    pos = (nr, nc)
                    if cell == 'P' and len(portals) == 2:
                        dest = portal_dest(pos, portals)
                        if pos not in visited:
                            visited.add(pos)
                            queue.append(pos)
                        if dest and dest not in visited:
                            visited.add(dest)
                            queue.append(dest)
                    else:
                        if pos not in visited:
                            visited.add(pos)
                            queue.append(pos)
    return visited

# Generate traversal commands to visit all reachable whitespace cells
def generate_commands(map_lines, must_visit):
    grid = [list(r) for r in map_lines]
    start, start_dir = find_start(grid)
    portals = find_portals(grid)
    visited = {start}
    curr_pos, curr_dir = start, start_dir
    commands = []

    while must_visit - visited:
        remaining = must_visit - visited
        candidates = []
        for tgt in remaining:
            path = bfs_with_portals(curr_pos, tgt, grid, portals)
            if path:
                candidates.append((path, tgt))
        if not candidates:
            raise ValueError("Unreachable cell detected: cannot complete traversal.")
        path, tgt = min(candidates, key=lambda x: len(x[0]))
        cmds = path_to_commands(path, curr_dir)
        commands += cmds
        for pos, _ in path:
            visited.add(pos)
        curr_pos, curr_dir = path[-1]

    return commands

# Solve problem from a text file and write solution
def solve_problem(file_path):
    with open(file_path, 'r') as f:
        lines = f.read().splitlines()

    # Identify where the grid starts (first line of Xs/spaces/portals)
    map_start = next((i for i, line in enumerate(lines)
                      if re.match(r'^[X <>\^vP]+$', line)), None)
    if map_start is None:
        raise ValueError("No map found in file")

    map_lines = lines[map_start:]
    grid = [list(r) for r in map_lines]

    portals = find_portals(grid)
    start, start_dir = find_start(grid)

    # Cells to visit: all whitespace tiles (and start) that are reachable
    file_visit = {
        (r, c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch in (' ', '<', '>', '^', 'v')
    }
    reachable = compute_reachable(start, grid, portals)
    must_visit = file_visit & reachable

    commands = generate_commands(map_lines, must_visit)

    # Write solution file
    base = os.path.basename(file_path)
    m = re.search(r'problem_([a-z])_(\d+)\.txt', base)
    out_dir = "My_Problem_Solutions"
    os.makedirs(out_dir, exist_ok=True)
    out_file = os.path.join(
        out_dir,
        f"solution_{m.group(1)}_{m.group(2)}.txt" if m else "solution.txt"
    )
    with open(out_file, 'w') as f_out:
        f_out.write(''.join(commands))

    print(f"Written solution to {out_file}")
    return commands

if __name__ == '__main__':
    
    base_dir = 'problems'
    
    for number in range(20):
        number_str = f"{number:02}"
        file_path = os.path.join(base_dir, f"problem_e_{number_str}.txt")
        print(f"Solving: {file_path}")
        solve_problem(file_path)
