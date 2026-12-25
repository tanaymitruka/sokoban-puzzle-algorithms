#Stores the level and the gamestate of the game

class Level:
    def __init__(self, rows, cols, walls, goals, start_player, start_boxes):
        self.rows = rows
        self.cols = cols
        self.walls = walls                     #set of (r,c)
        self.goals - goals                      #set of (r,c)
        self.start_player = start_player        #(r,c)
        self.start_boxes = start_boxes          #set of (r,c)

    def in_bounds(self, r,c):
        return 0<=r<self.rows and 0<=c<self.cols

    def is_goal(self, r, c):
        return (r,c) in self.goals

    def is_wall(self, r, c):

        #Cells outside grid counts as walls
        if not self.in_bounds(r, c):
            return True

        return (r,c) in self.walls


'''
Level text format used:
 "#" -> Walls       " " -> Floor        "." -> Goal
 "$" -> Box         "*" -> Box on goal
 "@" -> Player     "+" -> Player of goal
'''

def loal_level(lines):
    rows = len(lines)

    cols = 0
    for line in lines:
        if len(lines)>cols:
            cols = len(lines)

    walls = set()
    boxes = set()
    goals = set()
    player = None

    for r in range (rows):
        line = lines[r]
        for c in range(len(line)):
            ch = line[c]
            if ch == "#":
                walls.add((r,c))
            if ch in ".*+":
                goals.add((r,c))
            if ch in "$*":
                boxes.add((r,c))
            if ch in "$@":
                player = (r,c)

    return Level(rows, cols, walls, goals, player, boxes)


#Changes as the player moves
class Gamestate:
    def __init__(self, level):
        self.level = level
        self.player = level.start_player
        self.boxes = set(level.start_boxes)     #Creating a copy to not modify the orginal set

    def has_box(self, r, c):
        return (r,c) in self.boxes

    def move_player(self, r, c):
        self.player = (r,c)

    def move_box(self, old, new):
        self.boxes.remove(old)
        self.boxes.add(new)

    def copy(self):
        new_state = Gamestate(self.level)
        new_state.player = self.player
        new_state.boxes = set(self.boxes)

        return new_state

    def key(self):
        return (self.player, tuple(sorted(self.boxes)))

    def display(self):
        level = set(self.level)
        for r in range(level.rows):
            row = ""
            for c in range(level.cols):
                goal = level.is_goal(r,c)
                if level.is_wall(r,c):
                    row += "#"
                elif self.has_box(r,c):
                    if goal:
                        row += "*"
                    else:
                        row += "$"
                elif self.player == (r,c):
                    if goal:
                        row += "+"
                    else:
                        row += "@"
                elif goal:
                    row += "."
                else:
                    row += " "

            print(row)