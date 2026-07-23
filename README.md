# Yucahu

Yucahu is an experimental framework for deterministic decision agents in
turn-based simulation environments. It explores legal-action ranking, bounded
strategy advice, decision logging, and evidence-first evaluation.

This public repository is intentionally simulator-independent. Competition
runtimes, proprietary engines, datasets, media, domain identifiers, submitted
artifacts, and raw evaluation records are excluded.

## Design Principles

- choose only from actions supplied as legal by the environment
- keep policy scores deterministic and bounded
- preserve the evidence behind each decision
- treat specialist advice as optional, capped, and mode-gated
- separate local measurements from claims about general performance
- prefer precommitted evaluation gates over retrospective storytelling

## Project Layout

```text
src/yucahu/              reusable agent modules
tests/                   synthetic-only tests
scripts/                 publication safety audit
docs/                    architecture and evaluation method
```

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest
python scripts/audit_public_content.py
```

## Publication Boundary

The public surface contains original, generic research code only. Local
adapters and evidence may use environment-specific contracts, but those remain
outside this repository. See `docs/PUBLICATION_BOUNDARY.md`.

## Status

Experimental and non-production. A passing local test or benchmark is evidence
about that particular run, not proof of broad strategy strength.
