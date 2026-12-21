#Rule checking for the game

def cell_taken(state, r, c):
    if state.has_tent(r,c) or state.puzzle.has_tree(r,c):
        return True
    return False

#Check for adjacent tents
def adj_tents(state, r, c):
    for dr in (-1,0,1):
        for dc in (-1, 0, 1):
            if dr==0 and dc == 0:
                continue

            nr, nc = r + dr, c + dc
            if state.has_tent(nr, nc):
                return True

    return False

def row_col_overflow(state, r, c):
    row_full = state.row_count(r) + 1
    col_full = state.col_count(c) + 1

    return row_full>state.puzzle.row_clues[r] or col_full>state.puzzle.col_clues[c]

def first_violation(state, r, c):
    
    if cell_taken(state, r, c):
        return "P1"

    if adj_tents(state, r, c):
        return "P2"

    if row_col_overflow(state, r, c):
        return "P3"

    return None

def is_solved(state):
    p = state.puzzle
    for r in range (p.rows):
        
        if p.row_clues[r] != state.row_count(r):
            return False

    for c in range(p.cols):
        if p.col_clues[c] != state.col_count(c):
            return False

    for (r,c) in state.tents:
        if adj_tents(state, r,c):
            return False

    if len(state.tents) != len(p.trees):
        return False

    for tree in p.trees:
        found = False
        for r, c in p.tree_neighbours(tree):
            if state.has_tent(r, c):
                found = True
        if not found:
            return False

    return True