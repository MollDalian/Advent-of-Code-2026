from pathlib import Path

# The repeating pattern of waypoint colors. The robot starts at index 0 ("r").
ORDER = "roygbv"


def distance(program: str) -> int:
    """Part 1: total distance when the program is followed in the given order."""
    position = 0  # index in ORDER of the waypoint the robot is on
    total = 0

    for c in program.strip():
        target = ORDER.index(c)
        # Distance forward to the next waypoint of color c, wrapping around the
        # pattern. The modulo gives 0 when we are already on that color, but the
        # robot must move to the *next* one, which is a full cycle away: 6.
        step = (target - position) % 6 or 6
        total += step
        position = target

    return total


def best_distance(program: str) -> int:
    """Part 2: total distance when the instructions are rearranged greedily.

    The order of the instructions doesn't matter, only how many of each color
    there are. At every move we pick the remaining color that is the furthest away.
    """
    # How many instructions are left per color
    left = {
        c: program.strip().count(c) for c in ORDER
    }

    position = 0
    total = 0

    for _ in range(len(program.strip())):
        # Build (distance, color index) for every color that still has instructions
        # left and take the largest. The six possible distances (1..6) are all
        # different, so there are never ties and max() always has a clear winner.
        step, target = max(
            ((ORDER.index(c) - position) % 6 or 6, ORDER.index(c))
            for c in ORDER if left[c] > 0
        )
        # Use up one instruction of the chosen color and move the robot there
        left[ORDER[target]] -= 1
        total += step
        position = target

    return total


# Examples from the puzzle description, part 2
assert best_distance("rybryb") == 32
assert best_distance("vrvbvg") == 33
assert best_distance("groovyyoyo") == 55
assert best_distance("roygbvroygbvroygbv") == 103

# Examples from the puzzle description, part 1
assert distance("obbvb") == 16
assert distance("roygbv") == 11
assert distance("vbgyor") == 30
assert distance("vvvvvv") == 35

# Read the puzzle input that sits next to this script
puzzle_input = Path(__file__).with_name("advent_2026_2_input.txt").read_text()
print(distance(puzzle_input))       # part 1
print(best_distance(puzzle_input))  # part 2
