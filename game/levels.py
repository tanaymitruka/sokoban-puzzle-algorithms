"""
Hand-made Sokoban levels in the text format (see grid.py).
The generator will add more later.
"""

LEVELS = [
    # level 1: one push
    ["#####",
     "#@$.#",
     "#####"],

    # level 2: one box, shortest solution is 4 moves
    ["#######",
     "#     #",
     "# @$  #",
     "#   . #",
     "#     #",
     "#######"],

    # level 3: two boxes, shortest solution is 8 moves
    ["#######",
     "#.    #",
     "#  $  #",
     "# @$  #",
     "#   . #",
     "#######"],
]

# Depth limit for the backtracking without pruning (it has no visited set, so it
# needs one). Equal to the shortest solution of each level above.
DEPTHS = [1, 4, 8]

# For testing and benchmarks only (NOT in LEVELS, so the game never shows it).
# The box can only slide along the top row, so it can never reach the goal.
# A solver has to search everything to find that out.
UNSOLVABLE = ["#####",
              "#@$ #",
              "# . #",
              "#####"]