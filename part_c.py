import os
import re
import copy
def load_map_and_plan(file_path):
    with open(file_path) as f:
        lines = f.read().splitlines()
    plan = lines[1]  # Second line is the plan
    map_lines = lines[2:]  # From third line onward is the map
    grid = [list(row) for row in map_lines]

    start = None
    must_visit = set()
    portals_list = []

    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == 'S':
                start = (r, c)
            elif ch == ' ':
                must_visit.add((r, c))
            elif ch == 'P':
                portals_list.append((r, c))

    portals = {}
    if len(portals_list) == 2:
        a, b = portals_list
        portals[a] = b
        portals[b] = a

    return grid, start, must_visit, portals, plan


def turn(direction, rotation):
    dirs = ['N', 'E', 'S', 'W']
    idx = dirs.index(direction)
    if rotation == 'R':
        return dirs[(idx + 1) % 4]
    elif rotation == 'L':
        return dirs[(idx - 1) % 4]
    return direction


def move(position, direction):
    r, c = position
    moves = {'N': (-1, 0), 'E': (0, 1), 'S': (1, 0), 'W': (0, -1)}
    dr, dc = moves[direction]
    return r + dr, c + dc


def simulate(grid, start, must_visit, portals, direction, plan):
    visited = set()
    r, c = start
    grid[r][c] = ' '  # Mark S as visited white space
    visited.add((r, c))

    pos = (r, c)
    dir_ = direction

    for action in plan:
        if action in 'RL':
            dir_ = turn(dir_, action)
        elif action == 'M':
            new_r, new_c = move(pos, dir_)
            if 0 <= new_r < len(grid) and 0 <= new_c < len(grid[0]):
                ch = grid[new_r][new_c]
                if ch != 'X':  # can't go into wall
                    pos = (new_r, new_c)
                    if pos in portals:
                        pos = portals[pos]  # teleport
                    visited.add(pos)

    all_required = must_visit | {start}
    unvisited = all_required - visited
    return visited >= all_required, unvisited


   


if __name__ == '__main__':
    base_dir = 'problems'
    output_dir = "My_Problem_Solutions"
    directions = {'E': 'East', 'N': 'North', 'W': 'West', 'S': 'South'}

    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    for number in range(20):
        number_str = f"{number:02}"
        file_path = os.path.join(base_dir, f"problem_c_{number_str}.txt")

        grid, start, must_visit, portals, plan = load_map_and_plan(file_path)
        all_unvisited = []

        for dir_char in directions.keys():
            success, unvisited = simulate(copy.deepcopy(grid), start, must_visit, portals, dir_char, plan)
            for coord in unvisited:
                if coord not in all_unvisited:
                    all_unvisited.append(coord)

        output_filename = os.path.join(output_dir, f"solution_c_{number_str}.txt")

        with open(output_filename, 'w') as f_out:
            if all_unvisited:
                f_out.write("BAD PLAN\n")
                for coord in sorted(all_unvisited):
                    f_out.write(f"{coord[1]}, {coord[0]}\n")  # y, x format
            else:
                f_out.write("GOOD PLAN")

        
        


