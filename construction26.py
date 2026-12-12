"""Generate the 26-square colouring from its 7 by 7 array of cyclic words."""
from pathlib import Path

from verify26 import verify


WORDS = (
    "3441 2413 1431 0221 0243 0023 04",
    "4132 0233 0243 3211 0042 1440 31",
    "1123 0144 4002 0423 1342 3213 30",
    "0243 2114 0133 0034 2402 1342 12",
    "0221 0320 4213 4304 1134 0423 14",
    "0043 4302 2214 3421 3013 2411 02",
    "20   14   03   12   13   04   42",
)


def board():
    """Rows and columns consist of six 4-cycles followed by a 2-cycle."""
    sizes = (4, 4, 4, 4, 4, 4, 2)
    cells = [(i, x) for i, size in enumerate(sizes) for x in range(size)]
    words = [line.split() for line in WORDS]
    return [''.join(words[i][j][(y-x) % min(sizes[i], sizes[j])]
                    for j, y in cells) for i, x in cells]


if __name__ == '__main__':
    text = '\n'.join(board())+'\n'
    verify(text)
    if text.splitlines() != Path(__file__).with_name('colouring26.txt').read_text().splitlines():
        raise ValueError('Construction and stored certificate differ')
    print(text, end='')
