import sys
import os
import time
import re
import copy
import math

# Add the parent directory to sys.path so we can find aoc_utils
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import my helper functions, if needed
from aoc_utils.span_methods import merge_spans
from aoc_utils.distance_methods import point_to_point_distance as p_dist

# To run, go to the folder in the terminal, and enter:
# python <code-filename.py> <input-filename.txt>

# Don't forget to use `copy.copy(thing)` or `copy.deepcopy(thing)`
# to make changes to a thing without impacting the original version.

def parse(file_name):
    """Parse input"""
    data = {}

    # First just get the stuff out of the file
    with open(file_name) as f:
        for line in f:
            if line != "\n":
                match line:
                    case s if "Seed:" in s:
                        data["seed"] = list(re.findall(r"\w+", s)[1])
                    case s if "start:" in s:
                        data["start"] = int(re.findall(r"\d+", s)[0])
                    case s if "length:" in s:
                        data["length"] = int(re.findall(r"\d+", s)[0])
    
    return data

def part1(data):
    """Solve part 1: naive approach of chop, flip, and add."""
    password = copy.copy(data["seed"])
    start = data["start"]
    length = data["length"]

    N = 0
    while len(password) < (start + length):
        substring = password[N:N*2+1]
        substring_reverse = substring[::-1]
        password.extend(substring_reverse)
        N += 1
        
    return "".join(password[start-1:start+length-1])

def part2(data):
    """Solve part 2 in O(log(start)) arithmetic using closed-form triangular growth."""
    seed = data["seed"]
    start = data["start"] + 100000000000000
    length = data["length"]

    # 1. Warm-up: step until curr_len >= 2 * N + 1 (at most ~len(seed) iterations)
    warmup_steps = []
    curr_len = len(seed)
    N = 0
    while curr_len < 2 * N + 1:
        app_len = max(0, curr_len - N)
        if app_len > 0:
            warmup_steps.append((N, curr_len, app_len))
            curr_len += app_len
        N += 1

    # From N0 onward, every step N appends exact (N + 1) characters
    N0 = N
    L0 = curr_len
    base = N0 * (N0 + 1)

    def trace_index(idx):
        # Jump backward through the quadratic steady-state phase in O(1) per jump
        while idx >= L0:
            disc = 1 + 4 * (base + 2 * (idx - L0))
            step_n = (math.isqrt(disc) - 1) // 2
            s_start = L0 + (step_n - N0) * (step_n + N0 + 1) // 2
            a_len = step_n + 1
            idx = step_n + (a_len - 1 - (idx - s_start))

        # Finish any remaining warm-up steps
        for step_n, old_len, app_len in reversed(warmup_steps):
            if idx >= old_len:
                idx = step_n + (app_len - 1 - (idx - old_len))
        return idx

    return "".join(seed[trace_index(i)] for i in range(start - 1, start - 1 + length))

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