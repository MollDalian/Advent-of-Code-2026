import re
from collections import defaultdict, deque
from heapq import heappop, heappush
from pathlib import Path

PORTS = ("top", "bottom", "left", "right")


def parse(text: str) -> dict:
    """Split the schematic into rooms, each a (recursive grid, mundane grid) pair."""
    parts = re.split(r'Room "(.)":\n', text)
    rooms = {}
    for letter, content in zip(parts[1::2], parts[2::2]):
        paragraphs = [p for p in content.strip("\n").split("\n\n") if p.strip()]
        recursive, mundane = paragraphs[0].splitlines(), paragraphs[1].splitlines()
        rooms[letter] = (recursive, mundane)
    return rooms


def port_cells(size: int) -> dict:
    """The single opening of a size x size room, one per side. Every room's
    opening sits exactly in the middle of its wall, so however many rooms are
    nested inside one another, the openings of the outermost square stay
    centred too."""
    mid = size // 2
    return {"top": (0, mid), "bottom": (size - 1, mid), "left": (mid, 0), "right": (mid, size - 1)}


def mundane_distances(grid: list) -> dict:
    """Shortest paths between a mundane room's four openings (plain BFS)."""
    size = len(grid)
    ports = port_cells(size)
    result = {}
    for name, start in ports.items():
        seen = {start: 0}
        queue = deque([start])
        while queue:
            row, col = queue.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                r, c = row + dr, col + dc
                if 0 <= r < size and 0 <= c < size and grid[r][c] == "." and (r, c) not in seen:
                    seen[(r, c)] = seen[(row, col)] + 1
                    queue.append((r, c))
        result[name] = {other: seen[cell] for other, cell in ports.items() if cell in seen}
    return result


def dijkstra(graph: dict, start: tuple) -> dict:
    dist = {start: 0}
    heap = [(0, start)]
    while heap:
        d, node = heappop(heap)
        if d > dist.get(node, float("inf")):
            continue
        for neighbour, weight in graph[node]:
            nd = d + weight
            if nd < dist.get(neighbour, float("inf")):
                dist[neighbour] = nd
                heappush(heap, (nd, neighbour))
    return dist


def combine(template: list, inner: dict) -> dict:
    """Shortest paths between a recursively-deployed room's four openings,
    given the inner distances (one level down) of whatever it is built from.

    The template is a grid of sub-rooms, each the same size and each with its
    opening centred, so neighbouring sub-rooms always meet opening to opening.
    That turns the whole template into a small graph: four "ports" per
    sub-room, linked to each other by that sub-room's own distances, and to
    the matching port of each neighbour by a single step."""
    size = len(template)
    ports = port_cells(size)
    graph = defaultdict(list)
    for row in range(size):
        for col in range(size):
            sub = inner[template[row][col]]
            for a in PORTS:
                for b, dist in sub.get(a, {}).items():
                    graph[(row, col, a)].append(((row, col, b), dist))
    for row in range(size):
        for col in range(size - 1):
            graph[(row, col, "right")].append(((row, col + 1, "left"), 1))
            graph[(row, col + 1, "left")].append(((row, col, "right"), 1))
    for row in range(size - 1):
        for col in range(size):
            graph[(row, col, "bottom")].append(((row + 1, col, "top"), 1))
            graph[(row + 1, col, "top")].append(((row, col, "bottom"), 1))
    meta = {name: (*cell, name) for name, cell in ports.items()}
    result = {}
    for name, node in meta.items():
        dist = dijkstra(graph, node)
        result[name] = {other: dist[meta[other]] for other in PORTS if meta[other] in dist}
    return result


def fewest_steps(rooms: dict, start_room: str, expansions: int) -> int:
    """Fewest steps from the leftmost to the rightmost column, after expanding
    start_room recursively `expansions` times and then deploying every room
    in the resulting map in mundane mode.

    start_room is itself always deployed in recursive mode: even with zero
    expansions its raw recursive diagram gets deployed in mundane mode, so
    that is already one substitution of a room name for a mundane room."""
    distances = {letter: mundane_distances(mundane) for letter, (_, mundane) in rooms.items()}
    for _ in range(expansions + 1):
        distances = {letter: combine(recursive, distances) for letter, (recursive, _) in rooms.items()}
    return distances[start_room]["left"]["right"]


# Example from the puzzle description
example = """\
Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
"""
example_rooms = parse(example)
assert fewest_steps(example_rooms, "T", 0) == 40
assert fewest_steps(example_rooms, "T", 8) == 19472200

# Read the puzzle input that sits next to this script
puzzle_input = Path(__file__).with_name("advent_2026_12_input.txt").read_text()
puzzle_rooms = parse(puzzle_input)
print(fewest_steps(puzzle_rooms, "T", 8))  # part 1
