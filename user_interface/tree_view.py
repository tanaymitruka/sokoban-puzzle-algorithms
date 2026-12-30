"""
ui/tree_view.py

Shows what a search did: the search tree with the pruned branches in red,
and a depth profile (how many nodes of each kind at each depth).

NO rules and NO solver code here. It only reads stats.tree_log, the list that
SearchStats.record_node fills: one tuple (depth, cell, status, rule) per node,
in the order the nodes were created.

Tree:     built from that order, which is exact for the two BACKTRACKING versions
          (depth first). The parent of a node at depth d is the last "ok" node at
          depth d - 1 that came before it.
Profile:  works for every algorithm (the B&B versions are best-first, so their
          log order does not say who the parent is and no tree is drawn for them).

Run from the top folder:
    python -m ui.tree_view

Keys:
    1..9    select an algorithm            N   next level (the last one is unsolvable)
    V       tree / depth profile           I   show / hide the illegal moves
    + / -   more / fewer nodes in the tree LEFT / RIGHT   scroll the tree
    ESC     quit
"""

import pygame

from game.grid import load_level
from game.levels import LEVELS, DEPTHS, UNSOLVABLE
from user_interface.computer_mode import load_algorithms

WIDTH = 1280
HEIGHT = 720
TOP = 120               # height of the header with the text and the legend
X_STEP = 20             # horizontal distance between two leaves
MARGIN = 30

BACKGROUND = (30, 30, 30)
TEXT = (255, 255, 255)
EDGE = (110, 110, 110)
OK = (90, 150, 230)
SOLUTION = (255, 200, 0)
ILLEGAL = (130, 130, 130)
PRUNED = (220, 60, 60)

STATUS_COLOUR = {"ok": OK, "solution": SOLUTION, "illegal": ILLEGAL, "pruned": PRUNED}


# ---------------------------------------------------------------
# Building the tree from the log
# ---------------------------------------------------------------
def build_nodes(tree_log):
    # Returns a list of dicts: depth, cell, status, rule, parent (index or None)
    nodes = []
    last_ok = {}                    # depth -> index of the last "ok" node at that depth
    for i in range(len(tree_log)):
        depth, cell, status, rule = tree_log[i]
        parent = None
        if depth > 0:
            parent = last_ok.get(depth - 1)
        nodes.append({"depth": depth, "cell": cell, "status": status,
                      "rule": rule, "parent": parent})
        if status == "ok":
            last_ok[depth] = i
    return nodes


def choose_visible(nodes, max_nodes, show_illegal):
    # The first max_nodes nodes (a prefix of the log, so every parent is included).
    visible = []
    for i in range(len(nodes)):
        if len(visible) >= max_nodes:
            break
        if nodes[i]["status"] == "illegal" and not show_illegal:
            continue
        visible.append(i)
    return visible


def layout(nodes, visible):
    # Returns {index: x} with x in "leaf units". Leaves get 0, 1, 2... in order,
    # a node with children sits in the middle of its children.
    children = {}
    for i in visible:
        children[i] = []
    for i in visible:
        parent = nodes[i]["parent"]
        if parent is not None and parent in children:
            children[parent].append(i)

    x = {}
    next_leaf = 0
    for i in visible:                       # preorder: leaves are met left to right
        if len(children[i]) == 0:
            x[i] = next_leaf
            next_leaf += 1
    for i in reversed(visible):             # children come after their parent in the list
        if len(children[i]) > 0:
            total = 0
            for child in children[i]:
                total += x[child]
            x[i] = total / len(children[i])
    return x


def solution_nodes(nodes):
    # Indexes of the nodes on the way from the root to the "solution" node.
    on_path = set()
    for i in range(len(nodes)):
        if nodes[i]["status"] == "solution":
            while i is not None:
                on_path.add(i)
                i = nodes[i]["parent"]
    return on_path


