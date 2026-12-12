"""Verify the 26-square construction directly. Only the standard library is used."""
from collections import Counter
from itertools import combinations, product
from math import comb
from pathlib import Path
import sys


def verify(text):
    grid = text.splitlines()
    if len(grid) != 26 or any(len(row) != 26 or set(row) - set("01234") for row in grid):
        raise ValueError("Expected 26 lines of 26 digits from 0 to 4")
    pairs = list(combinations(range(26), 2))
    for (i, j), (a, b) in product(pairs, repeat=2):
        if grid[i][a] == grid[i][b] == grid[j][a] == grid[j][b]:
            raise ValueError(f"Rectangle in colour {grid[i][a]} on rows {i+1},{j+1} "
                             f"and columns {a+1},{b+1}")
    return [Counter(''.join(grid))[str(i)] for i in range(5)]


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("colouring26.txt")
    sizes = verify(path.read_text(encoding='ascii'))
    print(f"Valid 26 x 26 five-colouring. Checked {comb(26, 2)**2:,} rectangles, zero monochromatic.")
    print("Colour sizes in order 0 to 4", *sizes)
