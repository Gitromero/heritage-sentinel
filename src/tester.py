#
# tester.py - a made-up non-restoration problem (studying for an exam), same
# format as restoration_graph.py. shows the planner works w/o changes (Lab 1)
#

ACTIONS = {
    "Practive_Exam": {"requires": set(), "cost": 3},
    "Google": {"requires": {"Syllabus"}, "cost": 2},
    "Syllabus": {"requires": set(), "cost": 1},
    "Study": {"requires": {"Google"}, "cost": 2},
}

ACE = frozenset(ACTIONS.keys())
BEGIN = frozenset()


# actions whose prereqs are done and that aren't done yet
def available_actions(state):
    return [a for a, info in ACTIONS.items()
            if a not in state and info["requires"].issubset(state)]


def apply_action(state, action):
    return state | {action}
