# Contributing

## Workflow

1. Pull the latest `main`: `git checkout main && git pull`
2. Create a branch for your work: `git checkout -b <name>/<short-topic>`
   (e.g. `enes/cbor-codec`, `omer/benchmark-harness`)
3. Commit small, focused changes with clear messages.
4. Push and open a Pull Request into `main`. At least one teammate reviews before merging.
5. Do not push directly to `main`.

## Before opening a PR

```bash
pytest
```

All tests should pass. GitHub Actions runs the same tests on Python 3.10-3.13
for every PR; a PR with a red check is not merged.

## Code style

- Python 3.10+
- Type hints on public functions
- Keep protocol code in `src/sayonce/`, experiment code in `src/sayonce/bench/`
  (5G NR simulation in `sionna_nr/`)
