"""Search for a 26 x 26 witness from block counts alone.

This is a constructive search. The shape choices are restrictions, not
necessary conditions on arbitrary colourings. See search.md.
Run with Python 3.10+ and python-sat. No input file is used.
"""
from itertools import combinations, permutations, product
import sys

from pysat.solvers import Solver

from verify26 import verify


def patterns(weight, double):
    """Possible six-entry rows with a prescribed number of doubles."""
    entries = [1]*(weight-2*double) + [0]*(6-weight+double) + [2]*double
    return sorted(set(permutations(entries)))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def canonical(matrix):
    """Minimum over all column orders, then sort the rows."""
    return min(''.join(sorted(''.join(str(row[i]) for i in order)
                              for row in matrix))
               for order in permutations(range(6)))


def shapes(small):
    """Generate the 108-cell and 120-cell templates in the 24-square."""
    sums = [4]*3 + [5]*3 if small else [5]*6
    plain = 0 if small else 2  # rows without a double
    options = [patterns(sums[i], int(i >= plain)) for i in range(6)]
    if small:
        options = [[x for x in group if sum(x[:3]) == 2] for group in options]

    def visit(rows, doubled, degrees):
        i = len(rows)
        if i == 6:
            if all(dot(x, y) <= 4 for x, y in combinations(zip(*rows), 2)):
                yield canonical(rows)
            return
        for row in options[i]:
            if i not in (0, plain) and sums[i] == sums[i-1] and row < rows[-1]:
                continue
            new = sum((x == 2) << j for j, x in enumerate(row))
            if new & doubled or any(dot(row, x) > 4 for x in rows):
                continue
            deg = [x+y for x, y in zip(degrees, row)]
            if any(x > y for x, y in zip(deg, sums)):
                continue
            if small and i == 2 and deg != [2]*6:
                continue
            if i == 5 and deg != sums:
                continue
            # Lexicographic ordering within each group of equal column sums.
            if any(sums[j-1] == sums[j] and row[j-1] > row[j] and
                   all(x[j-1] == x[j] for x in rows) for j in range(1, 6)):
                continue
            yield from visit(rows + [row], doubled | new, deg)

    return sorted(set(visit([], 0, [0]*6)), reverse=True)


def placements(shape):
    """All distinct row and column permutations of one template."""
    out = set()
    for order in permutations(range(6)):
        rows = [''.join(shape[6*i+j] for j in order) for i in range(6)]
        out.update(''.join(p) for p in permutations(rows))
    return sorted(out)


def partners(a):
    """Seek a second copy giving a total of one or two at each position."""
    height = [sum(map(int, a[j::6])) for j in range(6)]
    degree = [sum(map(int, a[j:j+6])) for j in range(0, 36, 6)]
    opposite = lambda seq: [p for p in permutations(range(6))
                            if all(seq[i]+seq[j] == 9 for i, j in enumerate(p))]
    result = set()
    for p, q in product(opposite(degree), opposite(height)):
        b = ''.join(a[6*i+j] for i in p for j in q)
        if all(int(x)+int(y) in (1, 2) for x, y in zip(a, b)):
            result.add(b)
    return sorted(result)


def positions(word, digit):
    return sum((x == digit) << i for i, x in enumerate(word))


def quotients():
    """Join two smaller templates with three regular ones."""
    for large in shapes(False):
        pool = [(positions(t, '2'), positions(t, '0'), int(t, 7), t)
                for t in placements(large)]
        for a in shapes(True):
            for b in partners(a):
                three = sum((int(x)+int(y) == 1) << i
                            for i, (x, y) in enumerate(zip(a, b)))
                # On the eighteen positions needing three, seek two zeros
                # and two doubles in each of the three remaining colours.
                choices = {key: t for twos, zeros, key, t in pool
                           if (twos & three).bit_count() == (zeros & three).bit_count() == 2}
                target = int('4'*36, 7) - int(a, 7) - int(b, 7)
                # Base seven has no carries when adding three digits <= 2.
                for x, y in combinations(choices, 2):
                    z = target-x-y
                    if z > y and z in choices:
                        yield a, b, choices[x], choices[y], choices[z]


def orbit(r, c):
    i, x = divmod(r, 4)
    j, y = divmod(c, 4)
    return i, j, (y-x) % (2 if max(i, j) == 6 else 4)


def rectangle_orbits():
    """It suffices to rotate the first row to the start of its group."""
    seen = set()
    for i in range(0, 26, 4):
        for j in range(i+1, 26):
            for u, v in combinations(range(26), 2):
                cells = tuple(sorted({orbit(i, u), orbit(i, v),
                                      orbit(j, u), orbit(j, v)}))
                if cells not in seen:
                    seen.add(cells)
                    yield cells


def lift(weights, solver='cadical195'):
    """Choose offsets and the entire two-row, two-column border by SAT."""
    variables = {}

    def var(i, j, d, k):
        return variables.setdefault((i, j, d, k), len(variables)+1)

    def allowed(k, i, j):
        return int(weights[k][6*i+j]) if max(i, j) < 6 else 1

    clauses = []
    for i, j in product(range(7), repeat=2):
        n = 4 if max(i, j) < 6 else 2
        for d in range(n):
            names = [var(i, j, d, k) for k in range(5)]
            clauses.append(names)
            if n == 2:  # The interior quotas already force uniqueness.
                clauses.extend([-u, -v] for u, v in combinations(names, 2))
        for k in range(5):
            for subset in combinations(range(n), allowed(k, i, j)+1):
                clauses.append([-var(i, j, d, k) for d in subset])

    # Independent choices of the origins of the twelve long cycles
    # normalize one colour along a spanning forest of occupied blocks.
    components = list(range(12))
    for i, j in product(range(6), repeat=2):
        t = allowed(2, i, j)
        a, b = components[i], components[j+6]
        if not t or a == b:
            continue
        components = [a if x == b else x for x in components]
        # The two offsets of a double are consecutive mod 4.
        clauses.extend([var(i, j, d, 2)] for d in range(t))

    for cells in rectangle_orbits():
        for k in range(5):
            if all(allowed(k, i, j) for i, j, _ in cells):
                clauses.append([-var(*cell, k) for cell in cells])

    with Solver(name=solver, bootstrap_with=clauses) as sat:
        if not sat.solve():
            return None
        model = set(sat.get_model())
        print(len(variables), 'variables,', len(clauses), 'clauses,',
              sat.accum_stats()['conflicts'], 'conflicts', file=sys.stderr)

    def entry(r, c):
        k, = [k for k in range(5) if var(*orbit(r, c), k) in model]
        return str(k)

    grid = [''.join(entry(i, j) for j in range(26)) for i in range(26)]
    verify('\n'.join(grid))
    return grid


def search():
    for number, q in enumerate(quotients(), start=1):
        grid = lift(q)
        if grid:
            print('Solved at quotient', number, file=sys.stderr)
            return grid
    raise RuntimeError('No lift for this family')


if __name__ == '__main__':
    print(*search(), sep='\n')
