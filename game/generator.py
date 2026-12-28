'''
Generates new levels that are guaranteed solvable
'''

import random
from algorithms.common import DIRECTIONS

def to_lines(rows, cols, walls, goals, player, boxes):
    lines = []
    for r in range(rows):
        row = ""
        for c in range(cols):
            goal = (r,c) in goals
            if (r,c) in walls:
                row += "#"
            elif (r,c) in boxes:
                if goal:
                    row += "*"
                else:
                    row += "$"
            elif player == (r,c):
                if goal:
                    row += "+"
                else:
                    row += "@"
            elif goal:
                row += "."
            else:
                row += " "
        lines.append(row)
    return lines


def generate_level(rows, cols, num_boxes, steps, seed = None, attempts = 300):

    rng = random.Random(seed)
    walls = set()
    free = []
    
    for r in range(rows):
        for c in range(cols):
            if r == 0 or r == rows-1 or c == 0 or c == cols-1:
                walls.add((r,c))
            else:
                free.append((r,c))

    for attempt in range(attempts):
        goals = set(rng.sample(free, num_boxes))
        boxes = set(goals)
        player = (rng.choice([cell for cell in free if cell not in boxes]))
        moves = []

        tries = 0
        while (len(moves)<steps and tries<100*steps):
            tries +=1
            (dr, dc) = rng.choice(DIRECTIONS)
            behind = (player[0] - dr, player[1] - dc)
            front = (player[0]+dr, player[1]+dc)

            if behind in walls or behind in boxes:
                continue
        
            if front in boxes and rng.random()<0.7:
                boxes.remove(front)
                boxes.add(player)

            player = behind
            moves.append((dr, dc))

        if len(moves) == steps and boxes.isdisjoint(goals):
            return to_lines(rows, cols, walls, goals, player, boxes), list((reversed(moves)))

    return None, None
    