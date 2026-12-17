# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun competition](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/wr0ld/makefun-futoshiki-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/wr0ld/makefun-futoshiki-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the make.fun competition
[Futoshiki Blitz: Fastest Inequality Grid Solver](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989):
solve batches of Futoshiki puzzles (N×N Latin squares with inequality
clues, 4 ≤ N ≤ 8) in the least total CPU time.

## Approach

`main.py` keeps each cell's possible values as a bitmask and propagates
with a work queue: a settled cell removes its value from its row and
column, and each inequality `a < b` trims `b` above `min(a)` and `a`
below `max(b)`, carrying bounds through still-empty cells. After the
queue drains it applies hidden singles (a value that fits in only one
cell of a row or column goes there) and repeats. Search branches on
the cell with the fewest candidates (inequality degree breaking ties),
trying its least-constraining value first with binary branching
(assign the value, else remove it).

## Run

In grading the program reads the batch from `/input/<id>.in` (or
`$MAKEFUN_INPUT_DIR`) and writes the solved grids to
`/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`):

```sh
python3 -P -s main.py
```

Run by hand with no input directory, it reads puzzles from standard
input and prints the solved grids instead.
