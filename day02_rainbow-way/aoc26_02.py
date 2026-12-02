import sys
import time

# To run, go to the folder in the terminal, and enter:
# python <code-filename.py> <input-filename.txt>

# Color to integer values for both parts.
FORWARD_RANK = {"r": 1, "o": 2, "y": 3, "g": 4, "b": 5, "v": 6}

def get_waypoint_distance(start_point, end_point):
    """
    Return step distance (1 to 6) moving forward along r -> o -> y -> g -> b -> v.
    v loops around back to r.

    Uses 1-based positions from FORWARD_RANK so end minus start gives the forward
    step count, and adding 6 when < 1 wraps around the 6-color cycle.

    Examples (using FORWARD_RANK: r=1, o=2, y=3, g=4, b=5, v=6):
    r -> o: 2 - 1 = 1 (already >= 1)
    r -> r: 1 - 1 = 0 -> 0 + 6 = 6 (wraps full cycle)
    y -> b: 5 - 3 = 2 (already >= 1)
    b -> y: 3 - 5 = -2 -> -2 + 6 = 4 (wraps past violet to yellow)
    """

    delta = FORWARD_RANK[end_point] - FORWARD_RANK[start_point]

    if delta < 1:
        delta += 6

    return delta

def get_total_distance(waypoints, start="r"):
    """Sum the total step distance across a sequence of waypoints."""
    total = 0
    current = start
    
    for next_waypoint in waypoints:
        total += get_waypoint_distance(current, next_waypoint)
        current = next_waypoint

    return total

def parse(file_name):
    """Parse input into a list of waypoint color characters."""
    # Assumes a single-line txt file; returns the first non-empty line.
    with open(file_name) as f:
        for line in f:
            cleaned = line.strip()
            if cleaned:
                return list(cleaned)
    
    return []

def part1(data):
    """Solve part 1: figure out the distance traveled based on the original waypoint order."""
    return get_total_distance(data, start="r")

def part2(data):
    """
    Solve part 2: figure out the distance traveled based on the maximized waypoint order.
    
    Knowing we start on red and that the max distance is from a point to itself,
    the next longest distance is to the preceding color, and so on, then we really
    just need to always sort the list in a backwards cycle starting from red.

    That is: rvbgyo
    """
    REVERSE_CYCLE = {"r": 1, "v": 2, "b": 3, "g": 4, "y": 5, "o": 6}
    ordered_data = sorted(data, key=REVERSE_CYCLE.get)
    return get_total_distance(ordered_data, start="r")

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