# 3. Killer Sudoku – Constraint Programming (CSP)

## 1. Problem model
A 9×9 Sudoku with **no given digits**. The grid is divided into **cages**; for every cage the sum of its cells is given
([sudoku.com/killer](https://sudoku.com/killer)). The usual Sudoku rules hold, and in addition the digits in a cage
must add up to the cage sum and must not repeat inside the cage.

## 2. CSP representation

| Element | Description |
|---|---|
| **Variables** | `X(r, c)`, r, c ∈ {0..8} – 81 variables |
| **Domain** | D = {1, …, 9} |
| **Constraints** | `AllDifferent` on 9 rows, 9 columns, 9 boxes (27) |
| | for every cage K with sum S: `AllDifferent(X(K))` and `Σ_{(r,c)∈K} X(r,c) = S` |

## 3. Implementation (`killer.py`)
* A puzzle is written compactly: a 9×9 grid of letters (one letter = one cage) and the sum of each letter.
* The model is built with **Google OR-Tools CP-SAT**: `AddAllDifferent` for the 27 Sudoku units and the cages
  and a linear constraint for each cage sum. The solver uses constraint propagation (domain filtering of
  `AllDifferent` and of the sums) combined with search and clause learning.
* The solution is checked again independently (`check`).
* The two puzzles were created from a solved grid by growing random cages and keeping only partitions for which
  CP-SAT proves that the solution is **unique**.

```
pip install ortools
python killer.py
```

## 4. Results

| Puzzle | Cages | Branches | Conflicts | Time | Valid |
|---|---|---|---|---|---|
| Easy | 38 (size 1–3) | 0 | 0 | ~0.01 s | ✔ |
| Hard | 26 (size 1–5) | 7,379 | 39 | ~0.06 s | ✔ |

On the easy puzzle propagation alone (small cages have few digit combinations) solves the grid without any search
branch. Larger cages allow many more combinations, so the hard puzzle needs real search, but it is still solved in
well under a second. Full grids are in `results.txt`.
