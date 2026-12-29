"""
Keys:
    SPACE   solve the current level with the selected algorithm
    1..9    select an algorithm (this also resets the level)
    P       pause / play the replay
    R       reset the level
    N       next level
    G       generate a new random level
    + / -   replay faster / slower
    ESC     quit
"""

import importlib
import random

import pygame

from game.grid import load_level, GameState
from game.validator import apply_move
from game.levels import LEVELS, DEPTHS
from user_interface.user_mode import draw_level, CELL, BACKGROUND, TEXT

PANEL = 340             # width of the stats panel on the right of the grid
MIN_HEIGHT = 580        # the panel needs room for its text
LINE = 22               # pixels between two lines of text in the panel
GENERATED_STEPS = 10    # steps used by the generator; also the depth limit for generated levels

# ---------------------------------------------------------------
# The algorithms the window can run.
# Each entry: (name shown on screen, module, function, needs_depth).
# needs_depth is True for a solver with a max_depth argument (the ones without a
# visited set). It is then called as  function(level, max_depth=depth)  where depth
# is the depth limit of the current level (DEPTHS in levels.py, or the generator's
# steps for a generated level). Otherwise it is called as  function(level).
# Every solver must return (path, stats): path is a list of (dr, dc) moves or
# None, stats is the SearchStats object.
# If a module or function does not exist yet it is skipped, so you can add
# a line here the day a new algorithm is finished. CHANGE THE NAMES to match
# your own files if they are different.
# ---------------------------------------------------------------
ALGORITHM_SPECS = [
    ("Backtracking, no pruning", "algorithms.backtracking", "solve", True),
    ("Backtracking, with pruning", "algorithms.b_p", "solve", False),
    ("B&B regular", "algorithms.bnb", "solve", False),
    ("B&B 1-to-1 matching", "algorithms.bnb_matching", "solve", False),
]


def make_solver(function, needs_depth):
    def solver(level, depth):
        if needs_depth:
            return function(level, max_depth=depth)
        return function(level)
    return solver


def load_algorithms():
    algorithms = []
    for name, module_name, function_name, needs_depth in ALGORITHM_SPECS:
        try:
            module = importlib.import_module(module_name)
            function = getattr(module, function_name)
        except (ImportError, AttributeError):
            print("Skipping '" + name + "': " + module_name + "." + function_name + " not found")
            continue
        algorithms.append((name, make_solver(function, needs_depth), needs_depth))
    return algorithms


# ---------------------------------------------------------------
# Levels
# ---------------------------------------------------------------
def make_state(lines):
    return GameState(load_level(lines))


def generate_lines():
    # Returns the lines of a new random level, or None if it was not possible.
    try:
        from game.generator import generate_level
    except ImportError:
        return None
    lines, solution = generate_level(6, 6, 2, GENERATED_STEPS, seed=random.randint(0, 1000000))
    return lines


def window_size(state):
    width = state.level.cols * CELL + PANEL
    height = max(state.level.rows * CELL, MIN_HEIGHT)
    return width, height


def depth_text(needs_depth, depth):
    if needs_depth:
        return "Depth limit: " + str(depth)
    return ""


# ---------------------------------------------------------------
# Replay one move of the solution
# ---------------------------------------------------------------
def replay_step(state, history, path, step):
    dr, dc = path[step]                 # the solver already checked the move is legal
    record = apply_move(state, dr, dc)
    history.append(record)
    return step + 1


# ---------------------------------------------------------------
# Drawing the stats panel
# ---------------------------------------------------------------
def draw_panel(screen, font, state, algorithm_name, level_name, depth_line, stats,
               history, step, path, message, delay):
    x = state.level.cols * CELL + 12
    y = 12

    lines = [algorithm_name, level_name]
    if depth_line != "":
        lines.append(depth_line)
    lines.append("")

    if stats is not None:
        s = stats.summary()
        lines.append("Nodes generated: " + str(s["Nodes generated"]))
        lines.append("Nodes illegal: " + str(s["Nodes illegal"]))
        lines.append("Nodes pruned: " + str(s["Nodes Pruned"]))
        lines.append("Pruning ratio: " + format(s["Pruning Ratio"], ".2f"))
        for rule in sorted(s["Pruned by rule"]):
            lines.append("    " + rule + ": " + str(s["Pruned by rule"][rule]))
        lines.append("Avg prune depth: " + format(s["Average Prune depth"], ".1f"))
        lines.append("Runtime (ms): " + format(s["Runtime"] * 1000, ".1f"))
        lines.append("")

    if path is not None:
        pushes = 0
        for old_player, box_from, box_to in history:
            if box_to is not None:
                pushes += 1
        lines.append("Solution length: " + str(len(path)))
        lines.append("Replayed: " + str(step) + " / " + str(len(path)))
        lines.append("Pushes: " + str(pushes))
        lines.append("")

    if message != "":
        lines.append(message)

    for line in lines:
        text = font.render(line, True, TEXT)
        screen.blit(text, (x, y))
        y += LINE

    # key help, pinned to the bottom of the panel
    help_lines = [
        "SPACE solve    P pause",
        "1-9 algorithm  R reset",
        "N next level   G new level",
        "+ / -  speed (" + str(delay) + " ms)",
        "ESC quit",
    ]
    y = screen.get_height() - len(help_lines) * LINE - 8
    for line in help_lines:
        text = font.render(line, True, TEXT)
        screen.blit(text, (x, y))
        y += LINE


