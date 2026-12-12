# A Rectangle-Free Five-Colouring of the 26 × 26 Grid

**Jason Davies** · [jason@jasondavies.com](mailto:jason@jasondavies.com) · 12 December 2026

[Paper (PDF)](colouring26.pdf) · [LaTeX source](colouring26.tex) · [Grid (text)](colouring26.txt) · [Figure (SVG)](grid26.svg) · [Lean proof](Colouring26.lean)

The grid uses five colours and has **no monochromatic rectangle**. Equivalently,
it gives an edge-colouring of the complete bipartite graph $K_{26,26}$ with
no monochromatic $C_4$. This answers the 26 × 26 question discussed by
[Liu, Chew and Heule](https://arxiv.org/abs/2012.12582). Together with
[the upper bound of Dybizbański, Dzido and Radziszowski](https://arxiv.org/abs/1303.5475v2)
this gives $27 \le b_5(2) \le 28$. The 27 × 27 question remains undecided here.

<p align="center">
  <a href="colouring26.pdf"><img src="grid26.svg" width="510" alt="The 26 × 26 colouring. Wider gaps separate the six groups of four and the final group of two on each axis."></a>
</p>

[Figure 1 in the paper](colouring26.pdf) labels each cell with its digit.
The proof uses a symmetry of order four to reduce the 325 pairs of rows
to 85 representatives. Figure 2 shows the five block-count matrices
used to find the colouring.

## Verify the certificate

The file `colouring26.txt` has 26 rows, each containing 26 digits from
0 through 4. The colour sizes in that order are 132, 132, 138, 136 and 138.
The following commands work from the repository root.

```sh
python3 verify26.py
python3 test26.py
lean Colouring26.lean
```

* [verify26.py](verify26.py) checks the input format and all 105,625 choices
  of two rows and two columns. It accepts another grid as its optional argument.
* [test26.py](test26.py) checks that the text file, the cyclic construction,
  the Lean table and the paper agree. It recomputes the row-pair orbits
  and the independent count by columns. Both scripts use only the Python
  standard library.
* [Colouring26.lean](Colouring26.lean) is a self-contained Lean 4 proof.
  For every row pair and every colour it checks that there is at most one
  common column of that colour. The main theorem is
  `Colouring26.exists_five_colouring`. The finite computation uses
  `decide +kernel` with Lean's standard library. The file ends with an
  axiom audit. The toolchain is pinned in [lean-toolchain](lean-toolchain).

Run `make check` for all three checks.

## Rebuild and check the paper

The [LaTeX source](colouring26.tex) includes the full grid, both vector
figures and the references. Run `pdflatex colouring26.tex` twice to build
the paper from this file alone. For [Hexagon](https://hexagonmath.org/about),
upload just `colouring26.tex`.

`make paper` builds the PDF and regenerates the separate SVG from
`colouring26.txt` using the paper’s palette. Run `make check-paper` to
verify the PDF with Python 3 and Poppler (`pdfinfo`, `pdftotext` and
`pdftoppm`). This checks the byline, the proof tables, every digit and
colour fill in Figure 1, and all 180 entries of Figure 2.

## Construct or search

Run `python3 construction26.py` to print this exact colouring from the
7 × 7 word table. The order-four symmetry acts on each axis by six cycles
of length four and one of length two.

[search26.py](search26.py) independently searches a restricted family.
It takes no grid or table as input. Its result can differ from the certificate.
The [search notes](search.md) explain the restrictions and the SAT model.

```sh
python3 -m pip install -r requirements-search.txt
python3 search26.py > candidate.txt
python3 verify26.py candidate.txt
```

The optional search needs Python 3.10+ and python-sat. No SAT solver is
needed to check the certificate or the formal proof.
