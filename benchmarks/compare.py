"""
benchmarks/compare.py

Runs every algorithm on the same levels and prints / saves the numbers used in
docs/analysis.md.

Output:
    a table per level group on the screen
    benchmarks/results.csv      one row per (level, algorithm)
    benchmarks/nodes_chart.png  only if matplotlib is installed
"""

import importlib
import os
import sys

from game.grid import load_level
from game.levels import LEVELS, DEPTHS, UNSOLVABLE
from game.generator import generate_level

# Backtracking without a depth limit can recurse very deep.
sys.setrecursionlimit(100000)

NODE_LIMIT = 200000         # same number as NODE_LIMIT inside the solvers
UNSOLVABLE_DEPTH = 12

# ---------------------------------------------------------------
# Algorithms: (name, module, function, needs_depth)
# needs_depth is True for the solver that takes a max_depth argument.
# A module that does not exist yet is skipped, so greedy, divide and conquer
# and DP only need their line to be uncommented / kept here.
# ---------------------------------------------------------------
ALGORITHM_SPECS = [
    ("Backtracking, no pruning", "algorithms.backtracking", "solve", True),
    ("Backtracking, with pruning", "algorithms.b_p", "solve", False),
    ("B&B regular", "algorithms.bnb", "solve", False),
    ("B&B 1-to-1 matching", "algorithms.bnb_matching", "solve", False),
    ("Greedy", "algorithms.greedy", "solve", False),
    ("Divide and conquer", "algorithms.divide_conquer", "solve", False),
    ("DP original", "algorithms.dp_original", "solve", False),
    ("DP variant", "algorithms.dp_variant", "solve", False),
]

# ---------------------------------------------------------------
# Level groups: (group name, list of (level name, level lines, depth))
# depth is only used by the backtracking without pruning.
# The generated levels use fixed seeds, so every run gives the same numbers.
# ---------------------------------------------------------------
def hand_made_levels():
    levels = []
    for i in range(len(LEVELS)):
        levels.append(("Level " + str(i + 1), LEVELS[i], DEPTHS[i]))
    levels.append(("Unsolvable", UNSOLVABLE, UNSOLVABLE_DEPTH))
    return levels


def generated_levels(rows, boxes, steps, how_many):
    levels = []
    seed = 0
    while len(levels) < how_many and seed < how_many * 3:
        lines, solution = generate_level(rows, rows, boxes, steps, seed=seed)
        if lines is not None:
            levels.append(("seed " + str(seed), lines, steps))
        seed += 1
    return levels


def level_groups():
    return [
        ("Hand-made levels", hand_made_levels()),
        ("Generated 6x6, 1 box, 8 steps", generated_levels(6, 1, 8, 10)),
        ("Generated 6x6, 2 boxes, 10 steps", generated_levels(6, 2, 10, 10)),
        ("Generated 7x7, 3 boxes, 12 steps", generated_levels(7, 3, 12, 10)),
    ]


# ---------------------------------------------------------------
# Loading and running
# ---------------------------------------------------------------
def load_algorithms():
    algorithms = []
    for name, module_name, function_name, needs_depth in ALGORITHM_SPECS:
        try:
            module = importlib.import_module(module_name)
            function = getattr(module, function_name)
        except (ImportError, AttributeError):
            print("Skipping '" + name + "' (" + module_name + "." + function_name + " not found)")
            continue
        algorithms.append((name, function, needs_depth))
    return algorithms


def run_one(function, needs_depth, lines, depth):
    # Returns a dict with the numbers of one run.
    level = load_level(lines)
    try:
        if needs_depth:
            path, stats = function(level, max_depth=depth)
        else:
            path, stats = function(level)
    except RecursionError:
        return {"status": "recursion error"}

    s = stats.summary()
    if path is not None:
        status = "solved"
    elif s["Nodes generated"] >= NODE_LIMIT:
        status = "node limit"
    else:
        status = "no solution"

    return {
        "status": status,
        "length": len(path) if path is not None else None,
        "generated": s["Nodes generated"],
        "illegal": s["Nodes illegal"],
        "pruned": s["Nodes Pruned"],
        "ratio": s["Pruning Ratio"],
        "ms": s["Runtime"] * 1000,
    }


