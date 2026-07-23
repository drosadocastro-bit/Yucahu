# Architecture

Yucahu keeps the public decision path small:

```text
environment state
-> simulator adapter
-> state summary and legal candidates
-> deterministic policy
-> optional bounded specialist advice
-> selected legal action
-> decision record
-> replay summary and review
```

## Core Modules

- `models.py` defines simulator-independent summaries, candidates, scores, and
  decision records.
- `policy.py` classifies a coarse phase and assigns bounded action scores.
- `agent.py` filters illegal candidates, resolves ties deterministically, and
  records the decision.
- `simulator_adapter.py` translates duck-typed environment objects at the
  boundary without importing an external runtime.
- `strategist.py` demonstrates capped advice in off, shadow, and active modes.
- `replay_summary.py` extracts compact facts without turning them into claims of
  general strategy strength.

Environment-specific implementation belongs in a private integration layer, not
in the public framework.
