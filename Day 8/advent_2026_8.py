import re
from math import isqrt
from pathlib import Path


def parse(text: str) -> tuple:
    seed = re.search(r"Seed:\s*(\w+)", text).group(1)
    start = int(re.search(r"Password start:\s*(\d+)", text).group(1))
    length = int(re.search(r"Password length:\s*(\d+)", text).group(1))
    return seed, start, length


def password(text: str) -> str:
    """Part 1: extend the seed until it holds the password, then read it out.
    On step N the N letters starting at the Nth letter (1-based) are
    appended in reverse order."""
    seed, start, length = parse(text)
    letters = list(seed)
    end = start - 1 + length  # positions are 1-based
    step = 1
    while len(letters) < end:
        letters.extend(reversed(letters[step - 1 : 2 * step - 1]))
        step += 1
    return "".join(letters[start - 1 : end])


def letter_at(seed: str, position: int) -> str:
    """The letter at a 1-based position, without building the string."""
    # After step N the string is len(seed) + N(N+1)/2 letters long, so we can
    # tell which step wrote a position and follow it back to the letter it
    # was copied from, until we land inside the seed
    while position > len(seed):
        # smallest step N whose block reaches this position
        extra = position - len(seed)
        step = (isqrt(8 * extra + 1) - 1) // 2
        while step * (step + 1) // 2 < extra:
            step += 1
        block_start = len(seed) + (step - 1) * step // 2 + 1
        offset = position - block_start  # 0 = first letter appended
        # step N copied letters N..2N-1, last one first
        position = 2 * step - 1 - offset
    return seed[position - 1]


def shifted_password(text: str, shift: int) -> str:
    """Part 2: the password start moves out by `shift`."""
    seed, start, length = parse(text)
    start += shift
    return "".join(letter_at(seed, start + i) for i in range(length))


# Example from the puzzle description, part 1
example = """Seed: abcde
Password start: 60
Password length: 8
"""
assert password(example) == "dceacbed"

# Example from the puzzle description, part 2
assert shifted_password(example, 100000000000000) == "edebcaac"

# Read the puzzle input that sits next to this script
puzzle_input = Path(__file__).with_name("advent_2026_8_input.txt").read_text()
print(password(puzzle_input))  # part 1
print(shifted_password(puzzle_input, 100000000000000))  # part 2
