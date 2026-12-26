'''
Shared by every algorithm solver to report the same metrics in the same format.
'''

import time
DIRECTIONS = [(-1,0), (1,0), (0,-1), (0,1)]     #Up, Down, Left, Right

#Counters and log
class SearchStats:
    def __init__(self):
        self.nodes_generated = 0
        self.nodes_pruned = 0
        self.prune_by_rule = {}
        self.prune_depths = []
        self.tree_log = []          #for drawing the tree
        self.start_time = None
        self.end_time = None

    def start(self):
        self.start_time = time.perf_counter()

    def end(self):
        self.end_time = time.perf_counter()

    def run_time(self):
        return self.end_time- self.start_time

    def record_node(self, depth, cell, status, rule = None):
        self.nodes_generated +=1
        if status == "pruned":
            self.nodes_pruned+=1
            self.prune_by_rule[rule] = self.prune_by_rule.get(rule, 0)+1
            self.prune_depths.append(depth)
            
        self.tree_log.append((depth, cell, status, rule))

    def pruning_ratio(self):
        if self.nodes_generated == 0:
            return 0

        return self.nodes_pruned/self.nodes_generated

    def summary(self):
        if len(self.prune_depths) == 0:
            avg_depth = 0
        else:
            avg_depth = sum(self.prune_depths)/len(self.prune_depths)

        return {
            "Nodes generated": self.nodes_generated, "Nodes Pruned": self.nodes_pruned,
            "Pruning Ratio": self.pruning_ratio(),"Average Prune depth": avg_depth,
            "Runtime": self.run_time()
        }

#Shared Helper

def possible_moves(state):
    return DIRECTIONS

def lower_bound(state):
    total = 0                           # Distance to the nearest goal, added up for all the boxes
    for (br, bc) in state.boxes:
        nearest = None
        for (gr, gc) in state.level.goals:
            distance = abs(br - gr) + abs(bc - gc)
            if nearest is None or distance < nearest:   # Fixed: keep minimum distance
                nearest = distance

        if nearest is not None:
            total += nearest

    return total