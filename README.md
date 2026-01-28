# Minimal maintenance exercise (dependency/CI/chore)

This small project is a focused maintenance exercise modeled after the intent of
`fake-useragent` PR #141: removing an unnecessary dependency, making CI reliable,
and tidying duplicated helper scripts.

## What changed (high level)

- Tests use `unittest.mock` from the Python standard library (no external `mock` package).
- `requirements.txt` no longer lists `mock`.
- GitHub Actions installs dependencies from `requirements.txt` and runs `python -m pytest`.
- Local/CI test helper scripts share one implementation.

## Setup

Create/activate a Python 3 environment, then install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run tests

CI and local development both expect:

```bash
python -m pytest
```

Optional helpers:

- Local: `python scripts/run_tests_local.py`
- CI-like: `python scripts/run_tests_ci.py`

## Engineering check

Run the end-to-end self-check script:

```bash
python auto_engineering_check.py
```

It will:

- Run `pytest` and capture the exit code
- Verify `requirements.txt` does not declare the external `mock` package
- Verify the test suite uses `unittest.mock` instead of importing `mock`
- Write a summary log to `logs/engineering_check.log`

Exit code is `0` only when all checks pass.
