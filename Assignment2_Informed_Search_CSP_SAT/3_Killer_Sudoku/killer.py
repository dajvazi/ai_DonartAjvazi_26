import time
from pathlib import Path

from ortools.sat.python import cp_model

RESULT_FILE = Path(__file__).with_name("results.txt")

# Every letter is a cage; the line below the grid gives the sum of each cage.
PUZZLES = {
    "Easy (38 cages)": ("""ccdfghiit jjdfghzit jBBBCDzvv GusmCDyyr uusmIIyrr onnAAHJaa ookkFHqqx bbLkFllwp bKEEeewwp""",
                        "a11 b13 c8 d6 e14 f7 g16 h13 i14 j14 k10 l15 m15 n4 o22 p14 q10 r13 s15 t10 u11 v13 "
                        "w11 x4 y13 z8 A11 B20 C10 D3 E7 F4 G8 H11 I8 J8 K4 L7"),
    "Hard (26 cages)": ("""gghhiiijj ggkhhmijn cokhpllll ckkpppddd cteeeuqqq ttteeuuaa ybbvvuxrz bbwffrrrz bwwwfssrz""",
                        "a11 b20 c13 d9 e30 f13 g21 h23 i27 j7 k24 l20 m5 n8 o9 p18 q17 r33 s7 t13 u22 v8 w18 "
                        "x2 y9 z18"),
}


def parse(grid, sums):
    rows = grid.split()
    cages = {s[0]: (int(s[1:]), []) for s in sums.split()}
    for r in range(9):
        for c in range(9):
            cages[rows[r][c]][1].append((r, c))
    return list(cages.values())


def solve(cages):
    m = cp_model.CpModel()
    x = [[m.NewIntVar(1, 9, f"x{r}{c}") for c in range(9)] for r in range(9)]
    for i in range(9):
        m.AddAllDifferent(x[i])                                                   # rows
        m.AddAllDifferent([x[r][i] for r in range(9)])                           # columns
        m.AddAllDifferent([x[i // 3 * 3 + k // 3][i % 3 * 3 + k % 3] for k in range(9)])   # boxes
    for total, cells in cages:                                                    # cages
        cage = [x[r][c] for r, c in cells]
        m.AddAllDifferent(cage)
        m.Add(sum(cage) == total)
    solver = cp_model.CpSolver()
    status = solver.Solve(m)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None, solver
    return [[solver.Value(v) for v in row] for row in x], solver


def check(board, cages):
    units = [row for row in board] + [list(c) for c in zip(*board)] + \
            [[board[b // 3 * 3 + k // 3][b % 3 * 3 + k % 3] for k in range(9)] for b in range(9)]
    return all(sorted(u) == list(range(1, 10)) for u in units) and \
        all(sum(board[r][c] for r, c in cells) == s and len({board[r][c] for r, c in cells}) == len(cells)
            for s, cells in cages)


if __name__ == "__main__":
    lines = ["KILLER SUDOKU - Constraint Programming (OR-Tools CP-SAT)"]
    for name, (grid, sums) in PUZZLES.items():
        cages = parse(grid, sums)
        t0 = time.time()
        board, solver = solve(cages)
        elapsed = time.time() - t0
        lines.append(f"\n===== {name} =====")
        lines += ["Cages:  " + "  ".join(grid.split()[:5]), "        " + "  ".join(grid.split()[5:])]
        lines.append("Solution:")
        for r in range(9):
            if r in (3, 6):
                lines.append("------+-------+------")
            lines.append("{} {} {} | {} {} {} | {} {} {}".format(*board[r]))
        lines.append(f"time: {elapsed:.3f} s, branches: {solver.NumBranches()}, conflicts: {solver.NumConflicts()}, "
                     f"valid: {check(board, cages)}")
    text = "\n".join(lines)
    print(text)
    RESULT_FILE.write_text(text + "\n", encoding="utf-8")
