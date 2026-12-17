Diego Romero-Tovar
CSC-4880

Project Description:

Heritage Sentinel is a CSC-4880 project that spans the entire semester, with the goal of developing an AI system that can assess damage to cultural heritage artifacts, plan possible restoration steps, and track artifact provenance. The project is intended to be split into various modules that will be developed and integrated throughout the semester. Our primary algorithm will initially be a uniform Breadth-First Search (BFS), designed with modularity in mind. This foundation is built to provide a strong starting point, with reusable and adaptable code that can serve various purposes as the project continues to develop.


Existing Modules:

Week 1:

Set Up

A generic BFS planner that finds a valid repair order for the restoration actions.

Week 2:

Testing

Pytest tests for the planner, with an is_valid_plan checker and stress tests.

Week 3:

Constraints & Reproducibility

Solves the repair schedule as a CSP with a funding cap and checks that runs are reproducible.

Week 4:

Validation

Checks incoming damage reports against a rule base with forward chaining and logs a proof for every rejection.

Week 5:

Probability

Quarantines unlikely reports with a small Bayesian network and flags batches that drift from the reference data.
