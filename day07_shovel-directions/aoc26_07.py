import sys
import os
import time
import re
import copy
import functools
import numpy as np

# Add the parent directory to sys.path so we can find aoc_utils
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import my helper functions, if needed
from aoc_utils.span_methods import merge_spans
from aoc_utils.distance_methods import point_to_point_distance as p_dist

# To run, go to the folder in the terminal, and enter:
# python <code-filename.py> <input-filename.txt>

# Don't forget to use `copy.copy(thing)` or `copy.deepcopy(thing)`
# to make changes to a thing without impacting the original version.

def _unpack_line(line):
    """
    Pull out and return the critical elements as a dictionary.
    
    pt: the point defined in the line
    coord: (x,y) of the point, if known
    adj: (+x,+y) transformation of the coord, if shift
    cat: category of line read of known|shift|between
    depends: other points referenced
    """
    pt = re.search(r"[A-Z]+", line).group(0)
    details = {
        "coord": tuple(),
        "adj": tuple(),
        "cat": "",
        "depends": []
    }

    match line:
        case s if "is at" in s:
            details["coord"] = tuple(int(n) for n in re.findall(r"\d+", s))
            details["cat"] = "known"
        case s if "between" in s:
            details["cat"] = "between"
            details["depends"] = re.findall(r"[A-Z]+", s)[1:3]
        case s:
            details["adj"] = tuple(int(n) for n in re.findall(r"[+\-]\d+", s))
            details["cat"] = "shift"
            details["depends"] = [re.findall(r"[A-Z]+", s)[1]]

    return pt, details

def _to_equation(pt, details):
    """Turn one parsed instruction into (coeffs, (cx, cy))."""
    match details["cat"]:
        case "known":
            # "A is at 10,20"  →  1·A = (10, 20)
            return {pt: 1}, details["coord"]

        case "shift":
            # "B is +17,-161 from A"  →  B = A + (17, -161)
            #                         →  1·B − 1·A = (17, -161)
            dep = details["depends"][0]
            return {pt: 1, dep: -1}, details["adj"]

        case "between":
            # "D is between E and B"  →  D = (E + B) / 2
            #                         →  2·D − 1·E − 1·B = (0, 0)
            a, b = details["depends"]
            coeffs = {pt: 2}
            coeffs[a] = coeffs.get(a, 0) - 1
            coeffs[b] = coeffs.get(b, 0) - 1
            return coeffs, (0, 0)

def _solve_location(instructions, target):
    """Solve every instruction as a linear system and return target's (x, y)."""
    equations = [_to_equation(pt, details) for pt, details in instructions]

    # Give every name its own column number (0, 1, 2, ...)
    columns = {}
    for coeffs, _ in equations:
        for name in coeffs:
            if name not in columns:
                columns[name] = len(columns)

    # One row per equation, one column per name
    A = np.zeros((len(equations), len(columns)))
    bx = np.zeros(len(equations))
    by = np.zeros(len(equations))

    # Fill in each row from its equation
    for row, (coeffs, (cx, cy)) in enumerate(equations):
        for name, coef in coeffs.items():
            A[row, columns[name]] = coef
        bx[row] = cx
        by[row] = cy

    # Solve A · xs = bx and A · ys = by (same coefficients, different constants)
    xs = np.linalg.lstsq(A, bx, rcond=None)[0]
    ys = np.linalg.lstsq(A, by, rcond=None)[0]

    col = columns[target]
    return (round(xs[col]), round(ys[col]))

def _find_target_location(data, target):
    """
    Using recursion, follow the chain of definitions until we can locate the target.
    """

    @functools.cache
    def resolve(name):
        info = data[name]

        match info["cat"]:
            case "known":
                # Base case: nothing to look up
                return info["coord"]

            case "shift":
                # One dependency. Get its coords, then apply the adjustment.
                dep_x, dep_y = resolve(info["depends"][0])
                adj_x, adj_y = info["adj"]
                return (dep_x + adj_x, dep_y + adj_y)

            case "between":
                # Two dependencies. Get both, then take the midpoint.
                ax, ay = resolve(info["depends"][0])
                bx, by = resolve(info["depends"][1])
                px = (ax + bx) // 2
                py = (ay + by) // 2
                return (px, py)

    # Kick off the recursive search for target.
    return resolve(target)

def parse(file_name):
    """Parse input"""
    data = []

    # First just get the stuff out of the file
    with open(file_name) as f:
        for line in f:
            if line != "\n":
                data.append(_unpack_line(line.strip()))
    
    return data

def part1(data):
    """Solve part 1: follow a chain of directions to find SHOVEL."""
    data_dict = dict(data)
    target_location = _find_target_location(data_dict, "SHOVEL")
    return f"{target_location[0]},{target_location[1]}"

def part2(data):
    """Solve part 2: use linear algebra to find X."""
    target_location = _solve_location(data, "X")
    return f"{target_location[0]},{target_location[1]}"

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