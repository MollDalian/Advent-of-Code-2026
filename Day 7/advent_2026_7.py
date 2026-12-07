import re
from fractions import Fraction
from pathlib import Path


def parse(instructions: str) -> list:
    """Every instruction as a linear equation: ({location: factor}, (x, y)),
    meaning that sum(factor * location) == (x, y), for each axis separately."""
    equations = []
    for line in instructions.strip().splitlines():
        if m := re.fullmatch(r"(\w+) is at (-?\d+),(-?\d+)", line):
            name, x, y = m.groups()
            equations.append(({name: 1}, (int(x), int(y))))
        elif m := re.fullmatch(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)", line):
            # Y = X + d  ->  Y - X = d
            name, dx, dy, other = m.groups()
            equations.append(({name: 1, other: -1}, (int(dx), int(dy))))
        elif m := re.fullmatch(r"(\w+) is between (\w+) and (\w+)", line):
            # Z = (X + Y) / 2  ->  2Z - X - Y = 0
            name, a, b = m.groups()
            factors = {name: 2}
            for other in (a, b):
                factors[other] = factors.get(other, 0) - 1
            equations.append((factors, (0, 0)))
        else:
            raise ValueError(line)
    return equations


def solve_axis(equations: list, axis: int) -> dict:
    """Gauss-Jordan elimination. Returns every location whose coordinate on
    this axis is pinned down by the instructions, no matter which way round
    they have to be followed."""
    rows = [
        ({name: Fraction(f) for name, f in factors.items() if f}, Fraction(value[axis]))
        for factors, value in equations
    ]
    pivots = {}  # location -> row in which it is the leading unknown
    for i in range(len(rows)):
        factors, value = rows[i]
        # eliminate the locations we already have a pivot row for
        for name in [n for n in factors if n in pivots]:
            if name not in factors:
                continue
            f = factors[name]
            p_factors, p_value = rows[pivots[name]]
            for n, pf in p_factors.items():
                factors[n] = factors.get(n, 0) - f * pf
                if factors[n] == 0:
                    del factors[n]
            value -= f * p_value
        if not factors:
            continue  # nothing new (or contradicting, which the input avoids)
        name = next(iter(factors))
        f = factors[name]
        factors = {n: v / f for n, v in factors.items()}
        value /= f
        rows[i] = (factors, value)
        # remove the new pivot from the earlier pivot rows
        for other, j in pivots.items():
            o_factors, o_value = rows[j]
            if name in o_factors:
                g = o_factors[name]
                for n, v in factors.items():
                    o_factors[n] = o_factors.get(n, 0) - g * v
                    if o_factors[n] == 0:
                        del o_factors[n]
                rows[j] = (o_factors, o_value - g * value)
        pivots[name] = i
    return {
        name: rows[i][1]
        for name, i in pivots.items()
        if len(rows[i][0]) == 1  # only this location left: its value is known
    }


def find(instructions: str, target: str) -> str:
    """Where `target` is, working the instructions out in whichever order is needed."""
    equations = parse(instructions)
    x = solve_axis(equations, 0)[target]
    y = solve_axis(equations, 1)[target]
    assert x.denominator == y.denominator == 1
    return f"{x},{y}"


# Example from the puzzle description, part 1
example = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""
assert find(example, "SHOVEL") == "10185,13797"

# Read the puzzle input that sits next to this script
puzzle_input = Path(__file__).with_name("advent_2026_7_input.txt").read_text()
print(find(puzzle_input, "SHOVEL"))  # part 1
print(find(puzzle_input, "X"))  # part 2: X can only be found by reasoning backwards
