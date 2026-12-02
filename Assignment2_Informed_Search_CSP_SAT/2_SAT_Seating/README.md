# 2. SAT – Seating 100 Guests at 10 Tables

## 1. Problem model
100 guests must be seated at 10 tables with 10 chairs each, such that:
1. pairs from the **conflict list** do not sit at the same table,
2. pairs from the **together list** sit at the same table,
3. at every table the difference between men and women is at most **±3**.

The instance is generated with a fixed seed: 54 men, 46 women, 250 conflict pairs, 20 together pairs.

## 2. Variables

  x(g, t) = true ⇔ guest g sits at table t,  g ∈ {1..100}, t ∈ {1..10}  → **1,000 Boolean variables**

M ⊆ guests are the men, W the women; C is the conflict list, T the together list.

## 3. SAT formula (CNF)

The formula is the conjunction of the following clauses:

| # | Constraint | Clauses |
|---|---|---|
| 1a | every guest sits at **at least one** table | ∀g: `x(g,1) ∨ x(g,2) ∨ … ∨ x(g,10)` |
| 1b | every guest sits at **at most one** table | ∀g, ∀t < t′: `¬x(g,t) ∨ ¬x(g,t′)` |
| 2 | every table has **exactly 10** guests | ∀t: `Σ_g x(g,t) = 10` |
| 3 | gender balance `|M_t − W_t| ≤ 3` | ∀t: `Σ_{g∈M} x(g,t) ≥ 4` and `Σ_{g∈W} x(g,t) ≥ 4` |
| 4 | conflict pairs apart | ∀(a,b) ∈ C, ∀t: `¬x(a,t) ∨ ¬x(b,t)` |
| 5 | together pairs at the same table | ∀(a,b) ∈ T, ∀t: `(¬x(a,t) ∨ x(b,t)) ∧ (x(a,t) ∨ ¬x(b,t))` |
| 6 | symmetry breaking (tables are identical) | `x(1,1)` |

**Why ≥ 4 in (3):** with `M_t + W_t = 10`, `|M_t − W_t| ≤ 3` ⇔ `|2M_t − 10| ≤ 3` ⇔ `3.5 ≤ M_t ≤ 6.5`
⇔ `M_t ∈ {4,5,6}` ⇔ `M_t ≥ 4` and `W_t ≥ 4`.

**Cardinality constraints (2, 3)** `Σ xᵢ ≥ k` / `Σ xᵢ ≤ k` are not clauses by themselves; they are translated to CNF
with the **sequential counter** encoding (Sinz, 2005): auxiliary variables `s(i,j)` mean "at least j of the first i
literals are true", with clauses `xᵢ → s(i,1)`, `s(i−1,j) → s(i,j)`, `xᵢ ∧ s(i−1,j−1) → s(i,j)` and
`xᵢ → ¬s(i−1,k)` for "at most k". This needs O(n·k) clauses instead of the C(n, k+1) clauses of the naive encoding.
(Constraint 1b is the same idea with k = 1.)

## 4. Implementation (`seating.py`)
* The CNF is built with `pysat` (`CardEnc` with `EncType.seqcounter`) and saved in DIMACS format to `seating.cnf`
  (any SAT solver can read it).
* It is solved with the CaDiCaL SAT solver, the model is decoded into tables and every constraint is verified again.

```
pip install python-sat
python seating.py
```

## 5. Results

| | |
|---|---|
| Variables | 23,580 (1,000 x-variables + auxiliary counter variables) |
| Clauses | 48,121 |
| Result | **SAT** in < 0.1 s, all constraints verified |

Every table gets 4–6 men (see `results.txt` for the full seating plan).
With 30 together pairs the same generator produces a group of 9 guests that must sit together but has too many
men for constraint (3) – the solver then correctly proves the instance **UNSAT**.
