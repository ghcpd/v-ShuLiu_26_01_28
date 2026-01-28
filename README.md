# Minimal dependency cleanup & CI hygiene project

This tiny repo mirrors the intent of [fake-useragent/fake-useragent#141](https://github.com/fake-useragent/fake-useragent/pull/141):
- ✅ **Dependency cleanup**: drop the external `mock` package in favor of the standard library `unittest.mock` on Python 3.
- ✅ **CI reliability**: ensure GitHub Actions installs the right dependencies and runs `pytest` successfully in a clean environment.
- ✅ **Chore tidying**: deduplicate test runner scripts while keeping clear entry points for local development and CI.

## 🧱 Project layout
- `src/app.py` — simple `add(a, b)` function (public behavior unchanged)
- `tests/` — pytest suite; `test_mock_usage.py` now uses `unittest.mock`
- `scripts/` — shared `run_tests.py` plus thin wrappers `run_tests_local.py`, `run_tests_ci.py`
- `.github/workflows/tests.yml` — minimal GitHub Actions workflow
- `auto_engineering_check.py` — engineering/self-check script producing `logs/engineering_check.log`
- `report.json` — dependency change report (removal of `mock`)

## 📦 Dependencies
This project targets Python 3. Install dependencies from `requirements.txt`:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

> **Note:** The external `mock` package is **not** required on Python 3 because `unittest.mock` is part of the standard library.

## ✅ Running tests
From the project root:

```bash
python -m pytest
```

You can also use the convenience scripts:

- Local: `python scripts/run_tests_local.py`
- CI-style (quiet): `python scripts/run_tests_ci.py`

Both delegate to `scripts/run_tests.py` for shared logic.

## 🤖 Auto engineering check
Run the self-check script to validate tests and dependency consistency:

```bash
python auto_engineering_check.py
```

This will:
- Run `pytest` and capture the exit code
- Verify `requirements.txt` does **not** list the external `mock` package
- Optionally verify `tests/test_mock_usage.py` imports `unittest.mock`
- Write a summary log to `logs/engineering_check.log`

Exit status:
- `0` if all checks pass
- Non-zero if any check fails (inspect the log for details)

## 🚦 CI (GitHub Actions)
Workflow: `.github/workflows/tests.yml`
- Checks out code
- Sets up Python `3.x`
- Installs `requirements.txt`
- Runs `python -m pytest -q`

This mirrors the expected steps in a clean environment and should pass after the dependency cleanup.

## 🧾 Dependency change report
See `report.json` for a machine-readable summary of dependency adjustments (e.g., removal of `mock==5.1.0` in favor of `unittest.mock`).
