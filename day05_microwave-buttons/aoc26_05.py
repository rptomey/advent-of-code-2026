import sys
import time
import re
from itertools import chain, product
from collections import deque

# To run, go to the folder in the terminal, and enter:
# python <code-filename.py> <input-filename.txt>

def press_button(current_display, button):
    """
    Apply a calculator button press to `current_display` and return the new display string.

    Treating A and B as numbers...
    [A]: Appends A to the displayed value. 0 overwritten instead.
    [*A]: Multiplies the displayed value by A.
    [/A]: Divides the displayed value by A, rounded down.
    [A->B]: Replaces all instances of A in the displayed value with B.
    [oct]: Replaces the displayed value with the digits of its octal representation.
    [bksp]: Removes the rightmost digit of the displayed value. Empty becomes 0.
    """
    match button:
        case s if "*" in s:
            factor = int(re.search(r"\d", s).group(0))
            return str(int(current_display) * factor)

        case s if "/" in s:
            divisor = int(re.search(r"\d", s).group(0))
            return str(int(current_display) // divisor)

        case s if "->" in s:
            old_digit, new_digit = re.findall(r"\d", s)
            return re.sub(rf"{old_digit}", new_digit, current_display)

        case "[oct]":
            # Note: oct() returns a string with a "0o" prefix
            return oct(int(current_display))[2:]

        case "[bksp]":
            trimmed = current_display[:-1]
            return trimmed if trimmed else "0"

        case s:
            digit = re.search(r"\d", s).group(0)
            return digit if current_display == "0" else current_display + digit

def parse(file_name):
    """Parse input into a list of available microwave buttons."""
    # Assumes a single-line txt file; returns the first non-empty line.
    with open(file_name) as f:
        for line in f:
            cleaned = re.split(r"\s+", line.strip())
            if cleaned:
                return cleaned
    
    return []

def part1(data):
    """Solve part 1: sum the unique numbers that can be produced by up to 3 permutations of button presses."""
    max_presses = 3
    numbers = set()

    # Create a generator to supply permutations to test without hogging memory.
    permutations = chain.from_iterable(product(data, repeat=r) for r in range(1, max_presses+1))

    # Starting from the default display, push the buttons in the permutation and log the result.
    for p in permutations:
        current_display = "0"
        for button in p:
            current_display = press_button(current_display, button)
        numbers.add(int(current_display))
        
    return sum(numbers)

def part2(data):
    """Solve part 2: sum every distinct number reachable from '0' with at most 4-digit displays."""
    visited = {"0"}
    queue = deque(["0"])

    while queue:
        current_display = queue.popleft()

        for button in data:
            candidate = press_button(current_display, button)
            # Exceeding 4 digits leaves the display unchanged.
            next_display = candidate if len(candidate) <= 4 else current_display

            if next_display not in visited:
                visited.add(next_display)
                queue.append(next_display)

    return sum(int(display) for display in visited)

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