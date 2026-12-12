"""Check the manuscript, proof tables and colour fills using Poppler."""

from collections import defaultdict
from pathlib import Path
from subprocess import check_output
from xml.etree import ElementTree

from construction26 import WORDS
from figure26 import palette


ROOT = Path(__file__).resolve().parent


def check_text(pdf, doc, grid):
    title = 'A Rectangle-Free Five-Colouring of the 26 × 26 Grid'
    author = 'Jason Davies'
    email = 'jason@jasondavies.com'
    meta = {m.get('name'): m.get('content') for m in doc.findall('.//{*}meta')}
    if doc.findtext('.//{*}title') != title or meta.get('Author') != author:
        raise ValueError('Incorrect title or author in PDF metadata')
    urls = check_output(['pdfinfo', '-url', pdf], encoding='utf-8').split()
    if 'mailto:' + email not in urls:
        raise ValueError('Missing author email link')
    if 'https://github.com/jasondavies/rectangle-free-26x26' not in urls:
        raise ValueError('Missing companion GitHub repository link')
    text = check_output(['pdftotext', '-raw', pdf, '-'], encoding='utf-8')
    first, proof, last = [' '.join(page.split()) for page in text.strip().split('\f')]
    for item in (title, author, email, '12 December 2026', 'Abstract.'):
        if item not in first:
            raise ValueError(f'Missing from the first page: {item}')
    if '??' in text:
        raise ValueError('Unresolved reference in the PDF')

    for i, words in enumerate(WORDS):
        if f'{i} ' + ' '.join(words.split()) not in proof:
            raise ValueError(f'Incorrect word table at row {i}')
    # Compare the printed entries with the TeX table verified by test26.py.
    source = (ROOT / 'colouring26.tex').read_text(encoding='utf-8')
    table = proof.replace(' ', '')
    for line in source.splitlines():
        if line.startswith(('Marked orbits', 'Distinct pairs', 'Columns with', 'Total agreements')):
            label, *entries = line.rstrip('\\').split('&')
            values = ''.join(entries).replace('$', '').replace(' ', '')
            before, found, table = table.partition(values)
            if not found or label.split('$')[0].replace(' ', '') not in before:
                raise ValueError(f'Incorrect agreement table at {label.strip()}')
    for k in '01234':
        counts = [str(row[j:j+4].count(k)) for row in grid[:24:4] for j in range(0, 24, 4)]
        if 'A' + k + ' ' + ' '.join(counts) not in last:
            raise ValueError(f'Incorrect block counts for colour {k}')
    print('PDF byline, abstract, word table, agreement counts and Figure 2 verified.')


def check():
    pdf = ROOT / 'colouring26.pdf'
    grid = (ROOT / 'colouring26.txt').read_text(encoding='ascii').splitlines()
    colours = {k: bytes.fromhex(value) for k, value in palette().items()}
    doc = ElementTree.fromstring(check_output(['pdftotext', '-bbox', pdf, '-']))
    pages = doc.findall('.//{*}page')
    if len(pages) != 3:
        raise ValueError(f'Expected three pages, got {len(pages)}')
    check_text(pdf, doc, grid)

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
