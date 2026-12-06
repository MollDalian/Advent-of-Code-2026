from collections import deque
from pathlib import Path


def parse(manual: str) -> dict:
    """Light -> set of connected lights. Connections go both ways."""
    wires = {}
    for line in manual.split():
        light, others = line.split("-")
        for other in others.split(","):
            wires.setdefault(light, set()).add(other)
            wires.setdefault(other, set()).add(light)
    return wires


def distances(wires: dict, start: str) -> dict:
    """Number of wires between `start` and every light."""
    seen = {start: 0}
    todo = deque([start])
    while todo:
        light = todo.popleft()
        for other in wires[light]:
            if other not in seen:
                seen[other] = seen[light] + 1
                todo.append(other)
    return seen


def eccentricity(wires: dict, start: str) -> int:
    """How many wires away the furthest light is from `start`."""
    return max(distances(wires, start).values())


def middle_light(manual: str) -> str:
    """Part 1: the middle of a square grid is the light closest to all others,
    so the one whose furthest light is the least far away."""
    wires = parse(manual)
    return min(wires, key=lambda light: eccentricity(wires, light))


def grid_positions(wires: dict) -> dict:
    """Light -> (x, y) in some orientation, with one corner at (0, 0)."""
    size = round(len(wires) ** 0.5)
    corners = [light for light, others in wires.items() if len(others) == 2]
    start = corners[0]
    from_start = distances(wires, start)
    # the corner at the end of the same side is `size - 1` wires away
    side = next(c for c in corners if from_start[c] == size - 1)
    from_side = distances(wires, side)
    positions = {}
    for light in wires:
        # from_start = x + y and from_side = (size - 1 - x) + y
        x = (from_start[light] - from_side[light] + size - 1) // 2
        positions[light] = (x, from_start[light] - x)
    return positions


def place(manual: str, anchors: dict, target: str) -> tuple:
    """Part 2: flip/rotate/shift the grid until the anchor lights sit at their
    required coordinates, then read off where the target light ended up."""
    positions = grid_positions(parse(manual))
    for flip in (False, True):
        for turns in range(4):
            def orient(light):
                x, y = positions[light]
                if flip:
                    x, y = y, x
                for _ in range(turns):
                    x, y = -y, x
                return x, y

            # the first anchor decides the shift, the others must then agree
            first, (fx, fy) = next(iter(anchors.items()))
            ox, oy = orient(first)
            dx, dy = fx - ox, fy - oy
            if all(
                orient(light) == (x - dx, y - dy) for light, (x, y) in anchors.items()
            ):
                tx, ty = orient(target)
                return tx + dx, ty + dy


# Example from the puzzle description, part 1
example = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""
assert middle_light(example) == "6"

# Example from the puzzle description, part 2
assert place(example, {"1": (11, 20), "2": (10, 22), "3": (12, 20)}, "7") == (12, 22)

# Read the puzzle input that sits next to this script
puzzle_input = Path(__file__).with_name("advent_2026_6_input.txt").read_text()
print(middle_light(puzzle_input))  # part 1
print(place(puzzle_input, {"1": (47, 30), "2": (29, 59), "3": (56, 35)}, "2026"))  # part 2