def width_in_leaves(x):
    biggest = 0
    for i in x:
        if x[i] > biggest:
            biggest = x[i]
    return biggest + 1


# ---------------------------------------------------------------
# Drawing the tree
# ---------------------------------------------------------------
def draw_tree(screen, small_font, nodes, max_nodes, show_illegal, scroll):
    # Returns (nodes drawn, width of the whole tree in pixels).
    visible = choose_visible(nodes, max_nodes, show_illegal)
    if len(visible) == 0:
        return 0, 0
    x = layout(nodes, visible)

    max_depth = 0
    for i in visible:
        if nodes[i]["depth"] > max_depth:
            max_depth = nodes[i]["depth"]

    available = HEIGHT - TOP - 2 * MARGIN
    y_step = min(70, available / max(1, max_depth))
    on_path = solution_nodes(nodes)

    def position(i):
        px = MARGIN + x[i] * X_STEP - scroll
        py = TOP + MARGIN + nodes[i]["depth"] * y_step
        return int(px), int(py)

    # edges first, so the circles are drawn on top
    for i in visible:
        parent = nodes[i]["parent"]
        if parent is None or parent not in x:
            continue
        colour = EDGE
        if nodes[i]["status"] == "pruned":
            colour = PRUNED
        if i in on_path and parent in on_path:
            colour = SOLUTION
        pygame.draw.line(screen, colour, position(parent), position(i), 1)

    for i in visible:
        px, py = position(i)
        if px < -20 or px > WIDTH + 20:
            continue
        pygame.draw.circle(screen, STATUS_COLOUR[nodes[i]["status"]], (px, py), 5)
        if nodes[i]["status"] == "pruned":
            label = small_font.render(nodes[i]["rule"], True, PRUNED)
            screen.blit(label, (px - 7, py + 7))

    return len(visible), MARGIN * 2 + width_in_leaves(x) * X_STEP


# ---------------------------------------------------------------
# Drawing the depth profile
# ---------------------------------------------------------------
def profile_counts(tree_log):
    # Returns {depth: [ok_or_solution, pruned, illegal]}
    counts = {}
    for depth, cell, status, rule in tree_log:
        if depth not in counts:
            counts[depth] = [0, 0, 0]
        if status == "pruned":
            counts[depth][1] += 1
        elif status == "illegal":
            counts[depth][2] += 1
        else:
            counts[depth][0] += 1
    return counts


def draw_profile(screen, font, tree_log):
    counts = profile_counts(tree_log)
    if len(counts) == 0:
        return

    max_depth = max(counts)
    rows = 24
    bucket = max_depth // rows + 1          # depths per row when there are many

    grouped = {}
    for depth in counts:
        row = depth // bucket
        if row not in grouped:
            grouped[row] = [0, 0, 0]
        for k in range(3):
            grouped[row][k] += counts[depth][k]

    biggest = 0
    for row in grouped:
        if sum(grouped[row]) > biggest:
            biggest = sum(grouped[row])

    bar_left = 150
    bar_width = WIDTH - bar_left - 200
    row_height = (HEIGHT - TOP - 2 * MARGIN) / (max(grouped) + 1)
    row_height = min(row_height, 26)

    for row in sorted(grouped):
        y = int(TOP + MARGIN + row * row_height)
        if bucket == 1:
            name = "depth " + str(row)
        else:
            name = "depth " + str(row * bucket) + "-" + str(row * bucket + bucket - 1)
        screen.blit(font.render(name, True, TEXT), (MARGIN, y))

        left = bar_left
        total = 0
        for k, colour in enumerate([OK, PRUNED, ILLEGAL]):
            width = int(grouped[row][k] / biggest * bar_width)
            pygame.draw.rect(screen, colour, (left, y, width, int(row_height) - 4))
            left += width
            total += grouped[row][k]
        screen.blit(font.render(str(total), True, TEXT), (left + 8, y))


