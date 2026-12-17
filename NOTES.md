We didn't need to change the planner because it was made with the express intent of navigating any problem, as long as it is provided with all the necessary input variables and functions. Since we generalized everything to use the same format, it works just fine even without the original problem it was designed for. As long as a problem follows the expected format, it can be planned without modifying the planner.

Lab 2: test_no_solution_returns_none showed that bfs_search already returns None instead of getting stuck, but it only gives up after exhausting every reachable state, which was something that I didn't quite expect but makes sense in hindsight. 

Lab 3:

Hidden trap: With VARIABLES = list(ACTIONS.keys()), main_csp.py gave the same plan every run. After switching it to list(set(ACTIONS.keys())), the plan changed between runs even though the seed was still 42. Over 8 runs I got 3 different plans. Python randomizes string hashing every time the interpreter starts, and sets iterate in hash order, so the variable order was different on each run. The solver picks variables and shuffles values in that order, so a different order means a different first solution. The seed only controls the shuffle, it doesn't control where the variable order comes from, so it couldn't protect against this. Running it in-process twice wouldn't catch it either since both calls share the same hash seed, which is why the cross-process test is needed.

Old oracle: is_valid_plan was correct for the rules that existed in Lab 2, but once the tranche rule was added it kept approving plans that are now invalid, and none of the old tests failed. A test only checks the rules it knows about, so when the requirements change, passing tests can give false confidence. Oracles need to be updated alongside the problem, and it's worth adding a test with a known bad case (like the plan that breaks the funding rule) so the gap can't come back quietly.

# Lab 4

**Termination:**

Every iteration in which `changed` is set to `True` introduces at least one new symbol to `known`. Since the implementation checks whether a conclusion already exists before adding it, the same conclusion cannot continuously trigger another iteration. There are also a finite number of conclusions that can be derived from the provided clauses. As a result, the maximum number of iterations is the number of distinct conclusions plus one. This explains why circular dependencies, such as `a -> b` and `b -> a`, do not result in an infinite loop.

**sorted(premises):**

Similar to Lab 3, the order in which Python iterates through a set of strings is not necessarily consistent between executions due to hash randomization. While this does not affect the conclusions of the program, it affects how the proof is presented. Sorting the premises ensures that rejection logs remain consistent and reproducible across executions.

**Proof ordering:**

Changing the order of the clauses does not affect the final contents of `known`. However, it can change how a conclusion was reached. In the case of r9, `has_damage` could be derived from rot, a crack, or a loose base, depending on which applicable clause was evaluated first.

From a practical perspective, the proof represents one valid explanation rather than every possible explanation. Maintaining a consistent clause order is therefore important for reproducibility.

**Self-check:**

The results were consistent with the provided table, with 4 accepted reports and 7 rejected reports. The rejection reasons also matched the expected results.

One interesting case is r9, which demonstrates the benefit of continuing to evaluate a report after identifying an invalid condition. In addition to reporting rot on stone, the report describes a crack and a loose base with a severity of minor. Both issues are identified independently, providing a more complete explanation for the rejection.

**Part E rules:**

The two additional damage types are insects and tarnish, with the following associated rules:

- `invalid:insects_on_inorganic`: Given that insects such as wood-boring beetles primarily damage organic materials through feeding, reporting this type of damage on stone, ceramic, or metal would be considered invalid. Report r12 demonstrates this, while insect damage on wood remains valid.
- `invalid:tarnish_on_nonmetal`: Tarnish generally refers to a chemical change on the surface of a metal. Under this definition, reporting tarnish on a nonmetallic material would indicate incorrect categorization. Report r13 demonstrates this, while tarnish on metal remains valid.

The main consideration when developing these rules is distinguishing between something that is invalid under the system's definitions and something that is simply unlikely. Corrosion on stone or a loose base on a textile would be unusual, but these reports are better handled by the statistical component introduced in Lab 5.

Implementing the tarnish rule also requires explicitly identifying each nonmetallic material, since our Horn clauses do not support negated premises.

**Severity major with no damage:**

The difficulty with implementing this rule is that it relies on the absence of information. Positive Horn clauses can only derive conclusions from facts that are already known.

One potential solution is negation as failure, where the inability to derive `has_damage` is interpreted as the absence of damage. However, this would introduce additional complexity and break monotonicity, since new information could invalidate a previously derived conclusion. We would also need to finish deriving damage-related conclusions before checking for their absence.

A simpler approach would be to have `to_facts` generate a `damage_none` fact whenever the damage list is empty. The main issue is that this assumes an empty list represents an actual absence of damage rather than incomplete reporting.
