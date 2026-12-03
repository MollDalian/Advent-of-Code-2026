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


# Examples from the puzzle description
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
print(count_squares(puzzle_input))  # part 1
