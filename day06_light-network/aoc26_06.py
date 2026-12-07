import sys
import os
import time
import re
import networkx as nx

# Add the parent directory to sys.path so we can find aoc_utils
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import my helper functions, if needed
from aoc_utils.grid_methods import orient_point

# To run, go to the folder in the terminal, and enter:
# python <code-filename.py> <input-filename.txt>

def _grid_coords(G):
    """
    Assign integer grid coordinates (gx, gy) to every light.
    On a grid, shortest-path distance == Manhattan distance, so distances
    from one corner and an adjacent corner pin down each light's position.
    """
    corners = [n for n in G.nodes if G.degree(n) == 2]
    origin = corners[0]
    from_origin = nx.single_source_shortest_path_length(G, origin)

    # The nearest other corner shares an edge of the grid with the origin
    side_corner = min(corners[1:], key=from_origin.get)
    width = from_origin[side_corner]
    from_side = nx.single_source_shortest_path_length(G, side_corner)

    # d0 = gx + gy  and  d1 = (width - gx) + gy
    return {
        n: ((from_origin[n] - from_side[n] + width) // 2,
            (from_origin[n] + from_side[n] - width) // 2)
        for n in G.nodes
    }

def parse(file_name):
    """Parse input: the Graph can be used for both parts so build it once."""
    data = {}

    # First just get the stuff out of the file
    with open(file_name) as f:
        for line in f:
            if line != "\n":
                details = line.split("-")
                light = details[0]
                connections = re.findall(r"\d+", details[1])
                data[light] = connections

    G = nx.Graph()
    for node in data.keys():
        for out in data[node]:
            G.add_edge(node, out)
    
    return G

def part1(data):
    """Solve part 1: find the center of the graph."""
    center = nx.center(data)
    return center[0]

def part2(data):
    """Solve part 2: rotate/flip the grid so lights 1, 2, 3 land on their coords, then locate the target."""
    if os.path.basename(path) == "example.txt":
        known = {"1": (11, 20), "2": (10, 22), "3": (12, 20)}
        target = "7"
    else:
        known = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
        target = "2026"

    coords = _grid_coords(data)

    # Try each of the 8 ways to rotate/flip the grid
    for k in range(8):
        # Anchor light 1 to fix the translation, then check the other anchors line up
        ox, oy = orient_point(*coords["1"], k)
        tx, ty = known["1"][0] - ox, known["1"][1] - oy

        if all(
            (orient_point(*coords[light], k)[0] + tx, orient_point(*coords[light], k)[1] + ty) == pos
            for light, pos in known.items()
        ):
            x, y = orient_point(*coords[target], k)
            return f"{x + tx},{y + ty}"

    return None

def solve(puzzle_input):
    """Solve the puzzle for the given input."""
    solution1 = part1(puzzle_input)
    solution2 = part2(puzzle_input)

    return solution1, solution2

if __name__ == "__main__":
    time_start = time.perf_counter()
    for path in sys.argv[1:]:
        print(f"{path}:")
        puzzle_input = parse(path)
        solutions = solve(puzzle_input)
        print("\n".join(str(solution) for solution in solutions))
        print(f"Solved in {time.perf_counter()-time_start:.5f} seconds")