from collections import deque
from heapq import heappop, heappush
from math import prod
from pathlib import Path

# up, down, left, right
MOVES = ((-1, 0), (1, 0), (0, -1), (0, 1))


def parse(text: str) -> list[list[str]]:
    """Split the input into regions, each a list of map lines."""
    return [block.split() for block in text.strip().split("\n\n")]


def distances(region: list[str], start: tuple) -> dict:
    """Fewest moves from start to every reachable tile (BFS)."""
    seen = {start: 0}
    queue = deque([start])
    while queue:
        row, col = queue.popleft()
        for r, c in ((row + dr, col + dc) for dr, dc in MOVES):
            if region[r][c] != "#" and (r, c) not in seen:
                seen[(r, c)] = seen[(row, col)] + 1
                queue.append((r, c))
    return seen


def fewest_instructions(region: list[str]) -> int:
    """Every robot has its own walled-off part of the region with one
    shelter, so the robots never meet. Each just walks the shortest way."""
    total = 0
    for r, line in enumerate(region):
        for c, tile in enumerate(line):
            if tile == "@":
                reach = distances(region, (r, c))
                total += min(
                    moves for (sr, sc), moves in reach.items() if region[sr][sc] == "S"
                )
    return total


def product_of_regions(text: str) -> int:
    """Part 1: multiply the fewest instructions over all regions."""
    return prod(fewest_instructions(region) for region in parse(text))


def robot_moves(region: list[str], robot: tuple) -> tuple[list, int]:
    """Number the tiles this robot can reach and note, for each tile, where
    every instruction takes it. Returns those moves and the shelter tile.
    In the puzzle input every robot has its own walled-off part of the
    region with one shelter, so robots never bump into each other."""
    tiles = list(distances(region, robot))  # robot first, so it is tile 0
    number = {tile: i for i, tile in enumerate(tiles)}
    moves = []
    for row, col in tiles:
        step = []
        for dr, dc in MOVES:
            target = (row + dr, col + dc)
            # a robot that cannot move stays where it is
            step.append(number.get(target, number[(row, col)]))
        moves.append(step)
    shelters = [number[(r, c)] for r, c in tiles if region[r][c] == "S"]
    robots = [tile for tile in tiles if region[tile[0]][tile[1]] == "@"]
    assert len(shelters) == 1 and len(robots) == 1, "expected one robot per part"
    return moves, shelters[0]


def pair_distances(first: tuple, second: tuple) -> list[list[int]]:
    """Exact instructions left for two robots alone, from every pair of
    tiles, found by walking backwards from both robots in their shelter."""
    (moves_a, shelter_a), (moves_b, shelter_b) = first, second
    # reverse the moves: for each pair of tiles, the pairs that lead to it
    back = {}
    for a, step_a in enumerate(moves_a):
        for b, step_b in enumerate(moves_b):
            for move in range(len(MOVES)):
                back.setdefault((step_a[move], step_b[move]), []).append((a, b))
    far = float("inf")
    left = [[far] * len(moves_b) for _ in moves_a]
    left[shelter_a][shelter_b] = 0
    queue = deque([(shelter_a, shelter_b)])
    while queue:
        a, b = queue.popleft()
        for pa, pb in back.get((a, b), []):
            if left[pa][pb] == far:
                left[pa][pb] = left[a][b] + 1
                queue.append((pa, pb))
    return left


def fewest_broadcasts(region: list[str]) -> int:
    """Fewest instructions sent to all robots at once until each robot sits
    in its shelter. A* search over the tiles of all robots together; the
    estimate is the worst pair of robots, which never overestimates."""
    robots = [
        (r, c) for r, line in enumerate(region) for c, tile in enumerate(line) if tile == "@"
    ]
    machines = [robot_moves(region, robot) for robot in robots]
    pairs = [
        (i, j, pair_distances(machines[i], machines[j]))
        for i in range(len(machines))
        for j in range(i + 1, len(machines))
    ]

    def estimate(state: tuple) -> int:
        return max((left[state[i]][state[j]] for i, j, left in pairs), default=0)

    goal = tuple(shelter for _, shelter in machines)
    start = tuple(0 for _ in machines)
    best = {start: 0}
    queue = [(estimate(start), 0, start)]
    while queue:
        _, sent, state = heappop(queue)
        if state == goal:
            return sent
        if sent > best[state]:
            continue
        for move in range(len(MOVES)):
            nxt = tuple(machines[i][0][tile][move] for i, tile in enumerate(state))
            if sent + 1 < best.get(nxt, float("inf")):
                best[nxt] = sent + 1
                heappush(queue, (sent + 1 + estimate(nxt), sent + 1, nxt))
    raise ValueError("the robots can never all reach a shelter")


def product_of_broadcasts(text: str) -> int:
    """Part 2: multiply the fewest broadcast instructions over all regions."""
    return prod(fewest_broadcasts(region) for region in parse(text))


# Example from the puzzle description, part 1
example = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""
assert [fewest_instructions(region) for region in parse(example)] == [28, 36, 48]
assert product_of_regions(example) == 48384

# Examples from the puzzle description, part 2
assert [fewest_broadcasts(region) for region in parse(example)] == [21, 16, 34]
assert product_of_broadcasts(example) == 11424

# Read the puzzle input that sits next to this script
puzzle_input = Path(__file__).with_name("advent_2026_10_input.txt").read_text()
print(product_of_regions(puzzle_input))  # part 1
print(product_of_broadcasts(puzzle_input))  # part 2
