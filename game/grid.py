#Stores a Tents Puzzle and its current state.

#Cell constants
EMPTY = 0
TREE = 1
TENT = 2

#Puzzle
class Puzzle:
    def __init__(self, rows, cols, trees, row_clues, col_clues):
        self.rows = rows
        self.cols = cols
        self.trees = trees
        self.row_clues = row_clues
        self.col_clues = col_clues
        self.trees_set = set(trees)

    #Is r,c inside the grid?
    def in_bounds(self, r, c):
        if 0<=r<self.rows and 0<=c<self.cols:
            return True
        return False

    #Is a tree present at r,c?
    def has_tree(self, r, c):
        return (r,c) in self.trees_set 

    def tree_neighbours(self, tree):
        directions = [(-1,0), (1,0), (0,1), (0, -1)]    #Up, Down, Right, Left
        neighbours = []
        r,c = tree
        for (dr,dc) in directions:
            nr,nc = r+dr, c+dc
            if self.in_bounds(nr,nc) and not self.has_tree(nr, nc):     #neighbour should be in the grid and should not contain a tree
                neighbours.append((nr,nc))

        return neighbours

#Change the state of the game as tents are palced/removed
class GameState:
    def __init__(self, puzzle):
        self.puzzle = puzzle
        self.tents = set()      #r,c postions

    def place_tent(self, r, c):
        self.tents.add((r,c))

    def remove_tent(self, r, c):
        self.tents.remove((r,c))

    def has_tent(self, r, c):
        return (r,c) in self.tents

    def row_count(self, r):
        tents_in_row = 0
        for  row, col in self.tents:
            if row == r:
                tents_in_row+=1

        return tents_in_row

    def col_count(self, c):
        tents_in_col = 0
        for  row, col in self.tents:
            if col == c:
                tents_in_col+=1

        return tents_in_col

    def copy(self):
        new_state = GameState(self.puzzle)
        new_state.tents = self.tents.copy()
        return new_state


    def display(self):
        for r in range(self.puzzle.rows):
            line = []
            for c in range(self.cols):
                if self.puzzle.has_tree(r,c):
                    line.append("T")
                elif self.has_tent(r,c):
                    line.append("^")
                else:
                    line.append("_")

            print(" ".join(line)," ", self.puzzle.row_clues[r])
        print(" ".join(str(x) for x in self.puzzle.col_clues))