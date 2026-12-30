'''
Pygame front end for the user mode 
'''

import pygame
from game.grid import load_level, GameState
from game.validator import first_violation,is_deadlock, apply_move, undo_move, is_solved
from game.levels import LEVELS
from game.generator import generate_level

#Settings
CELL = 64           #pixel size of one grid cell
BAR = 50            #height of status bar under grid

#Which key on the keyboard makes which move
'''
1. Up/Down/Left/Right arrow key
2. WASD keys
'''
KEY_TO_MOVE = {
    pygame.K_UP: (-1,0), pygame.K_w: (-1,0),
    pygame.K_DOWN: (1,0), pygame.K_s: (1,0),
    pygame.K_LEFT: (0,-1), pygame.K_a: (0,-1),
    pygame.K_RIGHT: (0,1), pygame.K_d: (0,1)
}

BACKGROUND = (30, 30, 30)
WALL = (90, 90, 90)
FLOOR = (200, 190, 160)
GOAL = (220, 80, 80)
BOX = (150, 100, 40)
BOX_ON_GOAL = (80, 170, 80)
PLAYER = (50, 100, 220)
TEXT = (255, 255, 255)


#Game Window

def generated_lines(level_number):
    #Levels after the hand-made ones come from the generator.
    #The seed is the level number, so restarting (R) gives the same level again.
    seed = level_number
    for attempt in range(20):               #the generator can fail now and then, try the next seed
        lines, solution = generate_level(6, 6, 2, 10, seed=seed)
        if lines is not None:
            return lines
        seed += 1
    return LEVELS[-1]


def new_state(level_number):
    if level_number < len(LEVELS):
        lines = LEVELS[level_number]
    else:
        lines = generated_lines(level_number)

    level = load_level(lines)
    state = GameState(level)
    return state


def main():
    pygame.init()
    level_number = 0
    history = []
    state = new_state(level_number)

    #Window Sizes
    width = state.level.cols*CELL
    height = state.level.rows*CELL + BAR
    screen = pygame.display.set_mode((width, height))
    font = pygame.font.Font(None, 28)

    running = True
    solved = False
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:                  # Which key was pressed
                if event.key in KEY_TO_MOVE and not solved:
                    dr, dc = KEY_TO_MOVE[event.key]
                    try_move(state, history, dr, dc)
                    solved = is_solved(state)

                elif event.key == pygame.K_u:
                    undo_last(state, history)
                    solved = is_solved(state)

                elif event.key == pygame.K_r:
                    state = new_state(level_number)
                    history = []
                    solved = False

                elif event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_n and solved:
                    level_number +=1
                    state = new_state(level_number)
                    history = []
                    width = state.level.cols*CELL
                    height = state.level.rows*CELL + BAR
                    screen = pygame.display.set_mode((width, height))
                    solved = False

        draw_level(screen, state)
        draw_status(screen, font, state, history, level_number, solved)
        pygame.display.flip()

    pygame.quit()


#Drawing the level
def draw_level(screen, state):
    #Fill background
    level = state.level
    screen.fill(BACKGROUND)

    for r in range(level.rows):
        for c in range(level.cols):
            x = c * CELL
            y = r * CELL

            if level.is_wall(r,c):
                pygame.draw.rect(screen, WALL, (x, y, CELL, CELL))
            else:
                pygame.draw.rect(screen, FLOOR, (x, y, CELL, CELL))
                pygame.draw.rect(screen, BACKGROUND, (x, y, CELL, CELL), 1)     #Draws the border 1px thick, giving grid lines

            if level.is_goal(r,c):
                centre = (x + CELL//2, y + CELL//2)
                pygame.draw.circle(screen, GOAL, centre, CELL//8)

    for (r,c) in state.boxes:
        y = r *CELL
        x = c*CELL

        if level.is_goal(r,c):
            color = BOX_ON_GOAL
        else:
            color = BOX

        pygame.draw.rect(screen, color, (x+6, y+6, CELL - 12, CELL - 12))       #Each box should not touch the cell edges

    pr, pc = state.player
    centre = (pc*CELL+CELL//2, pr*CELL+CELL//2)
    pygame.draw.circle(screen, PLAYER, centre, CELL//3)


def draw_status(screen, font, state, history, level_number, solved):
    moves = len(history)

    pushes = 0
    for record in history:
        old_player, box_from, box_to = record
        if box_to is not None:
            pushes += 1

    if solved:
        message = "Solved!  N = next level"
    else:
        message = ("Level " + str(level_number + 1) + "  Moves: " + str(moves)
                   + "  Pushes: " + str(pushes))

    y = state.level.rows * CELL + 12
    text = font.render(message, True, TEXT)
    screen.blit(text, (10, y))

#Moving with the keyboard

def try_move(state, history, dr, dc):
    rule = first_violation(state, dr, dc)
    if rule is None:                                #No violation
        record = apply_move(state, dr, dc)
        history.append(record)

#Undo, restart, next level

def undo_last(state, history):
    if len(history)>0:
        record = history.pop()
        undo_move(state, record)