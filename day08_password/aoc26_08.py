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

def _ceil_inv_triangle(m: int) -> int:
    """Smallest integer k >= 1 such that k * (k + 1) // 2 >= m (exact integer math)."""
    # Since k*(k+1)/2 >= m  <=>  8*m <= (2*k + 1)^2 - 1  <=>  (2*k + 1)^2 >= 8*m + 1
    root = math.isqrt(8 * m + 1)
    if root * root < 8 * m + 1:
        root += 1
    return root // 2


def part2(data):
    """Solve part 2: use 1-based inverse triangular folding back into seed."""
    seed_str = "".join(data["seed"])
    seed_len = len(seed_str)
    start = data["start"] + 100000000000000
    length = data["length"]

    def find_char(pos_1based: int) -> str:
        n = pos_1based
        while n > seed_len:
            n -= seed_len
            inv_tri = _ceil_inv_triangle(n)
            tri = inv_tri * (inv_tri + 1) // 2
            n = tri - n + inv_tri
        return seed_str[n - 1]

    return "".join(find_char(i) for i in range(start, start + length))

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