from algorithms.common import DIRECTIONS, SearchStats
from game.grid import GameState
from game.validator import first_violation, is_deadlock, apply_move, is_solved
import sys

NODE_LIMIT = 200000

def solve(level, node_limit=NODE_LIMIT):
    sys.setrecursionlimit(100000)               #To avoid hitting the recursion depth error in python

    stats = SearchStats()
    stats.start()

    start = GameState(level)

    visited = set()
    path = []
    solution = None

    def backtrack(state, depth):

        nonlocal solution

        # Stop if node limit is reached
        if stats.nodes_generated >= node_limit:
            return False

        # Check whether the puzzle is solved
        if is_solved(state):
            stats.record_node(depth, state.player, "solution")
            solution = path.copy()
            return True

        # Mark current state as visited
        state_key = state.key()
        visited.add(state_key)

        stats.record_node(depth, state.player, "ok")

        # Try all possible movements
        for dr, dc in DIRECTIONS:

            # P1 and P2: Check whether movement is valid
            rule = first_violation(state, dr, dc)

            if rule is not None:

                nr = state.player[0] + dr
                nc = state.player[1] + dc

                stats.record_node(
                    depth + 1,
                    (nr, nc),
                    "illegal",
                    rule=rule
                )

                continue

            # Create a new state
            next_state = state.copy()

            # Apply the movement
            _, _, box_to = apply_move(next_state, dr, dc)

            # P3: Check for deadlock
            if box_to is not None and is_deadlock(
                next_state, box_to[0], box_to[1]
            ):

                stats.record_node(
                    depth + 1,
                    box_to,
                    "pruned",
                    rule="P3"
                )

                continue

            # P4: Check whether state was already visited
            next_key = next_state.key()

            if next_key in visited:

                stats.record_node(
                    depth + 1,
                    next_state.player,
                    "pruned",
                    rule="P4"
                )

                continue

            # Move forward
            path.append((dr, dc))

            if backtrack(next_state, depth + 1):
                return True

            # Backtrack if this path fails
            path.pop()

        return False

    backtrack(start, 0)

    stats.end()

    return solution, stats