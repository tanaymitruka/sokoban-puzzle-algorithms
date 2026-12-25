# Sokoban Puzzle Algorithms

A playable **Sokoban** puzzle with **User** and **Computer** modes, built to compare five algorithm design techniques on the same PSPACE-complete problem: **Backtracking**, **Branch & Bound**, **Greedy**, **Divide & Conquer**, and **Dynamic Programming**. The search tree and every pruning decision are logged and visualised.

---

## The Puzzle

1. The player moves up, down, left, or right on a grid with walls.
2. Walking into a box **pushes** it one cell, but only if the cell behind it is free (no wall, no other box).
3. Boxes can only be **pushed, never pulled**, and only one box at a time.
4. The level is solved when **every box is on a goal**.

> **Note:** Sokoban is PSPACE-complete and its state space grows very fast, so every exact approach is exponential in the worst case. This project analyses how each algorithm design technique behaves in practice on small levels.

---

## Level Format

Levels are written as text, one line per row:

| Symbol | Meaning |
|--------|---------|
| `#` | wall |
| ` ` (space) | floor |
| `.` | goal |
| `$` | box |
| `*` | box on a goal |
| `@` | player |
| `+` | player on a goal |

---

## Game Modes

### 1. User Mode
- Move with the arrow keys or WASD, pushing boxes.
- Includes **Undo**, **Restart**, **Hint**, and **Next Level** controls.

### 2. Computer Mode
- Choose an algorithm and watch it solve step by step.
- Inspect the live **pruning log** and **search tree visualisation**.

---

## Algorithms Implemented

| # | Technique | Notes |
|---|-----------|-------|
| 1 | **Backtracking** | Depth-first search over moves, undoing failed branches (prunes: wall, blocked push, deadlock, visited state) |
| 2 | **Branch & Bound** | Finds the fewest-move solution, cutting branches with a lower bound on the remaining moves |
| 3 | **Greedy** | Always takes the move that most reduces the box-to-goal distance |
| 4 | **Divide & Conquer** | Splits the boxes into groups, solves each sub-level, and merges the results |
| 5 | **Dynamic Programming** | Memoised over (player, boxes): original problem (`dp_original.py`) & variant (`dp_variant.py`) |

---

## Project Structure

```text
sokoban-puzzle-algorithms/
├── README.md
├── main.py                  # entry point, launches the UI
├── game/
│   ├── grid.py              # level (walls, goals) and state (player, boxes)
│   ├── levels.py            # hand-made levels in the text format
│   ├── generator.py         # level generator with a guaranteed solution
│   └── validator.py         # rule checking
├── algorithms/
│   ├── common.py            # SearchStats, logging, shared helpers
│   ├── backtracking.py
│   ├── branch_bound.py
│   ├── greedy.py
│   ├── divide_conquer.py
│   ├── dp_original.py       # DP on the original problem
│   └── dp_variant.py        # DP on the variant
├── ui/
│   ├── user_mode.py
│   ├── cpu_mode.py
│   └── tree_view.py         # search tree and pruning visualisation
├── benchmarks/
│   └── compare.py           # outputs the tables and plots of all algorithms
├── docs/
│   └── analysis.md          # complexity analysis and findings
└── tests/

```