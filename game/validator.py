'''
Rules checking for the game
Each Rule has its own function
RULES:
P1 -> Wall
P2 -> Blocked Push
p3 -> Deadlock
'''

#P1 and P2 violation
def first_violation(state, dr, dc):
    level = state.level
    r, c = state.player
    nr, nc = r+dr, c+dc

    #P1
    if level.is_wall(nr, nc):
        return "P1"

    #P2
    if state.has_box(nr,nc):
        br, bc = dr+nr, dc+nc       #Looking behind the box

        if level.is_wall(br,bc) or state.has_box(br,bc):
            return "P2"

    return None

#P3
def is_deadlock(state, r, c):
    level = state.level

    #box on a goal -> safe
    if level.is_goal(r,c):
        return False

    #box is cornered -> wall above/below AND left/right of a box
    wall_up_down = level.is_wall(r-1,c) or level.is_wall(r+1,c)
    wall_left_right = level.is_wall(r,c-1) or level.is_wall(r, c+1)

    return wall_up_down and wall_left_right

#Apply and undo move
def apply_move(state, dr, dc):
    old_player = state.player
    nr = old_player[0] + dr
    nc = old_player[1] + dc

    box_from = None
    box_to = None

    if state.has_box(nr,nc):        #Pushing a box
        box_from = (nr, nc)
        box_to = (nr+dr, nc+dc)
        state.move_box(box_from, box_to)

    state.move_player(nr, nc)

    return (old_player, box_from, box_to)   #Used if move is undone

def undo_move(state, record):
    old_player, box_from, box_to = record

    if box_to is not None:                  #Making sure that the box was pushed
        state.move_box(box_to, box_from)

    state.move_player(old_player[0], old_player[1])


def is_solved(state):

    for (r,c) in state.boxes:
        if not state.level.is_goal(r,c):        #The box is not on the goal? -> Game is not solved
            return False

    return True