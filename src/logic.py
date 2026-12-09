#
# logic.py - generic forward-chaining inference. no heritage vocabulary allowed here.
#
# clauses are (premises, conclusion) pairs, premises is a frozenset of symbols
#


# returns (known, why): every symbol entailed by the KB, and for each one the
# premises that produced it (None if it was given as a fact)
def forward_chain(facts, clauses):
    known = set(facts)
    why = {f: None for f in known}
    changed = True
    while changed:
        changed = False
        for premises, conclusion in clauses:
            if conclusion not in known and premises <= known:
                known.add(conclusion)
                why[conclusion] = premises
                changed = True
    return known, why


# proof lines for `symbol`, indented by derivation depth
def explain(symbol, why, depth=0):
    pad = "  " * depth
    premises = why[symbol]
    if premises is None:
        return [f"{pad}{symbol}  (given)"]
    lines = [f"{pad}{symbol}  because:"]
    for p in sorted(premises):
        lines += explain(p, why, depth + 1)
    return lines
