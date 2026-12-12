"""Check the digits and colour fills in the rendered PDF using Poppler."""

from collections import defaultdict
from pathlib import Path
from subprocess import check_output
from xml.etree import ElementTree

from figure26 import palette


ROOT = Path(__file__).resolve().parent


def check():
    pdf = ROOT / 'colouring26.pdf'
    grid = (ROOT / 'colouring26.txt').read_text(encoding='ascii').splitlines()
    colours = {k: bytes.fromhex(value) for k, value in palette().items()}
    doc = ElementTree.fromstring(check_output(['pdftotext', '-bbox', pdf, '-']))
    pages = doc.findall('.//{*}page')
    if len(pages) != 3:
        raise ValueError(f'Expected three pages, got {len(pages)}')

    # The 26 cell digits of each row share a baseline. The smaller axis
    # labels have different bounding boxes, so use the rightmost 26 digits.
    by_y = defaultdict(list)
    for w in pages[0].iter():
        if w.tag.endswith('}word') and w.text in colours:
            x, y = [(float(w.get(a+'Min')) + float(w.get(a+'Max')))/2 for a in 'xy']
            by_y[round(y, 1)].append((x, w.text))
    rows = sorted((y, sorted(line)[-26:]) for y, line in by_y.items() if len(line) >= 26)
    if [''.join(k for x, k in line) for y, line in rows] != grid:
        raise ValueError('PDF digits differ from colouring26.txt')

    ppm = check_output(['pdftoppm', '-singlefile', '-r', '144', pdf])
    magic, size, depth, pixels = ppm.split(b'\n', 3)
    width, height = map(int, size.split())
    if magic != b'P6' or depth != b'255' or len(pixels) != 3*width*height:
        raise ValueError('Expected an RGB bitmap from pdftoppm')
    for i, (y, line) in enumerate(rows):
        for j, (x, k) in enumerate(line):
            # Sample on both sides of the digit, five points from the centre.
            for dx in (-5, 5):
                offset = 3*(int(2*y)*width + int(2*(x+dx)))
                fill = pixels[offset:offset+3]
                if max(abs(a-b) for a, b in zip(fill, colours[k])) > 2:
                    raise ValueError(f'Incorrect fill at ({i},{j}) for colour {k}')
    print('Figure 1 matches all 676 certificate digits and colour fills.')


if __name__ == '__main__':
    check()
