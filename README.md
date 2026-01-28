# Goldeneye Prime - Minimal Maintenance Project

This project mirrors a small maintenance PR focusing on:
- **Dependency cleanup**: replace external `mock` with standard library `unittest.mock`.
- **CI reliability**: ensure GitHub Actions installs the right dependencies and runs tests.
- **Chore tidying**: deduplicate test runner scripts and add engineering checks.

## Requirements

- Python 3.9+
- Install dependencies:

```bash
pip install -r requirements.txt
```

## Run Tests

```bash
python -m pytest
```

## Auto Engineering Check

```bash
python auto_engineering_check.py
```

- Logs are written to `logs/engineering_check.log`.
- The script runs pytest, checks dependencies (no external `mock`), and statically inspects `tests/test_mock_usage.py` to ensure `unittest.mock` is used.

## CI

GitHub Actions workflow is defined in `.github/workflows/tests.yml` and runs `python -m pytest` after installing `requirements.txt` on Python 3.9–3.12.
