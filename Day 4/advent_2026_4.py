from pathlib import Path


def fits(barcode: str, length: int) -> bool:
    """Can this barcode be printed by repeating `length` instructions?"""
    # Instruction i ends up on positions i, i + length, i + 2 * length, ...
    # so all the colors we can still read there have to be the same
    for i in range(length):
        colors = set(barcode[i::length]) - {"?"}
        if len(colors) > 1:
            return False
    return True


def fewest_instructions(barcode: str) -> int:
    """Part 1: length of the shortest program that prints this barcode."""
    # Try the short programs first, the first one that fits is the answer.
    # The full length always fits, so we are sure to find one.
    for length in range(1, len(barcode) + 1):
        if fits(barcode, length):
            return length


def total_instructions(barcodes: str) -> int:
    """Add up the shortest programs of all barcodes, one barcode per line."""
    return sum(fewest_instructions(barcode) for barcode in barcodes.split())


def giant_instructions(document: str) -> int:
    """Part 2: the whole document is one barcode, split up by random newlines."""
    # Glue all the lines back together, after that it's the same problem as part 1
    return fewest_instructions("".join(document.split()))


# Examples from the puzzle description, part 1
assert fewest_instructions("rgbrgbrgbr") == 3
assert fewest_instructions("?rv") == 2
assert fewest_instructions("o??v???y") == 5
assert fewest_instructions("??bg?v??") == 4
assert fewest_instructions("??b?????") == 1
assert fewest_instructions("???") == 1
assert total_instructions("rgbrgbrgbr ?rv o??v???y ??bg?v?? ??b????? ???") == 16

# Example from the puzzle description, part 2
assert giant_instructions("""
    rro??
    ?g
    ?g???
    ??r?????
    ??g?
    ??
    yy?v?o
    ???v
    b?g??
    ?y??v?or
    ????r?o
    ??
    ?????
    ?r??v?r
""") == 16

# Read the puzzle input that sits next to this script
puzzle_input = Path(__file__).with_name("advent_2026_4_input.txt").read_text()
print(total_instructions(puzzle_input))  # part 1
print(giant_instructions(puzzle_input))  # part 2
