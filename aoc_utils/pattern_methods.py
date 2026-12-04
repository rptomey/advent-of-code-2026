def shortest_cycle_length(seq, wildcard=None):
    """
    Find the shortest repeating cycle length that can generate `seq`.

    Tests candidate cycle lengths from 1 up to len(seq), tracking the
    required element for each position (`slot = i % cycle_len`) in `expected`.
    If `wildcard` is provided, matching elements are skipped (treated as able
    to match any value). Truncated trailing repetitions at the end of `seq`
    are allowed.

    Example 1 — mismatch then match on "rgbrgbrgb":
      cycle_len = 1: expected = [None]
        i=0 'r' -> slot 0 -> ['r']
        i=1 'g' -> slot 0 != 'r' -> invalid
      cycle_len = 2: expected = [None, None]
        i=0 'r' -> slot 0 -> ['r', None]
        i=1 'g' -> slot 1 -> ['r', 'g']
        i=2 'b' -> slot 0 != 'r' -> invalid
      cycle_len = 3: expected = [None, None, None]
        i=0..2 ('r','g','b') -> fills slots 0..2 -> ['r', 'g', 'b']
        i=3..8 ('r','g','b','r','g','b') -> all match expected[i % 3] -> valid (returns 3)

    Example 2 — wildcard + partial final cycle on "?rv":
      cycle_len = 1: i=0 '?' (skip), i=1 'r' -> ['r'], i=2 'v' != 'r' -> invalid
      cycle_len = 2: expected = [None, None]
        i=0 '?' -> skip
        i=1 'r' -> slot 1 -> [None, 'r']
        i=2 'v' -> slot 0 -> ['v', 'r']
        end of seq -> valid (returns 2; repeating ['v', 'r'] gives "vrv...")
    """
    n = len(seq)
    if n == 0:
        return 0

    for cycle_len in range(1, n + 1):
        # Track the required value for each position in a repeating cycle of this length.
        expected = [None] * cycle_len
        valid = True

        for i, item in enumerate(seq):
            # 'If applicable, a wildcard does not constrain the cycle slot.
            if wildcard is not None and item == wildcard:
                continue

            # Map `seq` index `i` to its corresponding position within the cycle.
            slot = i % cycle_len
            if expected[slot] is None:
                expected[slot] = item
            elif expected[slot] != item:
                valid = False
                break

        if valid:
            return cycle_len

    # Worst case: no shorter repeating cycle fits, so the shortest cycle is the full length.
    return n