# ---------------------------------------------------------------
# The window
# ---------------------------------------------------------------
def run_algorithm(solver, lines, depth):
    # solver is the function made by computer_mode.load_algorithms: solver(level, depth)
    return solver(load_level(lines), depth)


def draw_header(screen, font, small_font, algorithm_name, level_name, stats, mode, message):
    lines = [algorithm_name + "   |   " + level_name + "   |   view: " + mode]
    if stats is not None:
        s = stats.summary()
        lines.append("generated " + str(s["Nodes generated"]) + "   illegal " + str(s["Nodes illegal"])
                     + "   pruned " + str(s["Nodes Pruned"]) + "   by rule " + str(s["Pruned by rule"]))
    if message != "":
        lines.append(message)
    y = 10
    for line in lines:
        screen.blit(font.render(line, True, TEXT), (MARGIN, y))
        y += 24

    # legend
    x = MARGIN
    y = TOP - 30
    for name, colour in [("ok", OK), ("solution", SOLUTION), ("pruned (rule)", PRUNED),
                         ("illegal", ILLEGAL)]:
        pygame.draw.circle(screen, colour, (x, y + 8), 5)
        screen.blit(small_font.render(name, True, TEXT), (x + 10, y))
        x += 130
    help_text = "1-9 algorithm  N level  V view  I illegal  +/- nodes  arrows scroll  ESC"
    screen.blit(small_font.render(help_text, True, TEXT), (x + 20, y))


def main():
    algorithms = load_algorithms()
    if len(algorithms) == 0:
        print("No algorithm could be loaded.")
        return

    all_levels = []
    for i in range(len(LEVELS)):
        all_levels.append(("Level " + str(i + 1), LEVELS[i], DEPTHS[i]))
    all_levels.append(("Unsolvable level", UNSOLVABLE, 12))

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Sokoban - search tree")
    font = pygame.font.Font(None, 26)
    small_font = pygame.font.Font(None, 20)

    algorithm_index = 0
    level_index = 0
    mode = "tree"
    show_illegal = False
    max_nodes = 120
    scroll = 0
    need_run = True
    stats = None
    nodes = []

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_v:
                    if mode == "tree":
                        mode = "profile"
                    else:
                        mode = "tree"
                elif event.key == pygame.K_i:
                    show_illegal = not show_illegal
                elif event.key == pygame.K_n:
                    level_index = (level_index + 1) % len(all_levels)
                    need_run = True
                elif event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                    max_nodes = min(2000, max_nodes + 40)
                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    max_nodes = max(20, max_nodes - 40)
                elif event.key == pygame.K_LEFT:
                    scroll = max(0, scroll - 200)
                elif event.key == pygame.K_RIGHT:
                    scroll += 200
                elif pygame.K_1 <= event.key <= pygame.K_9:
                    index = event.key - pygame.K_1
                    if index < len(algorithms):
                        algorithm_index = index
                        need_run = True

        if need_run:
            name, solver, needs_depth = algorithms[algorithm_index]
            level_name, lines, depth = all_levels[level_index]
            path, stats = run_algorithm(solver, lines, depth)
            nodes = build_nodes(stats.tree_log)
            scroll = 0
            need_run = False

        name = algorithms[algorithm_index][0]
        level_name = all_levels[level_index][0]

        # best-first searches have no usable parent information: profile only
        shown_mode = mode
        message = ""
        if mode == "tree" and "Backtracking" not in name:
            shown_mode = "profile"
            message = "Tree view needs a depth-first search; showing the depth profile"

        screen.fill(BACKGROUND)
        draw_header(screen, font, small_font, name, level_name, stats, shown_mode, message)
        if shown_mode == "tree":
            draw_tree(screen, small_font, nodes, max_nodes, show_illegal, scroll)
        else:
            draw_profile(screen, small_font, stats.tree_log)
        pygame.display.flip()

    pygame.quit()
