
# **Cleaning The Wumpus Cave**

This repository implements an autonomous vacuum-cleaner robot tasked with exploring and cleaning the classic “Wumpus cave” environment. you give the robot a sequence of commands (turn left, turn right, move forward) and it will traverse the cave, visiting and “cleaning” every reachable cell.There are two main modes of operation, each exposed as a separate command in the codebase :
1. **CHECK PLAN** : Supply a candidate instruction sequence and the map; the checker simulates the robot’s path, reports whether all cleanable cells were visited, and flags any unvisited spots.
2. **FIND PLAN** : The planner automatically searches for a valid command sequence that guarantees full coverage. I will discuss further about the algorithm search that I used.

This repository contains the following files and directories:

1. **part_a_b.py** : The implementation for part a and b
2. **part_c.py** : The implementation for part c
3. **part_d** : The implementation for part d
4. **part_e** : The implementation for part e
5. **part_f** : The implementation for part f
6. **run_beam.sh** : The script for running the part f
7. **example-problems** : The folder containts the example problems 
8. **example-solutions** : The folder contains the example solutions
9. **My_Problem_Solutions** : The folder contains the solution for the problem folder (The solution for Our Task)
10. **my_solutions** : The folder contains the solution for example problem (This file is for my testing)


## PART a and b

This script automates the “CHECK PLAN” phase of our Wumpus-cave vacuum-robot project. it reads the robot’s starting orientation and the candidate instruction sequence.For each command (L, R, M) it simulates turning or moving (including teleporting through portals) and tracks which white cells get visited; any unvisited cells at the end make the plan “BAD,” otherwise it’s “GOOD.”he overall goal is to verify that a given instruction sequence truly covers every reachable cell in the cave—and in part B (the b maps) the additional challenge is correctly detecting and handling those portal teleports so no cell is left unvisited.

## PART c

In this part , for each map it runs four separate simulations—one from each possible starting heading (N, E, S, W)—using helper routines to turn, move forward, and teleport through portals, while marking all visited white cells. Only if all four orientations manage to clean every required cell is the plan deemed GOOD; otherwise it’s labeled BAD PLAN, and the checker writes out, for each heading, the sorted coordinates of the cells that remained unvisited under that orientation.


## PART d 

This script implements the Part D planner: its goal is to automatically generate a sequence of turn‐and‐move commands that drives the vacuum‐robot to visit every open cell in the cave exactly once. It does so by repeatedly picking the nearest unvisited cell (in terms of grid distance), running a BFS from the robot’s current position to that target, and then converting the resulting path into the minimal sequence of left/right rotations plus forward moves. Key algorithmic challenges include maintaining the robot’s changing orientation between BFS calls, efficiently re–planning on each step without re-scanning the entire map from scratch, and avoiding “local‐optimum” traps where the greedy nearest‐neighbor choice later forces costly backtracking or leaves tight corridors unreachable.

## PART e

This “Part E” planner automates full‐coverage traversal in a cave that may include one‐way portals by repeatedly marching the robot to its nearest unvisited clean cell via a portal‐aware breadth‐first search. At each step it:

- **Discovers portals** and weaves them into BFS as instantaneous jumps.
- **Runs a BFS** from the robot’s current position to every remaining target, letting the search enqueue both normal moves and portal teleports.
- **Selects the shortest path**, then emits the minimal turn‐and‐move commands to follow it (using a small turn_to helper to adjust orientation).
- **Marks every visited cell** and repeats until all reachable tiles are cleaned.

The overall goal is guaranteed full coverage with a polynomial‐time greedy strategy, but it must overcome several challenges: keeping track of the robot’s changing heading across successive BFS calls, correctly detecting and skipping the “phantom” steps through portals, pruning unreachable cells so I don’t loop forever, and managing the computational cost of potentially dozens of BFS runs on larger maps.

## PART f 

## Algorithms

### Intelligent Beam Search
This variant maintains a fixed‐size “beam” of the best partial solutions at each depth, ranked by a heuristic (the maximum number of remaining cells any robot still needs to visit). By capping the beam width (e.g. 20 000), it dramatically reduces both **time** and **memory** compared to full A*, since it never expands more than that many states at a time. In practice it finds good—but not guaranteed optimal—plans very quickly on large maps.  
**Pros:**  
- Fast convergence on large maps  
- Controls memory footprint  
**Cons:**  
- May prune away the only solution if beam is too narrow  
- No optimality guarantee

