import sys
import os
import time

# Add the parent directory to sys.path so we can find aoc_utils
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import my helper functions
from aoc_utils.pattern_methods import shortest_cycle_length

# To run, go to the folder in the terminal, and enter:
# python <code-filename.py> <input-filename.txt>

def min_instructions(barcode):
    """
    Find the shortest repeating instruction cycle that can produce `barcode`.

    Tests candidate cycle lengths from 1 up to len(barcode), tracking the
    required color for each position (`slot = i % cycle_len`) in `expected`.
    Wildcard '?' characters can match any color, so they are skipped.

    Example trace on "rgbrgbrgb":
      cycle_len = 1: expected starts [None]
        i=0 'r' -> slot 0 -> expected becomes ['r']
        i=1 'g' -> slot 0 != 'r' -> invalid cycle
      cycle_len = 2: expected starts [None, None]
        i=0 'r' -> slot 0 -> ['r', None]
        i=1 'g' -> slot 1 -> ['r', 'g']
        i=2 'b' -> slot 0 != 'r' -> invalid cycle
      cycle_len = 3: expected starts [None, None, None]
        i=0..2 ('r','g','b') -> fills slots 0, 1, 2 -> ['r', 'g', 'b']
        i=3..8 ('r','g','b','r','g','b') -> all match expected[i % 3] -> valid!
    """
    # Slotting in my brand new helper function but keeping the comment and separate method for clarity.
    return shortest_cycle_length(barcode, wildcard="?")

def parse(file_name):
    """Parse input"""
    data = []

    # First just get the stuff out of the file
    with open(file_name) as f:
        for line in f:
            if line != "\n":
                data.append(line.strip())
    
    return data

def part1(data):
    """Solve part 1: for each barcode in the data, find the shortest cycle of instructions and return the total across all."""
    total = 0
    for barcode in data:
        total += min_instructions(barcode)
    return total

def part2(data):
    """Solve part 2: same as part 1 but the newlines should be ignored. Join all the barcodes and run it back."""
    unified_barcode = "".join(data)
    return min_instructions(unified_barcode)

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