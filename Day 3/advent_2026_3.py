from pathlib import Path


def count_squares(forest: str) -> int:
    """Part 1: number of grid-aligned squares with a tree on all four corners."""
    # For every row, the set of columns that contain a tree
    rows = [
        {x for x, c in enumerate(line) if c == "#"}
        for line in forest.split()
    ]

    total = 0

    # Pick every pair of rows as the top and bottom side of a square
    for top in range(len(rows)):
        for bottom in range(top + 1, len(rows)):
            # A square is as wide as it is high
            size = bottom - top
            # Columns that have a tree in both rows
            both = rows[top] & rows[bottom]
            # Every such column with another one exactly `size` to its right
            # gives one square
            total += sum(x + size in both for x in both)

    return total


def count_rotated_squares(forest: str) -> int:
    """Part 2: number of squares at any rotation with a tree on all four corners."""
    trees = {
        (x, y)
        for y, line in enumerate(forest.split())
        for x, c in enumerate(line) if c == "#"
    }

    total = 0

    # Take every ordered pair of trees as one side of a square, from a to b
    for ax, ay in trees:
        for bx, by in trees:
            if (ax, ay) == (bx, by):
                continue
            # Turning the side a -> b by 90 degrees gives (-dy, dx), which leads
            # to the other two corners. Always turning the same way means that
            # the square lies on one fixed side of a -> b.
            dx, dy = bx - ax, by - ay
            if (ax - dy, ay + dx) in trees and (bx - dy, by + dx) in trees:
                total += 1

    # Every square is found four times, once for each of its sides
    return total // 4


# Examples from the puzzle description, part 2
assert count_rotated_squares("#...# ..... ..... ..... #...#") == 1
assert count_rotated_squares(".#... ....# ..... #.... ...#.") == 1
assert count_rotated_squares("..#.. ..... #...# ..... ..#..") == 1
assert count_rotated_squares("....#.. ....... #...... ....... ......# ....... ..#....") == 1
assert count_rotated_squares("#..#..# ....... ....... #..#..# ....... ....... #..#..#") == 6
assert count_rotated_squares("..#.... ....#.. .#....# ...#... #....#. ..#.... ....#..") == 6
assert count_rotated_squares("#.### .##.# ##.## .#.#. .##.#") == 5
assert count_rotated_squares(" ".join(["#######"] * 7)) == 196

# Examples from the puzzle description, part 1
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

# Read the puzzle input that sits next to this script
puzzle_input = Path(__file__).with_name("advent_2026_3_input.txt").read_text()
print(count_squares(puzzle_input))          # part 1
print(count_rotated_squares(puzzle_input))  # part 2
