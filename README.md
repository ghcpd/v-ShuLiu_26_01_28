# Minimal dependency-cleanup sample

This repository is a tiny Python project used to demonstrate dependency cleanup, CI workflow correctness, and chore-level script tidying similar to the intent of PR #141.

## Install dependencies

```bash
python -m pip install -r requirements.txt
```

## Run tests

```bash
python -m pytest
```

## Engineering check

```bash
python auto_engineering_check.py
```

The script writes a log to logs/engineering_check.log summarizing test results and dependency/import consistency checks.
