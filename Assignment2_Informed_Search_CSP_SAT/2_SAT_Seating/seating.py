import random
import time
from itertools import combinations
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Cadical153

RESULT_FILE = Path(__file__).with_name("results.txt")
GUESTS, TABLES, SEATS, MAX_DIFF = 100, 10, 10, 3


def make_instance(seed=7, n_conflicts=250, n_together=20):
    rnd = random.Random(seed)
    male = [rnd.random() < 0.5 for _ in range(GUESTS)]
    pairs = list(combinations(range(GUESTS), 2))
    rnd.shuffle(pairs)
    conflicts, together = pairs[:n_conflicts], pairs[n_conflicts:n_conflicts + n_together]
    return male, conflicts, together


def build_cnf(male, conflicts, together):
    pool = IDPool()
    x = lambda g, t: pool.id(("x", g, t))          # x(g,t) = guest g sits at table t
    cnf = CNF()
    enc = dict(vpool=pool, encoding=EncType.seqcounter)
    for g in range(GUESTS):                        # (1) every guest at exactly one table
        cnf.extend(CardEnc.equals([x(g, t) for t in range(TABLES)], 1, **enc).clauses)
    men = [g for g in range(GUESTS) if male[g]]
    women = [g for g in range(GUESTS) if not male[g]]
    low = (SEATS - MAX_DIFF + 1) // 2              # |M - W| <= 3 and M + W = 10  =>  M, W >= 4
    for t in range(TABLES):
        cnf.extend(CardEnc.equals([x(g, t) for g in range(GUESTS)], SEATS, **enc).clauses)   # (2) 10 seats
        cnf.extend(CardEnc.atleast([x(g, t) for g in men], low, **enc).clauses)              # (3) gender
        cnf.extend(CardEnc.atleast([x(g, t) for g in women], low, **enc).clauses)
        for a, b in conflicts:                     # (4) not at the same table
            cnf.append([-x(a, t), -x(b, t)])
        for a, b in together:                      # (5) at the same table: x(a,t) <-> x(b,t)
            cnf.extend([[-x(a, t), x(b, t)], [x(a, t), -x(b, t)]])
    cnf.append([x(0, 0)])                          # symmetry breaking: guest 0 at table 0
    return cnf, x


def check(table, male, conflicts, together):
    sizes = [table.count(t) for t in range(TABLES)]
    gender = [abs(sum(1 if male[g] else -1 for g in range(GUESTS) if table[g] == t)) for t in range(TABLES)]
    return (all(s == SEATS for s in sizes) and all(d <= MAX_DIFF for d in gender)
            and all(table[a] != table[b] for a, b in conflicts) and all(table[a] == table[b] for a, b in together))


if __name__ == "__main__":
    male, conflicts, together = make_instance()
    cnf, x = build_cnf(male, conflicts, together)
    cnf.to_file(Path(__file__).with_name("seating.cnf"))
    t0 = time.time()
    with Cadical153(bootstrap_with=cnf.clauses) as solver:
        sat = solver.solve()
        model = set(solver.get_model() or [])
    elapsed = time.time() - t0
    lines = ["SAT - SEATING 100 GUESTS AT 10 TABLES",
             f"Men: {sum(male)}, women: {GUESTS - sum(male)}, conflict pairs: {len(conflicts)}, "
             f"together pairs: {len(together)}",
             f"CNF: {cnf.nv} variables ({GUESTS * TABLES} x-variables), {len(cnf.clauses)} clauses",
             f"Result: {'SAT' if sat else 'UNSAT'} in {elapsed:.3f} s"]
    if sat:
        table = [next(t for t in range(TABLES) if x(g, t) in model) for g in range(GUESTS)]
        for t in range(TABLES):
            people = [g for g in range(GUESTS) if table[g] == t]
            m = sum(male[g] for g in people)
            lines.append(f"Table {t + 1:2d}: M{m} W{len(people) - m}  " +
                         " ".join(f"G{g + 1}{'m' if male[g] else 'w'}" for g in people))
        lines.append(f"All constraints satisfied: {check(table, male, conflicts, together)}")
    text = "\n".join(lines)
    print(text)
    RESULT_FILE.write_text(text + "\n", encoding="utf-8")
