#
# restoration_csp.py - the restoration plan as a CSP (problem definition only)
#
# each action gets a time slot. rules: one action per slot, prereqs go first,
# and slots 1-2 can't cost more than tranche_cap combined
#
from restoration_graph import ACTIONS      # reuse the Lab 1 data

VARIABLES = list(ACTIONS.keys())           # a list, not a set (see NOTES.md)
DOMAINS = {a: list(range(1, len(VARIABLES) + 1)) for a in VARIABLES}


def build_constraints(actions=ACTIONS, tranche_cap=4):
    constraints = []

    # 1. all-different
    for i, a in enumerate(VARIABLES):
        for b in VARIABLES[i + 1:]:
            constraints.append(((a, b), lambda x, y: x != y))

    # 2. prereqs: the required action's slot has to be smaller
    for action, info in actions.items():
        for req in info["requires"]:
            constraints.append(((req, action), lambda r, a: r < a))

    # 3. tranche rule, one constraint over every variable. the check gets
    # one slot per variable in VARIABLES order, so zip them back up
    def tranche_ok(*slots):
        spent = sum(actions[v]["cost"] for v, s in zip(VARIABLES, slots) if s <= 2)
        return spent <= tranche_cap

    constraints.append((tuple(VARIABLES), tranche_ok))

    return constraints
