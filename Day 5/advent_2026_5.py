from pathlib import Path


def press(value: int, button: str) -> int:
    """The number on the screen after pushing one button, e.g. "[*9]"."""
    label = button.strip("[]")

    if label == "oct":
        return int(f"{value:o}")
    if label == "bksp":
        # dropping the rightmost digit, a single digit becomes 0
        return value // 10
    if label.startswith("*"):
        return value * int(label[1:])
    if label.startswith("/"):
        return value // int(label[1:])
    if "->" in label:
        old, new = label.split("->")
        return int(str(value).replace(old, new))

    # Only digits left: append them, int() gets rid of the leading 0
    return int(str(value) + label)


def reachable(buttons: str, presses: int = 3) -> set:
    """Every number we can get with at most `presses` button presses."""
    numbers = {0}
    for _ in range(presses):
        # push every button once on everything we have found so far
        numbers |= {press(n, button) for n in numbers for button in buttons.split()}
    return numbers


def sum_reachable(buttons: str) -> int:
    """Part 1: add up all reachable numbers, each one only once."""
    return sum(reachable(buttons))


def sum_all_reachable(buttons: str) -> int:
    """Part 2: as many presses as we like, on a screen of four digits."""
    seen = {0}
    todo = [0]

    # Push every button on every new number, until nothing new shows up
    while todo:
        value = todo.pop()
        for button in buttons.split():
            result = press(value, button)
            # a button that would not fit on the screen does nothing
            if result <= 9999 and result not in seen:
                seen.add(result)
                todo.append(result)

    return sum(seen)


# Examples from the puzzle description, part 1
assert press(0, "[3]") == 3
assert press(3, "[3]") == 33
assert press(0, "[*11]") == 0
assert press(123, "[*11]") == 1353
assert press(118, "[/7]") == 16
assert press(16, "[/7]") == 2
assert press(101, "[1->8]") == 808
assert press(0, "[0->8]") == 8
assert press(123, "[oct]") == 173
assert press(173, "[oct]") == 255
assert press(26, "[bksp]") == 2
assert press(2, "[bksp]") == 0
assert press(0, "[bksp]") == 0
assert reachable("[9] [*9] [/2] [1->9] [oct] [bksp]") == {
    0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99, 119, 121, 143, 729, 819, 891, 999
}
assert sum_reachable("[9] [*9] [/2] [1->9] [oct] [bksp]") == 4268

# Example from the puzzle description, part 2
assert sum_all_reachable("[9] [*9] [/2] [1->9] [oct] [bksp]") == 35332647

# Read the puzzle input that sits next to this script
puzzle_input = Path(__file__).with_name("advent_2026_5_input.txt").read_text()
print(sum_reachable(puzzle_input))  # part 1
print(sum_all_reachable(puzzle_input))  # part 2
