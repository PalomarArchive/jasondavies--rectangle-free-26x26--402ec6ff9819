# Finding a colouring with cyclic blocks

The full grid and the proof of its validity stand on their own. This note
describes a short way to find a witness from scratch with [search26.py](search26.py).
The search makes several deliberate restrictions. An unsuccessful run would
say nothing about arbitrary colourings.

## Use the group action to compress the grid

On each axis split the positions into six groups of four and one group of
two. Advance one step in every group on both axes at once and require each
colour to be preserved. A pair of groups of sizes $m,n$ gives $\gcd(m,n)$
cell orbits, distinguished by the difference of the two local coordinates
modulo that gcd. The whole grid has $36\cdot4+13\cdot2=170$ orbits.

For each colour form a 6 × 6 integer matrix. An entry counts how many of
the four offsets in an interior block belong to that colour. Each offset
accounts for four physical cells. Two opposite offsets would already form
a rectangle. Hence entries are 0, 1 or 2, and two selected offsets must
be consecutive modulo four. A double makes two consecutive physical rows
in its group agree once. A second double in the same matrix row would
make them agree again. The same restriction holds in every matrix column.

Two different matrix rows have dot product at most four. Fix one physical
row in the first group and sum its numbers of common columns with the four
rows of the second group. Each of its cells in a block of weight $a$
has $b$ partners in the other block, giving a contribution of $ab$.
Each of the four row pairs contributes at most one. The same argument
applies to matrix columns.

## Choose the counts before the offsets

Seek three colours with 120 cells each in the interior and two with 108
each. This uses all $24^2$ cells. The following choices reduce the number
of candidate matrices.

* For a 120-cell colour, require every row and column sum to be five and
  use exactly four doubles.
* For a 108-cell colour, require sums 4, 4, 4, 5, 5, 5 in each direction,
  and one double per row and column. The three rows of sum four should
  contribute two to each column, and likewise with rows and columns
  interchanged.

The second condition is useful for the border. In a group of degree four,
a row can take one more cell in the two new columns. Splitting each of the
three such groups into alternating pairs gives six rows per new column.
For these six rows to have disjoint interior supports they must partition
the 24 columns, motivating the required sum of two over the three groups.

Up to independent row and column permutations the program produces two
small templates and one large template. Choose two placements of the same
small template with combined row and column sums nine and entries one or
two. Of the 36 positions, 18 now need a total of three and 18 need two.
On the former 18 positions, require each large template to have two doubles
and two zeros. Three placements of the large template must fill the
residual matrix exactly. Encoding 36 digits in base seven lets the program
look up the third placement by subtraction without carries.

## Fill the cells

For each matrix cover create five Boolean variables per orbit, for 850 in
total. Require one colour at each orbit and enforce the matrix counts.
At the border, two offsets of a block cannot both have the same colour.
For every rectangle and colour forbid the assignment making all four
corners that colour. Simultaneous rotation lets us generate only rectangles
whose first row is at the start of a group.

Shifting the local origins of the twelve long cycles allows one colour's
offsets to be fixed along a spanning forest of its nonempty blocks. A
singleton can be put at zero and a double at zero and one. The forest
ensures there is no conflicting choice of origins.

The SAT solver chooses the other offsets and the border. Before printing
a result, the program expands the full board and checks every rectangle.
With the pinned solver, the second matrix cover produced a valid board in
the test run. The [included certificate](colouring26.txt) came from a
broader search of the same cyclic block structure.
