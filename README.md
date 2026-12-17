[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/yongkangz531-hash/futoshiki-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/yongkangz531-hash/futoshiki-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

# Futoshiki Blitz: Fastest Inequality Grid Solver

Entry for the make.fun bounty [Futoshiki Blitz: Fastest Inequality Grid Solver](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989).

`main.py` reads one batch of Futoshiki puzzles (sizes 4-8, givens plus
inequalities) from the single file in `/input` and writes every solved
grid to `/output`.

How it stays fast:

- Each cell's possible values are a bitmask (bit v = value v still
  possible), so domain updates are single integer operations.
- Propagation is queue-driven, never a full sweep: a cell reduced to one
  value removes it from its row and column, and each inequality pushes
  the other cell's bound (the smaller cell stays below the larger one's
  largest value, the larger above the smaller one's smallest), carrying
  bounds through empty cells and along inequality chains.
- After the queue drains, hidden singles are placed: a value that fits
  in only one cell of a row or column must go there (found with two
  bitmask accumulators per row/column), which feeds the queue again.
- Search branches on the open cell with the fewest values left, ties
  broken toward the cell in the most inequalities, copying the small
  domain list per guess.
- The whole input is parsed in one `map(int, data.split())` pass, and
  peer/unit tables are cached per grid size across the batch.

Verified byte-for-byte against the kit's three public examples, and on
24 self-generated minimal-clue 7x7/8x8 puzzles (unique solution checked
by counting) whose solutions it reproduced.
