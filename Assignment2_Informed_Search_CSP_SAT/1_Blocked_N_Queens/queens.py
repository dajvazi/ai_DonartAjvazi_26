import heapq
import random
import time
from pathlib import Path

RESULT_FILE = Path(__file__).with_name("results.txt")
INF = float("inf")
LIMIT = 3_000                         # max expanded nodes per run
INSTANCES = [(8, 0.10, 1), (16, 0.15, 2), (24, 0.25, 3), (32, 0.15, 4), (64, 0.10, 5)]   # (N, blocked ratio, seed)


def make_instance(n, ratio, seed):
    rnd = random.Random(seed)
    return set(rnd.sample([(r, c) for r in range(n) for c in range(n)], int(ratio * n * n)))


def safe_cells(n, blocked, queens):
    """{row: safe columns} for every row that has no queen yet."""
    rows, cols = {r for r, _ in queens}, {c for _, c in queens}
    d1, d2 = {r - c for r, c in queens}, {r + c for r, c in queens}
    return {r: [c for c in range(n) if c not in cols and r - c not in d1 and r + c not in d2
                and (r, c) not in blocked] for r in range(n) if r not in rows}


def matching(rows):
    """Kuhn's algorithm: size of a maximum matching rows -> distinct columns."""
    owner = {}

    def augment(i, seen):
        for c in rows[i]:
            if c not in seen:
                seen.add(c)
                if c not in owner or augment(owner[c], seen):
                    owner[c] = i
                    return True
        return False
    return sum(augment(i, set()) for i in range(len(rows)))


# ---- heuristics: h(s) estimates the number of queens still to place --------------------------
def h1(n, free):                      # remaining queens
    return len(free)


def h2(n, free):                      # remaining queens + forward checking (dead row -> inf)
    return INF if not all(free.values()) else len(free)


def h3(n, free):                      # constrainedness: sum N/|free row|  (NOT admissible)
    return INF if not all(free.values()) else sum(n / len(f) for f in free.values())


def h4(n, free):                      # proposed: remaining queens, inf if rows cannot get distinct columns
    return len(free) if h2(n, free) < INF and matching(list(free.values())) == len(free) else INF


HEURISTICS = {"h1 remaining": (h1, None), "h2 forward-check": (h2, None),
              "h3 constrainedness": (h3, None), "h4 matching + h3 tie": (h4, h3)}


def astar(n, blocked, h, tie=None):
    start = frozenset()
    free = safe_cells(n, blocked, start)
    heap, nodes, count = [(h(n, free), 0, 0, 0, start)], 0, 0
    while heap and nodes < LIMIT:
        f, _, _, _, cols = heapq.heappop(heap)
        nodes += 1
        if len(cols) == n:
            return dict(cols), nodes
        free = safe_cells(n, blocked, cols)
        row = min(free, key=lambda r: len(free[r]))          # expand the most constrained row (MRV)
        for c in free[row]:
            child = cols | {(row, c)}
            free = safe_cells(n, blocked, child)
            hc = h(n, free)
            if hc < INF:
                count += 1
                g = len(child)
                heapq.heappush(heap, (g + hc, -g, tie(n, free) if tie else 0, count, child))
    return None, nodes


def board_lines(n, blocked, cols):
    return ["".join("Q" if c == cols[r] else "#" if (r, c) in blocked else "." for c in range(n))
            for r in range(n)]


def valid(n, blocked, cols):
    q = cols.items()
    return len(cols) == n and len({c for _, c in q}) == n and not any(p in blocked for p in q) \
        and len({r - c for r, c in q}) == n and len({r + c for r, c in q}) == n


if __name__ == "__main__":
    lines = ["BLOCKED N-QUEENS - A* search", f"node limit = {LIMIT}"]
    for n, ratio, seed in INSTANCES:
        blocked = make_instance(n, ratio, seed)
        lines.append(f"\n===== N = {n}, blocked = {len(blocked)} cells (seed {seed}) =====")
        best = None
        for name, (h, tie) in HEURISTICS.items():
            t0 = time.time()
            cols, nodes = astar(n, blocked, h, tie)
            status = "solved" if cols and valid(n, blocked, cols) else "limit reached"
            lines.append(f"{name:22s} nodes = {nodes:7d}  time = {time.time() - t0:8.3f} s  {status}")
            best = best or cols
        if best and n <= 16:
            lines += board_lines(n, blocked, best)
        elif best:
            lines.append(f"queen columns: {[best[r] for r in range(n)]}")
    text = "\n".join(lines)
    print(text)
    RESULT_FILE.write_text(text + "\n", encoding="utf-8")
