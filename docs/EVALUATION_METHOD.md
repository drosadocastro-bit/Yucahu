# Evaluation Method

Yucahu uses evidence-first experiment gates.

1. State the proposed mechanism before implementation.
2. Choose one primary outcome and explicit harm guards.
3. Compare against same-session controls where possible.
4. Alternate player position or environment role.
5. Report sample size, uncertainty, and failed runs.
6. Inspect replay-derived mechanisms separately from aggregate outcomes.
7. Promote a change only when its precommitted gate passes.

Synthetic environments are useful for correctness and regression testing, but
they do not establish field strength. A specialist that changes decisions must
also be evaluated in shadow mode so advice quality and integration effects can
be distinguished.
