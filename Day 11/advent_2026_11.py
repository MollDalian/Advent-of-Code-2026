import re
from pathlib import Path

LINE = re.compile(r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?")


def run(program: str, acc: int) -> int:
    """Execute every instruction from top to bottom on the accumulator."""
    for line in program.strip().splitlines():
        add, sub, op, limit = LINE.fullmatch(line.strip()).groups()
        if op == "<" and not acc < int(limit):
            continue
        if op == ">" and not acc > int(limit):
            continue
        acc = acc + int(add) if add is not None else int(sub) - acc
    return acc


INF = 10**40  # stands in for "unbounded" in the intervals below


def merge(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Sort inclusive integer intervals and join overlapping/touching ones."""
    merged = []
    for lo, hi in sorted(i for i in intervals if i[0] <= i[1]):
        if merged and lo <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
        else:
            merged.append((lo, hi))
    return merged


def count_inputs(program: str, target: int) -> int:
    """Count every starting accumulator that ends at target.

    Walk the program backwards, keeping the set of accumulator values that
    still lead to target as a list of intervals. Each instruction is a
    bijection (x + a, or b - x), so an interval's preimage is an interval.
    """
    wanted = [(target, target)]
    for line in reversed(program.strip().splitlines()):
        add, sub, op, limit = LINE.fullmatch(line.strip()).groups()
        # values for which the instruction runs: (lo, hi) inclusive
        if op == "<":
            runs = (-INF, int(limit) - 1)
        elif op == ">":
            runs = (int(limit) + 1, INF)
        else:
            runs = (-INF, INF)
        before = []
        for lo, hi in wanted:
            # instruction runs: undo it, then keep values meeting the condition
            if add is not None:
                plo, phi = lo - int(add), hi - int(add)
            else:
                plo, phi = int(sub) - hi, int(sub) - lo
            before.append((max(plo, runs[0]), min(phi, runs[1])))
            # instruction skipped: value unchanged, condition must fail
            if op == "<":
                before.append((max(lo, int(limit)), hi))
            elif op == ">":
                before.append((lo, min(hi, int(limit))))
        wanted = merge(before)
    assert all(-INF < lo and hi < INF for lo, hi in wanted), "infinitely many"
    return sum(hi - lo + 1 for lo, hi in wanted)


# Example from the puzzle description, part 1
example = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""
assert run(example, 2026) == 3545

# Example from the puzzle description, part 2
assert count_inputs(example, 2026) == 40

# Read the puzzle input that sits next to this script
puzzle_input = Path(__file__).with_name("advent_2026_11_input.txt").read_text()
print(run(puzzle_input, 2026))  # part 1
print(count_inputs(puzzle_input, 2026))  # part 2
