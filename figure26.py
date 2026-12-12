"""Draw an unlabelled SVG of Figure 1 from the certificate and paper palette."""

from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent


def palette():
    source = (ROOT / 'colouring26.tex').read_text(encoding='utf-8')
    colours = dict(re.findall(r'\\definecolor\{cell([0-4])\}\{HTML\}\{([A-F0-9]{6})\}', source))
    if len(set(colours.values())) != 5:
        raise ValueError('Expected five distinct colours in the paper')
    return colours


def start(i):
    """Each tile is 24 units wide, with gaps of 1 or 5 units."""
    return 5 + 25*i + 4*(i//4)


def svg(rows):
    if len(rows) != 26 or any(len(row) != 26 or set(row) - set('01234') for row in rows):
        raise ValueError('Expected a 26 by 26 five-colouring')
    width = start(25) + 24 + 5
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc"',
        f'     viewBox="0 0 {width} {width}" width="{width}" height="{width}">',
        '  <title id="title">A rectangle-free five-colouring of the 26 × 26 grid</title>',
        '  <desc id="desc">Six groups of four and one group of two on each axis. '
        'Within each block the colours shift one place to the right per row. '
        'The numbered grid is Figure 1 of the paper.</desc>',
        '  <rect width="100%" height="100%" fill="white"/>',
    ]
    for k, colour in sorted(palette().items()):
        path = ''.join(f'M{start(c)} {start(r)}h24v24h-24z'
                       for r, row in enumerate(rows) for c, digit in enumerate(row) if digit == k)
        lines.append(f'  <path id="colour{k}" fill="#{colour}" d="{path}"/>')
    return '\n'.join(lines + ['</svg>', ''])


if __name__ == '__main__':
    grid = (ROOT / 'colouring26.txt').read_text(encoding='ascii').splitlines()
    (ROOT / 'grid26.svg').write_text(svg(grid), encoding='utf-8')