### Progressive Beam Search
Progressive beam search automatically **ramps up** the beam width over successive attempts (e.g. 5 000 → 10 000 → 20 000 → 40 000 → 80 000), each with a fixed maximum depth, until it finds a solution or hits a global time limit. I start with a cheap, narrow beam and only pay the cost of a larger beam when needed.  
**Pros:**  
- More robust than a single beam width  
- Avoids having to guess the “right” beam size  
**Cons:**  
- Restarts duplicate work (some re‐search of earlier levels)  
- Total runtime can exceed a single well‐chosen beam run

### Smart BFS with Pruning
A classical breadth‐first search that guarantees **optimal** plan length by exploring all states level by level, with a global visited set and occasional pruning of states with no progress.  
**Pros:**  
- Finds shortest‐possible command sequences  
- Simple logic, easy to verify correctness  
**Cons:**  
- Frontier size grows exponentially—impractical for medium/large maps  
- High memory usage


**Beam Search Algorithm Explanation**

Beam search is a heuristic search algorithm that explores a search space by maintaining a fixed-size "beam" of the most promising states at each depth level. Unlike breadth-first search (BFS) which explores all possible states at each level, beam search only keeps the top-k most promising candidates (where k is the beam width) based on a heuristic evaluation function. This dramatically reduces memory usage and computational complexity while still finding good solutions, though it's not guaranteed to find the optimal solution since it may prune away paths that could lead to better solutions later.


In my part F implementation, beam search is particularly well-suited for the multi-robot coordination problem because the state space grows exponentially with the number of robots and map size. My algorithm maintains up to 30,000 states at each search depth, where each state represents the positions, directions, and visited cell masks of all four robots. The heuristic function prioritizes states where robots have collectively visited more required cells, specifically using **`get_max_remaining(target_mask)`** to focus on states where even the worst-performing robot has fewer cells left to visit. This ensures balanced progress across all robots rather than having one robot finish while others lag behind.


The key insight that makes beam search effective for this problem is that robot coordination problems have natural pruning opportunities - many different sequences of moves can lead to equivalent states, and the algorithm can discard less promising intermediate states while still maintaining enough diversity in the beam to find solutions. My implementation includes several optimizations like pre-computed hashing, efficient state representation with __slots__, and progressive beam width increases, allowing it to solve complex 20-problem instances that would be intractable with pure BFS due to memory constraints. The beam width of 30,000 strikes a balance between solution quality and computational resources, being wide enough to maintain sufficient search diversity while narrow enough to complete within reasonable time and memory limits.

---

## Assignment Runner Script
The provided run_all_parts.sh is a comprehensive Bash script that automates running all parts of the assignment (A through F). It provides flexible execution options allowing you to run individual parts or all parts together with proper logging and error handling.

- **PROBLEMS_DIR**: where my input maps live,
- **OUTPUT_DIR**: where I want each solution_{letter}_XX.txt written,
- **ALG & BW**: choose the “beam” algorithm with a width of 30 000 for using in part f.

**Setup**

1.  **`chmod +x run_all_parts.sh`** : Make it executable


**Usage Options**
Run Individual Parts: 

1. **Part A and B** :  **`./run_all_parts.sh ab`** 
 Executes **`python3 parta_a_b.py`** which handles both parts A and B together. This runs the basic problem-solving algorithms for the initial assignment parts.

2. **Part C** :  **`./run_all_parts.sh c`** 
 Executes **`python3 part_c.py`** which implements the solution for part C of the assignment.

3. **Part D** :  **`./run_all_parts.sh d`** 
 Executes **`python3 part_d.py`** which implements the solution for part D of the assignment.

4. **Part E** :  **`./run_all_parts.sh e`** 
 Executes **`python3 part_e.py`** which implements the solution for part E of the assignment.


4. **Part F** :  **`./run_all_parts.sh f`** 
Automates solving all twenty problem_f_XX.txt files (00-19) with the beam-search planner. It will:

Loop through problems 00→19
Invoke the planner on each map with **`--algorithm beam --beam-width 30000`**

The beam width of 30,000 was chosen as a compromise—wide enough to avoid missing solutions but not so wide that the process runs out of memory or takes unacceptably long.