def median(numbers):
    numbers = sorted(numbers)
    if len(numbers) == 0:
        return None
    middle = len(numbers) // 2
    if len(numbers) % 2 == 1:
        return numbers[middle]
    return (numbers[middle - 1] + numbers[middle]) / 2


def show(value, digits=0):
    if value is None:
        return "-"
    return format(value, "." + str(digits) + "f")


# ---------------------------------------------------------------
# Printing
# ---------------------------------------------------------------
HEADER = ["Algorithm", "Status", "Length", "Generated", "Illegal", "Pruned", "Ratio", "ms"]
WIDTHS = [28, 14, 8, 11, 9, 9, 7, 9]


def print_row(cells):
    line = ""
    for i in range(len(cells)):
        line += str(cells[i]).ljust(WIDTHS[i])
    print(line)


def print_table(rows):
    print_row(HEADER)
    print("-" * sum(WIDTHS))
    for row in rows:
        print_row(row)


# ---------------------------------------------------------------
# One group: run everything, print the table, return the csv rows
# ---------------------------------------------------------------
def run_group(group_name, levels, algorithms):
    print("")
    print("=== " + group_name + " ===")
    csv_rows = []
    table = []
    per_level = len(levels) > 1 and group_name.startswith("Hand")

    for name, function, needs_depth in algorithms:
        results = []
        for level_name, lines, depth in levels:
            result = run_one(function, needs_depth, lines, depth)
            result["level"] = level_name
            results.append(result)
            csv_rows.append([group_name, level_name, name, result["status"],
                             result.get("length"), result.get("generated"),
                             result.get("illegal"), result.get("pruned"),
                             result.get("ratio"), result.get("ms")])

        if per_level:
            # hand-made levels: one line per level and algorithm
            continue

        solved = [r for r in results if r["status"] == "solved"]
        ran = [r for r in results if "generated" in r]
        table.append([
            name,
            str(len(solved)) + "/" + str(len(results)),
            show(median([r["length"] for r in solved]), 1),
            show(median([r["generated"] for r in ran])),
            show(median([r["illegal"] for r in ran])),
            show(median([r["pruned"] for r in ran])),
            show(median([r["ratio"] for r in ran]), 2),
            show(median([r["ms"] for r in ran]), 1),
        ])

    if per_level:
        for level_name, lines, depth in levels:
            print("")
            print(level_name)
            rows = []
            for row in csv_rows:
                if row[1] == level_name:
                    status = row[3]
                    rows.append([row[2], status, show(row[4]), show(row[5]), show(row[6]),
                                 show(row[7]), show(row[8], 2), show(row[9], 1)])
            print_table(rows)
    else:
        print("(medians over " + str(len(levels)) + " levels)")
        print_table(table)

    return csv_rows, table


# ---------------------------------------------------------------
# CSV and chart
# ---------------------------------------------------------------
def save_csv(csv_rows):
    folder = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(folder, "results.csv")
    out = open(path, "w")
    out.write("group,level,algorithm,status,length,generated,illegal,pruned,ratio,ms\n")
    for row in csv_rows:
        cells = []
        for cell in row:
            cells.append("" if cell is None else str(cell))
        out.write(",".join(cells) + "\n")
    out.close()
    print("")
    print("Saved " + path)


def save_chart(tables):
    # One bar chart: median nodes generated per algorithm, for the biggest group.
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib is not installed, chart skipped")
        return

    group_name, table = tables[-1]
    names = []
    nodes = []
    for row in table:
        if row[3] != "-":
            names.append(row[0])
            nodes.append(float(row[3]))

    plt.figure(figsize=(9, 4.5))
    plt.barh(names, nodes)
    plt.xscale("log")
    plt.xlabel("Nodes generated (median, log scale)")
    plt.title(group_name)
    plt.tight_layout()

    folder = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(folder, "nodes_chart.png")
    plt.savefig(path)
    print("Saved " + path)


def main():
    algorithms = load_algorithms()
    if len(algorithms) == 0:
        print("No algorithm could be loaded.")
        return

    all_rows = []
    tables = []
    for group_name, levels in level_groups():
        csv_rows, table = run_group(group_name, levels, algorithms)
        all_rows += csv_rows
        if len(table) > 0:
            tables.append((group_name, table))

    save_csv(all_rows)
    save_chart(tables)
