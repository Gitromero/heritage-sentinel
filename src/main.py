#
# main.py - runs the BFS planner on the restoration problem and the tester problem
#
import restoration_graph
import tester
from planner import bfs_search

if __name__ == "__main__":
    plan = bfs_search(restoration_graph.START, restoration_graph.GOAL,
                      restoration_graph.available_actions, restoration_graph.apply_action)
    print("Restoration plan:", plan)

    study_plan = bfs_search(tester.BEGIN, tester.ACE, tester.available_actions, tester.apply_action)
    print("Study plan:", study_plan)
