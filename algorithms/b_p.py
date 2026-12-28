6from game.grid import GameState
from game.validator import first_violation, is_solved, apply_move, undo_move
from common import SearchStats, possible_moves

NODE_LIMIT = 200000


def solve(level, max_depth, node_lim=NODE_LIMIT):

    state = GameState(level)
    stats = SearchStats()
    path = []
    visited = {}

    stats.start()
    stats.record_node(0, state.player, "ok")

    found = dfs(state, 0, path, stats, max_depth, node_lim, visited)

    stats.end()

    if found:
        return path, stats
    else:
        return None, stats


def dfs(state, depth, path, stats, max_depth, node_lim, visited):

    # Check node limit
    if stats.nodes_generated >= node_lim:
        return False

    # Check depth limit
    if max_depth is not None and depth >= max_depth:
        return False

    # Create state key
    key = (state.player, tuple(state.boxes))

    # Avoid revisiting states
    if key in visited and visited[key] <= depth:
        return False

    visited[key] = depth

    # Try all possible movements
    for (dr, dc) in possible_moves(state):

        # Calculate next position
        cell = (state.player[0] + dr, state.player[1] + dc)

        # Check whether movement is legal
        rule = first_violation(state, dr, dc)

        if rule is not None:
            stats.record_node(depth + 1, cell, "illegal", rule)
            continue

        # Apply movement
        record = apply_move(state, dr, dc)

        # Check whether puzzle is solved
        if is_solved(state):
            stats.record_node(depth + 1, cell, "solution")
            path.append((dr, dc))
            return True

        else:
            stats.record_node(depth + 1, cell, "ok")
            path.append((dr, dc))

            # Recursive DFS call
            if dfs(state, depth + 1, path, stats,
                   max_depth, node_lim, visited):
                return True

            # Backtracking
            path.pop()
            undo_move(state, record)

    return False