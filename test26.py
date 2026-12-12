"""Check the agreement of the representations and the numerical claims."""
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
import re
import unittest

from construction26 import board, WORDS
from figure26 import svg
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
        keys = re.findall(r'\\key\{(\d)\}\{(\d+)\}', PAPER)
        self.assertEqual(keys, [(k, str(''.join(GRID).count(k))) for k in '01234'])
        samples = re.findall(r'\\sample\{([0-4]+)\}', PAPER)
        self.assertEqual(samples, [row[:4] for row in GRID[:4]] + [row[-2:] for row in GRID[:4]])
        table = [line.split('&') for line in PAPER.splitlines()
                 if re.match(r'^[0-6] & ', line)]
        self.assertEqual(len(table), len(WORDS))
        for i, row in enumerate(table):
            self.assertEqual(row[0].strip(), str(i))
            self.assertEqual([w.strip().rstrip('\\') for w in row[1:]], WORDS[i].split())

    def test_block_counts(self):
        matrices = re.findall(r'\\pattern\{(\d)\}((?:\{[0-2]{6}\}){6})', PAPER)
        self.assertEqual([k for k, _ in matrices], list('01234'))
        for k, matrix in matrices:
            self.assertEqual(re.findall(r'[0-2]{6}', matrix),
                             [''.join(str(row[j:j+4].count(k)) for j in range(0, 24, 4))
                              for row in GRID[:24:4]])
        self.assertEqual([(j, a) for j, (a, b) in enumerate(zip(*GRID[:2])) if a == b],
                         [(2, '4'), (8, '1'), (14, '2'), (21, '0')])

    def test_border(self):
        for axis in (GRID, list(zip(*GRID))):
            for k, inside, border in zip('01234', [108, 108, 120, 120, 120], [6, 6, 4, 4, 4]):
                counts = [line[:24].count(k) for line in axis[:24]]
                self.assertEqual(sum(counts), inside)
                self.assertEqual(sorted(counts), [4]*12 + [5]*12 if k in '01' else [5]*24)
                for line in axis[24:]:
                    positions = [i for i, c in enumerate(line[:24]) if c == k]
                    self.assertEqual(len(positions), border)
                    self.assertEqual(sum(counts[i] for i in positions), 24 if k in '01' else 20)

    def test_svg(self):
        self.assertEqual((ROOT / 'grid26.svg').read_text(encoding='utf-8'), svg(GRID))

    def test_cyclic_construction(self):
        self.assertEqual(board(), GRID)

    def test_agreement_table(self):
        # Rotate each group by one, including the final group of length two.
        shift = [4*(i//4) + (i+1) % 4 for i in range(24)] + [25, 24]
        for i, row in enumerate(GRID):
            self.assertEqual(row, ''.join(GRID[shift[i]][j] for j in shift))

        # Enumerate the orbits of unordered pairs independently of the formula.
        remaining = set(combinations(range(26), 2))
        sizes = Counter()
        marked = {size: Counter() for size in (4, 2, 1)}
        while remaining:
            i, j = min(remaining)
            orbit = set()
            while (i, j) not in orbit:
                orbit.add((i, j))
                i, j = sorted((shift[i], shift[j]))
            remaining.difference_update(orbit)
            sizes[len(orbit)] += 1
            marked[len(orbit)].update({a for a, b in zip(GRID[i], GRID[j]) if a == b})
        self.assertEqual(sizes, {4: 78, 2: 6, 1: 1})

        def table_line(label):
            return next(line for line in PAPER.splitlines() if line.startswith(label))

        def numbers(label):
            return [int(n) for n in re.findall(r'&\s*(\d+)', table_line(label))]

        for size, name in [(4, 'four'), (2, 'two'), (1, 'one')]:
            self.assertEqual(numbers('Marked orbits of size ' + name),
                             [marked[size][k] for k in '01234'])
        distinct = [sum(s*marked[s][k] for s in sizes) for k in '01234']
        self.assertEqual(numbers('Distinct pairs'), distinct)

        # Count with multiplicity from columns. The last page uses the same
        # degree distributions for rows to exclude an extra column.
        columns = list(zip(*GRID))
        triples = re.findall(r'\((\d+),(\d+),(\d+)\)', table_line('Columns with'))
        self.assertEqual(len(triples), 5)
        totals = []
        for k, triple in zip('01234', triples):
            degrees = [column.count(k) for column in columns]
            self.assertEqual(sorted(degrees), sorted(row.count(k) for row in GRID))
            self.assertEqual([degrees.count(d) for d in (4, 5, 6)], list(map(int, triple)))
            self.assertEqual(sum(map(int, triple)), 26)
            totals.append(sum(comb(d, 2) for d in degrees))
        self.assertEqual(numbers('Total agreements'), totals)
        self.assertEqual(totals, distinct)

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
