
import heapq

from algorithms.common import DIRECTIONS, SearchStats
from game.grid import GameState
from game.validator import first_violation, apply_move, is_solved


NODE_LIMIT = 200000


def solve(level, pruning=True, upper_bound=float("inf"),
          node_limit=NODE_LIMIT):

    stats = SearchStats()
    stats.start()

    # Create the starting state
    root = GameState(level)

    counter = 0

    # No heuristic: use g as the priority
    pq = [(0, 0, 0, counter, root, [])]

    # Store the lowest cost for each state
    visited_best_g = {root.key(): 0}

    best_cost = upper_bound
    best_path = None

    while pq:

        if stats.nodes_generated >= node_limit:
            break

        f, h, g, _, state, path = heapq.heappop(pq)

        if pruning:

            # B1: Bound pruning
            if f >= best_cost:
                stats.record_node(g, state.player, "pruned", rule="B1")
                continue

            # P4: Skip a state if a better path was already found
            if g > visited_best_g.get(state.key(), float("inf")):
                stats.record_node(g, state.player, "pruned", rule="P4")
                continue

        # Check whether the puzzle is solved
        if is_solved(state):

            stats.record_node(g, state.player, "solution")
            best_cost = g
            best_path = path
            break

        stats.record_node(g, state.player, "ok")

        # Try all possible movements
        for dr, dc in DIRECTIONS:

            # P1 and P2: Check whether the movement is valid
            rule = first_violation(state, dr, dc)

            if rule is not None:

                nr = state.player[0] + dr
                nc = state.player[1] + dc

                stats.record_node(
                    g + 1,
                    (nr, nc),
                    "illegal",
                    rule=rule
                )

                continue

            # Create a new state
            next_state = state.copy()

            # Apply the movement
            apply_move(next_state, dr, dc)

            next_g = g + 1

            if pruning:

                # P4: Check whether this state was reached before
                state_key = next_state.key()

                if next_g >= visited_best_g.get(
                    state_key, float("inf")
                ):
                    stats.record_node(
                        next_g,
                        next_state.player,
                        "pruned",
                        rule="P4"
                    )
                    continue

                # B1: Calculate the bound
                next_f = next_g

                if next_f >= best_cost:
                    stats.record_node(
                        next_g,
                        next_state.player,
                        "pruned",
                        rule="B1"
                    )
                    continue

                visited_best_g[state_key] = next_g

            else:
                next_f = next_g

            counter += 1

            # Add the new state to the priority queue
            new_path = path + [(dr, dc)]

            heapq.heappush(
                pq,
                (
                    next_f,
                    0,
                    next_g,
                    counter,
                    next_state,
                    new_path
                )
            )

    stats.end()

    return best_path, stats
