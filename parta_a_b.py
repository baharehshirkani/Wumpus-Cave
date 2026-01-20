import os
import re
from collections import deque
from heapq import heappush, heappop


direction_map = {
    '^': 'N',
    '>': 'E',
    'v': 'S',
    '<': 'W'
}

move_map = {
    'N': (0, -1),
    'E': (1, 0),
    'S': (0, 1),
    'W': (-1, 0)
}

directions_order = ['N', 'E', 'S', 'W']

def simulate(pos, direction, walls, white_spaces, portals, checking):
    visited_white_spaces = set()
    curr_pos = pos
    curr_dir = direction

    if curr_pos in white_spaces:
        visited_white_spaces.add(curr_pos)

    for command in checking:
        if command == 'L':
            idx = directions_order.index(curr_dir)
            curr_dir = directions_order[(idx - 1) % 4]
        elif command == 'R':
            idx = directions_order.index(curr_dir)
            curr_dir = directions_order[(idx + 1) % 4]
        elif command == 'M':
            dx, dy = move_map[curr_dir]
            next_pos = (curr_pos[0] + dx, curr_pos[1] + dy)
            if next_pos not in walls:
                curr_pos = next_pos
                if curr_pos in white_spaces:
                    visited_white_spaces.add(curr_pos)
                if curr_pos in portals:
                    other_portal = [p for p in portals if p != curr_pos]
                    if other_portal:
                        curr_pos = other_portal[0]
                        if curr_pos in white_spaces:
                            visited_white_spaces.add(curr_pos)
    return visited_white_spaces, curr_pos, curr_dir


def parse_map_file(file_path):
    with open(file_path, 'r') as f:
        lines = [line.rstrip('\n') for line in f]

    if not lines:
        return

    mode = lines[0]

    if mode == 'CHECK PLAN':
        checking = lines[1]  # movement sequence is on the second line
        map_lines = lines[2:]  # map starts from the third line

    walls = set()
    white_spaces = set()
    portals = []
    start_pos = None
    start_direction = None

    for y, line in enumerate(map_lines):
        for x, char in enumerate(line):
            coord = (x, y)
            if char == 'X':
                walls.add(coord)
            elif char in direction_map:
                start_pos = coord
                start_direction = direction_map[char]
                white_spaces.add(coord)
            elif char == ' ':
                white_spaces.add(coord)
            elif char == 'P':
                portals.append(coord)
            elif char == 'S':
                if not start_pos:
                    start_pos = coord
                    start_direction = None
                    white_spaces.add(coord)

    if not start_pos:
        return

    # Continue with the rest of your logic
    if mode == 'CHECK PLAN':
        total_unseen_union = set()
        orientation_results = {}

        if start_direction is None:
            for test_dir in directions_order:
                visited, final_pos, _ = simulate(start_pos, test_dir, walls, white_spaces, portals, checking)
                unseen = white_spaces - visited
                orientation_results[test_dir] = unseen
                total_unseen_union.update(unseen)

            
        else:
            visited, final_pos, direction = simulate(start_pos, start_direction, walls, white_spaces, portals, checking)
            unseen_spaces = white_spaces - visited

       

    # Save result
    base_name = os.path.basename(file_path)
    match = re.search(r'problem_([a-g])_(\d+)\.txt', base_name)
    if match:
        letter = match.group(1)
        number = match.group(2)
        output_dir = "My_Problem_Solutions/"
        output_filename = os.path.join(output_dir, f"solution_{letter}_{number}.txt")
    else:
        output_filename = "solution_unknown.txt"
    print(output_filename)
    with open(output_filename, 'w') as f_out:
        if mode == 'CHECK PLAN':
            if unseen_spaces:
                f_out.write("BAD PLAN\n")
                for coord in sorted(unseen_spaces):
                    f_out.write(f"{coord[0]}, {coord[1]}\n")
            else:
                f_out.write("GOOD PLAN\n")
        

    

    

if __name__ == '__main__':
    base_path = "problems/"
    
    for letter in ['a', 'b']:
        for number in range(20):
            number_str = f"{number:02}"  # Pads number with zero if needed (e.g., 0 -> '00')
            filename = f"problem_{letter}_{number_str}.txt"
            full_path = base_path + filename
            parse_map_file(full_path)

