# Handoff Notes

## Input

CSV export with:

```text
name,email,status,amount,submitted_at
```

## Task

Normalize records, reject unsafe rows, deduplicate by email, and create a
reviewable report before import.

## Deliverable

- `cleanup_pipeline.py`
- `out/clean.json`
- `out/rejects.csv`
- `out/cleanup-report.md`

## Validation Check

```bash
python3 -m unittest discover -s tests
python3 cleanup_pipeline.py samples/input.csv --out out
```

Expected sample output:

```text
clean=2 rejected=4 duplicates=1
```

## Remaining Risk

The schema is intentionally narrow. For a real client file, adjust required
columns, validation rules, and import formatting to the target system.

