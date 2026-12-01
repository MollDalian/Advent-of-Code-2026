from collections import Counter
from math import prod
from pathlib import Path

ids = Path(__file__).with_name("advent_2026_1_input.txt").read_text().split()

ranked = Counter(map(int, ids)).most_common()

# The 4th entry of each list shows whether there is a tie for third place.
for part, order in ((1, ranked[:4]), (2, ranked[::-1][:4])):
    print(f"Part {part}: {order}")
    print(prod(id for id, count in order[:3]))