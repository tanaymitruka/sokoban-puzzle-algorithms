from game.grid import GameState
from game.validator import first_violation, is_deadlock, is_solved, apply_move, undo_move
from common import SearchStats, possible_moves

NODE_LIMIT = 200000

def solve(level, max_depth, node_lim = NODE_LIMIT):
    state = GameState(level)
    stats = SearchStats()
    path = []
    stats.start()
    stats.record_node(0, state.player, "ok")
    found = dfs(state, 0, path, stats, max_depth, node_lim)
    stats.end()
    if found:
        return path, stats
    else:
        return None, stats

def dfs(state, depth, path, stats, max_depth, node_lim):
    if stats.nodes_generated >=node_lim:
        return False

    if max_depth is not None and depth>=max_depth:
        return False

    for (dr,dc) in possible_moves(state):
        cell = (state.player[0] + dr, state.player[1] + dc)

        rule = first_violation(state, dr, dc)
        if rule is not None:
            stats.record_node(depth+1, cell, "illegal", rule)      #wall / blocked push: the move is not allowed
            continue

        record = apply_move(state, dr, dc)

        if is_solved(state):
            stats.record_node(depth+1, cell, "solution")
            path.append((dr, dc))
            return True

        else:
            stats.record_node(depth+1, cell, "ok")
            path.append((dr, dc))
            if dfs(state, depth+1, path, stats, max_depth, node_lim):
                return True
            path.pop()
            undo_move(state, record)

    return False