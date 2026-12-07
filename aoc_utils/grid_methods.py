def in_bounds(x, y, max_x, max_y, min_x=0, min_y=0):
    """
    Check whether a 2D coordinate (x, y) falls within inclusive bounds.

    :param x: Horizontal coordinate.
    :param y: Vertical coordinate.
    :param max_x: Inclusive maximum x bound.
    :param max_y: Inclusive maximum y bound.
    :param min_x: Inclusive minimum x bound (defaults to 0).
    :param min_y: Inclusive minimum y bound (defaults to 0).
    :return: True if (x, y) is inside the bounds, False otherwise.
    """
    return min_x <= x <= max_x and min_y <= y <= max_y


def find_points(file_name, target_char="#"):
    """
    Find all (x, y) coordinates matching a single target character in a 2D grid.

    Blank lines (after stripping whitespace) are ignored.

    :param file_name: Path to the grid input file.
    :param target_char: Single character to locate in the grid (defaults to "#").
    :return: Dictionary containing:
             - "points": set of (x, y) tuples where grid cell equals target_char
             - "max_x": inclusive maximum x index (0 if grid is empty)
             - "max_y": inclusive maximum y index (0 if grid is empty)
    """
    points = set()
    max_x = -1
    max_y = -1
    row_idx = 0

    with open(file_name, encoding="utf-8") as f:
        for line in f:
            row = line.strip()
            if not row:
                continue

            max_x = max(max_x, len(row) - 1)
            max_y = row_idx

            for x, char in enumerate(row):
                if char == target_char:
                    points.add((x, row_idx))

            row_idx += 1

    return {
        "points": points,
        "max_x": max(0, max_x),
        "max_y": max(0, max_y),
    }


def parse_grid(file_name, include_chars=None):
    """
    Parse a 2D character grid file into a {(x, y): char} mapping and inclusive bounds.

    Blank lines (after stripping whitespace) are ignored.

    :param file_name: Path to the grid input file.
    :param include_chars: Optional collection/iterable of characters to include.
                          If None, all characters in non-blank lines are included.
    :return: Dictionary containing:
             - "grid": dict mapping (x, y) tuples to their character value
             - "max_x": inclusive maximum x index (0 if grid is empty)
             - "max_y": inclusive maximum y index (0 if grid is empty)
    """
    allowed = set(include_chars) if include_chars is not None else None
    grid = {}
    max_x = -1
    max_y = -1
    row_idx = 0

    with open(file_name, encoding="utf-8") as f:
        for line in f:
            row = line.strip()
            if not row:
                continue

            max_x = max(max_x, len(row) - 1)
            max_y = row_idx

            for x, char in enumerate(row):
                if allowed is None or char in allowed:
                    grid[(x, row_idx)] = char

            row_idx += 1

    return {
        "grid": grid,
        "max_x": max(0, max_x),
        "max_y": max(0, max_y),
    }

def orient_point(x, y, k):
    """
    Apply one of the 8 rotations/flips of a square grid to a 2D coordinate (x, y).

    k = 0-3 rotate by 0, 90, 180, 270 degrees; k = 4-7 do the same after a horizontal flip.
    Loop `for k in range(8)` to try every orientation.
    Rotations/flips are about the origin, so add any translation afterward.

    :param x: Horizontal coordinate.
    :param y: Vertical coordinate.
    :param k: Orientation index from 0 to 7.
    :return: Transformed (x, y) tuple.
    """
    if k >= 4:
        x = -x
    for _ in range(k % 4):
        x, y = -y, x
    return x, y
