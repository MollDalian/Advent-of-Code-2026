from pathlib import Path

UP, DOWN, LEFT, RIGHT = (-1, 0), (1, 0), (0, -1), (0, 1)
OPPOSITE = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}
# the two directions each trace connects to
SHAPES = {
    "|": {UP, DOWN},
    "-": {LEFT, RIGHT},
    "F": {DOWN, RIGHT},
    "7": {DOWN, LEFT},
    "L": {UP, RIGHT},
    "J": {UP, LEFT},
}
PRINT_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def parse(text: str) -> list[list[str]]:
    return [list(line) for line in text.split()]


def options(grid: list[list[str]], row: int, col: int) -> list[str]:
    """All shapes a damaged trace can still have, given its neighbours."""
    result = []
    for shape, dirs in SHAPES.items():
        fits = True
        for d in (UP, DOWN, LEFT, RIGHT):
            r, c = row + d[0], col + d[1]
            inside = 0 <= r < len(grid) and 0 <= c < len(grid[0])
            neighbour = grid[r][c] if inside else "#"
            if d in dirs:
                # we connect this way, so the neighbour must connect back
                if neighbour == "#" or (
                    neighbour in SHAPES and OPPOSITE[d] not in SHAPES[neighbour]
                ):
                    fits = False
            elif neighbour in SHAPES and OPPOSITE[d] in SHAPES[neighbour]:
                # we do not connect this way, but the neighbour points at us
                fits = False
        if fits:
            result.append(shape)
    return result


def deduce(grid: list[list[str]], todo: list[tuple]) -> list[tuple] | None:
    """Fill in every trace with only one possible shape, in place.
    Returns the filled in cells, or None if a trace has no shape left."""
    filled = []
    while todo:
        row, col = todo.pop()
        if grid[row][col] != ".":
            continue
        shapes = options(grid, row, col)
        if not shapes:
            return None
        if len(shapes) == 1:
            grid[row][col] = shapes[0]
            filled.append((row, col))
            # the neighbours may be deducible now
            for d in (UP, DOWN, LEFT, RIGHT):
                r, c = row + d[0], col + d[1]
                if 0 <= r < len(grid) and 0 <= c < len(grid[0]):
                    todo.append((r, c))
    return filled


def damaged(grid: list[list[str]]) -> list[tuple]:
    return [
        (r, c) for r, line in enumerate(grid) for c, tile in enumerate(line) if tile == "."
    ]


def print_time(grid: list[list[str]]) -> int:
    return sum(
        PRINT_TIME[tile] * (1 + r + 1000 * c)
        for r, line in enumerate(grid)
        for c, tile in enumerate(line)
        if tile in PRINT_TIME
    )


def partial_repair(text: str) -> int:
    """Part 1: print time after deducing every trace that has one option."""
    grid = parse(text)
    deduce(grid, damaged(grid))
    return print_time(grid)


def closes_short_loop(grid: list[list[str]], cells: list[tuple], total: int) -> bool:
    """Whether one of the cells sits on a closed loop that is not the whole
    board. Such a loop can never grow into a single circuit."""
    for start in cells:
        previous, current, steps = None, start, 0
        while 0 <= current[0] < len(grid) and 0 <= current[1] < len(grid[0]):
            shape = grid[current[0]][current[1]]
            if shape not in SHAPES:
                break  # open chain
            ahead = [
                (current[0] + d[0], current[1] + d[1])
                for d in SHAPES[shape]
                if (current[0] + d[0], current[1] + d[1]) != previous
            ]
            previous, current, steps = current, ahead[0], steps + 1
            if current == start:
                return steps != total
    return False


def single_loop(grid: list[list[str]], total: int, found: list) -> None:
    """Try shapes for the most constrained damaged trace until the whole
    board is one loop. Stops after two solutions, to spot ambiguity."""
    if len(found) > 1:
        return
    best = None
    for row, col in damaged(grid):
        shapes = options(grid, row, col)
        if not shapes:
            return
        if best is None or len(shapes) < len(best[2]):
            best = (row, col, shapes)
    if best is None:
        found.append([line[:] for line in grid])
        return
    row, col, shapes = best
    for shape in shapes:
        attempt = [line[:] for line in grid]
        attempt[row][col] = shape
        neighbours = [(row + d[0], col + d[1]) for d in (UP, DOWN, LEFT, RIGHT)]
        neighbours = [
            (r, c) for r, c in neighbours if 0 <= r < len(grid) and 0 <= c < len(grid[0])
        ]
        filled = deduce(attempt, neighbours)
        if filled is None or closes_short_loop(attempt, [(row, col)] + filled, total):
            continue
        single_loop(attempt, total, found)


def full_repair(text: str) -> int:
    """Part 2: print time once all traces form one closed loop."""
    grid = parse(text)
    total = sum(tile != "#" for line in grid for tile in line)
    deduce(grid, damaged(grid))
    found = []
    single_loop(grid, total, found)
    assert len(found) == 1, "expected exactly one repair"
    return print_time(found[0])


# Examples from the puzzle description, part 1
example = """...#..
......
F...F.
L..7..
......
...#..
"""
assert partial_repair(example) == 290521
assert partial_repair("F-7\n|#|\nL-J\n") == 50104

larger_example = """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""
assert partial_repair(larger_example) == 1853455

# Examples from the puzzle description, part 2
assert full_repair(example) == 662985
assert full_repair(larger_example) == 2663193

# Read the puzzle input that sits next to this script
puzzle_input = Path(__file__).with_name("advent_2026_9_input.txt").read_text()
print(partial_repair(puzzle_input))  # part 1
print(full_repair(puzzle_input))  # part 2
