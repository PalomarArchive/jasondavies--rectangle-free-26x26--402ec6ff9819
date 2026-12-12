"""Check the agreement of the representations and the numerical claims."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import re
import unittest

from construction26 import board, WORDS
from verify26 import verify


ROOT = Path(__file__).resolve().parent
GRID = (ROOT / 'colouring26.txt').read_text(encoding='ascii').splitlines()
PAPER = (ROOT / 'colouring26.tex').read_text(encoding='utf-8')


class Certificate(unittest.TestCase):
    def test_digits_and_rectangles(self):
        self.assertEqual(verify('\n'.join(GRID)), [132, 132, 138, 136, 138])

    def test_lean_grid(self):
        src = (ROOT / 'Colouring26.lean').read_text(encoding='utf-8')
        rows = re.findall(r'\[([0-4](?:,[0-4]){25})\]', src)
        self.assertEqual([row.replace(',', '') for row in rows], GRID)

    def test_paper(self):
        self.assertEqual(re.findall(r'\\gridrow\{([0-4]+)\}', PAPER), GRID)
        table = [line.split('&') for line in PAPER.splitlines()
                 if re.match(r'^[0-6] & ', line)]
        self.assertEqual(len(table), len(WORDS))
        for i, row in enumerate(table):
            self.assertEqual(row[0].strip(), str(i))
            self.assertEqual([w.strip().rstrip('\\') for w in row[1:]], WORDS[i].split())

    def test_cyclic_construction(self):
        self.assertEqual(board(), GRID)

    def test_counts(self):
        for k, expected in enumerate([270, 270, 300, 292, 300]):
            c = str(k)
            counts = Counter(sum(a == b == c for a, b in zip(u, v))
                             for u, v in combinations(GRID, 2))
            self.assertEqual(counts, {0: 325-expected, 1: expected})
            for axis in (GRID, list(zip(*GRID))):
                short = [row.count(c) for row in axis if row.count(c) < 5]
                self.assertEqual(short, [4, 4] if c == '3' else [])

    def test_rejects_damage(self):
        for text in ['\n'.join(GRID[:-1]), '\n'.join(GRID).replace('4', '5', 1),
                     '\n'.join([GRID[0]] * 2 + GRID[2:])]:
            with self.assertRaises(ValueError):
                verify(text)


if __name__ == '__main__':
    unittest.main()
