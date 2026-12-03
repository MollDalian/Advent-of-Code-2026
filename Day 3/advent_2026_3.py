from pathlib import Path


def find_trees(forest: str) -> set:
    """All tree positions in the map as (x, y)."""
    trees = set()
    for y, line in enumerate(forest.split()):
        for x, c in enumerate(line):
            if c == "#":
                trees.add((x, y))
    return trees


def count_squares(forest: str) -> int:
    """Part 1: squares that line up with the grid."""
    trees = find_trees(forest)
    total = 0

    # See every tree as a possible top left corner and try all sizes
    width = len(forest.split()[0])
    height = len(forest.split())
    for x, y in trees:
        for size in range(1, min(width - x, height - y)):
            # top right, bottom left and bottom right must be trees too
            if (
                (x + size, y) in trees
                and (x, y + size) in trees
                and (x + size, y + size) in trees
            ):
                total += 1

    return total


def count_rotated_squares(forest: str) -> int:
    """Part 2: squares can now be rotated as well."""
    trees = find_trees(forest)
    total = 0

    # Two trees form one side of a square, that fixes the other two corners
    for ax, ay in trees:
        for bx, by in trees:
            # a tree with itself is not a side
            if (ax, ay) == (bx, by):
                continue

            # rotate the side 90 degrees: (dx, dy) becomes (-dy, dx)
            dx = bx - ax
            dy = by - ay
            if (ax - dy, ay + dx) in trees and (bx - dy, by + dx) in trees:
                total += 1

    # each square got counted once for each of its 4 sides
    return total // 4


# Examples from the puzzle, part 1
assert count_squares("#...# ..... ..... ..... #...#") == 1
assert count_squares(".#..# ..... ..... .#..#") == 1
assert count_squares("..... ..... ..... .##.. .##..") == 1
assert count_squares("#.### .##.# ##.## .#.#. .##.#") == 1
assert count_squares("#..# .##. .##. #..#") == 2
assert count_squares("#...# ..... ..#.# ..... #.#.#") == 2
assert count_squares("#...#.. ....... ..#...# ....... #...#.. ....... ..#...#") == 2
assert count_squares(".##.. .##.# ..... #.##. ..##.") == 2
assert count_squares("#.#.# ..... #.#.# ..... #.#.#") == 5
assert count_squares("##### ##### ##### ##### #####") == 30

# Examples from the puzzle, part 2
assert count_rotated_squares("#...# ..... ..... ..... #...#") == 1
assert count_rotated_squares(".#... ....# ..... #.... ...#.") == 1
assert count_rotated_squares("..#.. ..... #...# ..... ..#..") == 1
assert count_rotated_squares("....#.. ....... #...... ....... ......# ....... ..#....") == 1
assert count_rotated_squares("#..#..# ....... ....... #..#..# ....... ....... #..#..#") == 6
assert count_rotated_squares("..#.... ....#.. .#....# ...#... #....#. ..#.... ....#..") == 6
assert count_rotated_squares("#.### .##.# ##.## .#.#. .##.#") == 5
assert count_rotated_squares(" ".join(["#######"] * 7)) == 196

# Read the puzzle input that sits next to this script
puzzle_input = Path(__file__).with_name("advent_2026_3_input.txt").read_text()
print(count_squares(puzzle_input))          # part 1
print(count_rotated_squares(puzzle_input))  # part 2