# ---------------------------------------------------------------
# The window
# ---------------------------------------------------------------
def main():
    algorithms = load_algorithms()
    if len(algorithms) == 0:
        print("No algorithm could be loaded. Check ALGORITHM_SPECS in ui/computer_mode.py")
        return

    pygame.init()
    font = pygame.font.Font(None, 24)

    level_number = 0
    level_name = "Level 1"
    depth = DEPTHS[level_number]        # depth limit for the solvers that need one
    lines = LEVELS[level_number]
    state = make_state(lines)
    algorithm_index = 0

    path = None             # the solution, once the solver has run
    stats = None            # the SearchStats of that run
    history = []            # one undo record per replayed move
    step = 0                # how many moves of the path were replayed
    playing = False
    last_tick = 0
    delay = 300             # milliseconds between two moves
    message = ""

    screen = pygame.display.set_mode(window_size(state))
    pygame.display.set_caption("Sokoban - computer mode")

    running = True
    while running:
        reset_level = False         # set to True by keys that restart the level
        new_lines = None            # set by keys that load a different level

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_SPACE:
                    # solve only when nothing was solved yet on this level
                    if path is None and not playing:
                        name, solver, needs_depth = algorithms[algorithm_index]
                        message = "Searching..."
                        draw_level(screen, state)
                        draw_panel(screen, font, state, name, level_name, depth_text(needs_depth, depth),
                                   stats, history, step, path, message, delay)
                        pygame.display.flip()       # show the message BEFORE the solver blocks

                        path, stats = solver(state.level, depth)
                        if path is None:
                            message = "No solution found (a limit was reached)"
                        else:
                            message = ""
                            step = 0
                            playing = True
                            last_tick = pygame.time.get_ticks()

                elif event.key == pygame.K_p:
                    if path is not None and step < len(path):
                        playing = not playing

                elif event.key == pygame.K_r:
                    reset_level = True

                elif event.key == pygame.K_n:
                    level_number = (level_number + 1) % len(LEVELS)
                    level_name = "Level " + str(level_number + 1)
                    depth = DEPTHS[level_number]
                    new_lines = LEVELS[level_number]

                elif event.key == pygame.K_g:
                    generated = generate_lines()
                    if generated is None:
                        message = "Generator not available"
                    else:
                        level_name = "Generated level"
                        depth = GENERATED_STEPS
                        new_lines = generated

                elif event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                    delay = max(50, delay - 50)         # faster

                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    delay = min(1000, delay + 50)       # slower

                elif pygame.K_1 <= event.key <= pygame.K_9:
                    index = event.key - pygame.K_1
                    if index < len(algorithms):
                        algorithm_index = index
                        reset_level = True

        # keys that load another level also reset the run
        if new_lines is not None:
            lines = new_lines
            reset_level = True

        if reset_level:
            old_size = window_size(state)
            state = make_state(lines)
            path = None
            stats = None
            history = []
            step = 0
            playing = False
            message = ""
            if window_size(state) != old_size:
                screen = pygame.display.set_mode(window_size(state))

        # replay the solution on a timer
        if playing and path is not None:
            now = pygame.time.get_ticks()
            if now - last_tick >= delay:
                step = replay_step(state, history, path, step)
                last_tick = now
                if step == len(path):
                    playing = False
                    message = "Solved!"

        name, solver, needs_depth = algorithms[algorithm_index]
        draw_level(screen, state)
        draw_panel(screen, font, state, name, level_name, depth_text(needs_depth, depth),
                   stats, history, step, path, message, delay)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()