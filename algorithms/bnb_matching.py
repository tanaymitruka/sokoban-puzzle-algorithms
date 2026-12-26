import heapq # min heap
import itertools # 1-1 matching

from algorithms.common import DIRECTIONS, SearchStats
from game.validator import first_violation, is_deadlock, apply_move, is_solved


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


def solve(start_state):
    """
    Branch-and-Bound with 1-to-1 matching heuristic and deadlock pruning (P1/P2/P3).

    Returns:
        (best_path, stats)
        best_path: list of (dr, dc) moves, or None if no solution exists.
        stats: SearchStats object populated with generated/pruned nodes & runtime.
    """
    stats = SearchStats()
    stats.start()

    root = start_state.copy()
    h0 = matching_lower_bound(root)
    counter = 0 # tie breaker  

    # Min-heap tuple: (f, h, g, tie_breaker, state, path)
    pq = [(h0, h0, 0, counter, root, [])]
    visited_best_g = {root.key(): 0}

    best_cost = float("inf") # upper bound
    best_path = None

    while pq:
        f, h, g, _, state, path = heapq.heappop(pq)

        # Bound pruning
        if f >= best_cost:
            stats.record_node(g, state.player, "pruned", rule="bound")
            continue

        # Skip stale heap entries
        if g > visited_best_g.get(state.key(), float("inf")):
            stats.record_node(g, state.player, "pruned", rule="visited")
            continue

        # Goal test
        if is_solved(state):
            best_cost = g
            best_path = path
            stats.record_node(g, state.player, "goal")
            continue

        stats.record_node(g, state.player, "expanded")

        for dr, dc in DIRECTIONS:
            # P1 (wall) and P2 (blocked push)
            rule = first_violation(state, dr, dc)
            if rule is not None:
                nr, nc = state.player[0] + dr, state.player[1] + dc
                stats.record_node(g + 1, (nr, nc), "pruned", rule=rule)
                continue

            # Create child state and apply move
            next_state = state.copy()
            _, _, box_to = apply_move(next_state, dr, dc)

            # P3 (corner deadlock on pushed box)
            if box_to is not None and is_deadlock(next_state, box_to[0], box_to[1]):
                stats.record_node(g + 1, box_to, "pruned", rule="P3")
                continue

            next_g = g + 1
            state_key = next_state.key()

            # Cycle / worse-path check
            if next_g >= visited_best_g.get(state_key, float("inf")):
                stats.record_node(next_g, next_state.player, "pruned", rule="visited")
                continue

            next_h = matching_lower_bound(next_state)
            next_f = next_g + next_h

            # Pre-push bound pruning
            if next_f >= best_cost:
                stats.record_node(next_g, next_state.player, "pruned", rule="bound")
                continue

            visited_best_g[state_key] = next_g
            counter += 1
            heapq.heappush(
                pq,
                (next_f, next_h, next_g, counter, next_state, path + [(dr, dc)]),
            )

    stats.end()
    return best_path, stats