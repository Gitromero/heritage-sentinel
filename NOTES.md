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

# Lab 5

**Retrospective analysis of the test reports:**

Based on the distinction between logical and statistical validation, the following would be reasonable initial expectations:

- **a-odd1 (stone, corrosion, minor):** Quarantine. Corrosion on stone is not explicitly prohibited but is statistically unusual.
- **a-odd2 (ceramic, crack + fading + corrosion, major):** Quarantine. Corrosion on ceramic is unusual, as is the combination of three damage types.
- **a-odd3 (textile, crack + loose_base, major):** Potentially accept. The report satisfies the logical requirements regarding structural damage, although the combination itself is unusual.
- **a-bad1 (stone, rot, minor):** Reject, since it violates the rule regarding rot on inorganic materials.
- **a-bad2 (marble):** Reject during schema validation, since marble is not a recognized material.

**Analysis of the results:**

The most interesting result was a-odd3, which was quarantined with a score of -9.24, making it the least probable of the three unusual reports.

Although the report satisfies the logical requirements, textile represents only approximately 10% of the reference data. Furthermore, cracks are uncommon on textiles, and a loose base on textile does not occur in the reference data.

Since the model combines several individual probabilities, multiple unlikely characteristics can significantly reduce the overall probability of a report. This demonstrates how a logically valid report can still be statistically unusual.

**Independence:**

One limitation of the model is that it assumes individual damage types are independent given the material. While this simplifies the implementation, it does not necessarily reflect how physical damage occurs.

For example, a statue with a loose base may develop cracks due to additional movement and mechanical stress. By treating these events independently, the model could underestimate the probability of observing both together. Interestingly, this relationship is already somewhat represented by the structural risk rule from Lab 4.

**Parameters:**

The five possible materials give us four independent parameters, since their probabilities must sum to one. Each of the five damage types has a binary probability for each material, contributing another 25 parameters. Finally, the three severity levels across three damage buckets contribute six parameters.

`4 + 25 + 6 = 35 parameters`

With 400 reference reports, the model has a reasonable amount of data relative to its complexity. However, the distribution of these reports is also important. Textile only represents approximately 40 reports.

If the reference dataset were reduced to 40 reports, we would expect around four textile reports. Many of the associated probabilities would consequently be influenced more heavily by smoothing than by actual observations.

**Smoothing:**

The purpose of smoothing is to prevent the model from assigning a probability of zero to combinations that were not observed in the reference data. Without smoothing, a single unobserved combination could reduce the entire probability of a report to zero, resulting in an attempt to calculate `log(0)`.

From a practical perspective, the absence of a combination in historical data does not necessarily imply that it is impossible. Smoothing accounts for this uncertainty while still assigning relatively low probabilities to previously unobserved events.

**Calibration:**

The held-out quarantine rate was 2.15%, relatively close to the intended rate of 2%. This is likely due to the small number of parameters relative to the reference data and the fact that both datasets originated from the same generator.

Increasing the complexity of the model or reducing the amount of reference data could make it more susceptible to overfitting. Collecting data from a different distribution could also affect the quarantine rate independently of overfitting.

Overall, the threshold appears to generalize well to data originating from the same distribution, but this does not guarantee that it will remain appropriate under different conditions.

**Drifted batch:**

The main issue with batch B is not the individual reports but the frequency with which certain materials are reported. A textile with fading is entirely reasonable. However, textiles account for approximately 40% of batch B compared to 10% of the reference data.

Since the record-level validator evaluates reports independently, it cannot recognize this change in the overall distribution. The batch-level chi-square test addresses this limitation by evaluating the collective characteristics of the reports.

**Quarantine versus reject:**

Statistically unusual information is not necessarily incorrect. In the case of a-odd3, the report could describe a legitimate but uncommon artifact.

Quarantining rather than rejecting preserves this information for manual review. However, it also introduces additional work and delays potentially valid reports. Since the threshold is calibrated around the second percentile, approximately 2% of normal reports are expected to be quarantined.

If preserving rare discoveries were more important than identifying potential reporting errors, I would consider reducing the threshold to the 0.5th percentile. This would reduce unnecessary reviews at the cost of allowing more potentially incorrect information into the accepted dataset.

Ultimately, the appropriate threshold depends on the consequences of accepting incorrect information compared to delaying valid information.

**Part E:**

The additional severity check evaluates whether the distribution of severity levels within a batch is consistent with the reference data. Since there are three possible severity levels, the chi-square test has two degrees of freedom and a critical value of 13.816.

Across 50 clean batches, the highest observed statistic was 12.37. After reclassifying every minor report in a clean batch as major, the statistic increased to 77.46, demonstrating that the test can identify significant changes in severity reporting.

Interestingly, batch B produced a statistic of only 7.19. This makes sense given that batch B primarily modified the material distribution rather than severity.

This demonstrates the benefit of evaluating multiple distributions independently, since a batch can exhibit significant changes in one characteristic while remaining consistent in another.
