#
# csp.py - generic CSP solver (backtracking). no statues, cracks, or pigment allowed here.
#
# constraints are (scope, check) pairs: scope is a tuple of variables and
# check gets their values in that same order
#
import random


# False if any constraint whose variables are all assigned is violated
def consistent(assignment, constraints):
    for scope, check in constraints:
        if all(v in assignment for v in scope):
            if not check(*[assignment[v] for v in scope]):
                return False
    return True


# returns a list of solutions (dicts). one solution unless all_solutions=True,
# empty list means there's no solution
def backtracking_search(variables, domains, constraints, seed=0, all_solutions=False):
    rng = random.Random(seed)
    solutions = []

    def backtrack(assignment):
        if len(assignment) == len(variables):
            solutions.append(dict(assignment))
            return not all_solutions        # stop early unless collecting all

        var = next(v for v in variables if v not in assignment)
        values = list(domains[var])
        rng.shuffle(values)                 # seeded tie-breaking

        for value in values:
            assignment[var] = value
            if consistent(assignment, constraints) and backtrack(assignment):
                return True
            del assignment[var]
        return False

    backtrack({})
    return solutions
