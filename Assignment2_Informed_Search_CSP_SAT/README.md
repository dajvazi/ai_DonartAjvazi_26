# Second Assignment – Informed Search, CSP, SAT and Metaheuristics

**Student:** Donart Ajvazi

**Requirement:** Python 3, `pip install -r requirements.txt` (`python-sat` for task 2, `ortools` for task 3;
tasks 1 and 4 use only the standard library)

## Structure

```
Assignment2_Informed_Search_CSP_SAT/
├── README.md · requirements.txt
├── 1_Blocked_N_Queens/      README.md · queens.py  · results.txt          (A* + 4 heuristics)
├── 2_SAT_Seating/           README.md · seating.py · results.txt          (SAT / CNF + CaDiCaL)
├── 3_Killer_Sudoku/         README.md · killer.py  · results.txt          (CSP / OR-Tools CP-SAT)
└── 4_Torso_Decompositions/  README.md · torso.py   · results.txt · data/  (GRASP + Simulated Annealing)
```

## Running

| Task | Method | Command |
|---|---|---|
| 1. Blocked N-Queens | A* with heuristics h1–h4 | `python 1_Blocked_N_Queens/queens.py` |
| 2. SAT seating | CNF formula + SAT solver | `python 2_SAT_Seating/seating.py` |
| 3. Killer Sudoku | Constraint Programming | `python 3_Killer_Sudoku/killer.py` |
| 4. Torso Decompositions | GRASP + Simulated Annealing | `python 4_Torso_Decompositions/torso.py [easy medium hard]` |

Each program prints its result and saves it to `results.txt` in its own folder. Times depend on the computer.

## Summary of results

| Task | Result |
|---|---|
| Blocked N-Queens | Solved for N = 8 … 64; the proposed admissible heuristic h4 expands the fewest nodes (100 nodes for N = 64) |
| SAT seating | 1,000 x-variables, 48,121 clauses; SAT in < 0.1 s, all constraints verified |
| Killer Sudoku | Easy and Hard puzzles solved (unique solutions) in < 0.1 s |
| Torso Decompositions | Pareto fronts of 20 solutions for easy, medium and hard; width of the full graph lowered from 25 → 19 (easy) and 281 → 270 (medium) |
