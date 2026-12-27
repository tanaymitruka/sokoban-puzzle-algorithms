import heapq # min heap
import itertools # 1-1 matching

from algorithms.common import DIRECTIONS, SearchStats
from game.grid import GameState
from game.validator import first_violation, is_deadlock, apply_move, is_solved

NODE_LIMIT = 200000


def matching_lower_bound(state):
    """
    1-to-1 box-to-goal minimum Manhattan distance matching.
    Every box is paired with a unique goal so no two boxes double-count
    the same nearest goal.
    """
    boxes = list(state.boxes)
    goals = list(state.level.goals)
    k = len(boxes)

    if k == 0:
        return 0

    best_total = float("inf")
    for goal_perm in itertools.permutations(goals, k): # This allocates distinct goals
        total = 0
        for i in range(k):
            br, bc = boxes[i]
            gr, gc = goal_perm[i]
            total += abs(br - gr) + abs(bc - gc)
            if total >= best_total:
                break
        if total < best_total:
            best_total = total

    return best_total


def solve(level, pruning=True, upper_bound=float("inf"), node_limit=NODE_LIMIT):
    """
    pruning=True   P3 deadlock, P4 visited (cost-aware), B1 bound, with the
                   1-to-1 matching lower bound as the heuristic.
    """
    stats = SearchStats()
    stats.start()

    root = GameState(level)
    h0 = matching_lower_bound(root) if pruning else 0
    counter = 0 # tie breaker

    # Min-heap tuple: (f, h, g, tie_breaker, state, path)
    pq = [(h0, h0, 0, counter, root, [])]
    visited_best_g = {root.key(): 0}

    best_cost = upper_bound # B1 cuts against this
    best_path = None

    while pq:
        if stats.nodes_generated >= node_limit:
            break

        f, h, g, _, state, path = heapq.heappop(pq)

        if pruning:
            # B1: bound pruning
            if f >= best_cost:
                stats.record_node(g, state.player, "pruned", rule="B1")
                continue

            # P4: skip stale heap entries
            if g > visited_best_g.get(state.key(), float("inf")):
                stats.record_node(g, state.player, "pruned", rule="P4")
                continue

        # Goal test. The heap is ordered by f, so the first goal popped is the
        # best one and the search can stop here.
        if is_solved(state):
            stats.record_node(g, state.player, "solution")
            best_cost = g
            best_path = path
            break

        stats.record_node(g, state.player, "ok")

        for dr, dc in DIRECTIONS:
            # P1 (wall) and P2 (blocked push): the move is not allowed
            rule = first_violation(state, dr, dc)
            if rule is not None:
                nr, nc = state.player[0] + dr, state.player[1] + dc
                stats.record_node(g + 1, (nr, nc), "illegal", rule=rule)
                continue

            # Create child state and apply move
            next_state = state.copy()
            _, _, box_to = apply_move(next_state, dr, dc)
            next_g = g + 1

            if pruning:
                # P3 (corner deadlock on pushed box)
                if box_to is not None and is_deadlock(next_state, box_to[0], box_to[1]):
                    stats.record_node(next_g, box_to, "pruned", rule="P3")
                    continue

                # P4: cycle / worse-path check
                state_key = next_state.key()
                if next_g >= visited_best_g.get(state_key, float("inf")):
                    stats.record_node(next_g, next_state.player, "pruned", rule="P4")
                    continue

                next_h = matching_lower_bound(next_state)
                next_f = next_g + next_h

                # B1: pre-push bound pruning
                if next_f >= best_cost:
                    stats.record_node(next_g, next_state.player, "pruned", rule="B1")
                    continue

                visited_best_g[state_key] = next_g
            else:
                next_h = 0
                next_f = next_g

            counter += 1
            heapq.heappush(
                pq,
                (next_f, next_h, next_g, counter, next_state, path + [(dr, dc)]),
            )

    stats.end()
    return best_path, stats
