Diego Romero-Tovar
CSC-4880

Project Description:

Heritage Sentinel is a CSC-4880 project that spans the entire semester, with the goal of developing an AI system that can assess damage to cultural heritage artifacts, plan possible restoration steps, and track artifact provenance. The project is intended to be split into various modules that will be developed and integrated throughout the semester. Our primary algorithm will initially be a uniform Breadth-First Search (BFS), designed with modularity in mind. This foundation is built to provide a strong starting point, with reusable and adaptable code that can serve various purposes as the project continues to develop.


Existing Modules:

Week 1: 

Set Up

Week 2:

Testing

Week 3:

Constraints & Reproducibility

- `src/csp.py` - generic backtracking CSP solver, no heritage vocabulary
- `src/restoration_csp.py` - the restoration plan as a CSP (all-different, prerequisites, and a funding tranche cap on slots 1-2)
- `src/main_csp.py` - runs the solver using `config.json` and prints the plan along with the config used
- `tests/test_csp.py` - solution counts (5 / 1 / 0 for caps 4 / 3 / 2), the extended `is_valid_plan`, and a cross-process reproducibility test

Run with:

    python src/main_csp.py
    python -m pytest


Week 4:

Validation

Checks incoming damage reports against a rule base with forward chaining and logs a proof for every rejection.
