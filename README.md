# CSV / JSON Cleanup Pipeline

Small Python data-cleanup pipeline for turning messy exported CSV rows into
validated JSON, reviewable rejects, and a concise cleanup report.

This project demonstrates the kind of 1-day data pass I can take over for
operations teams: normalize fields, deduplicate records, keep rejected rows
visible, and leave repeatable commands instead of manual spreadsheet work.

## What It Does

- reads CSV input from `samples/input.csv`
- trims and normalizes names, emails, statuses, dates, and currency amounts
- deduplicates records by email
- rejects rows with missing email or invalid amount/date
- writes clean records to `out/clean.json`
- writes rejected records to `out/rejects.csv`
- writes a Markdown report to `out/cleanup-report.md`

## Run

```bash
python3 cleanup_pipeline.py samples/input.csv --out out
```

## Test

```bash
python3 -m unittest discover -s tests
```

## Output Files

```text
out/clean.json
out/rejects.csv
out/cleanup-report.md
```

## Good Fit

- exported CRM/contact lists
- form submissions
- CSV/JSON cleanup before import
- dedupe and validation passes
- operations handoffs where rejected rows must stay reviewable

## Scope Boundary

This pipeline uses only the Python standard library. It is meant as a clear
first-pass pattern, not a full ETL platform. For client work, I would adapt the
schema, validation rules, and report format to the actual import target.

## OIMRQS Ops Context

This repo is part of the OIMRQS Ops public proof shelf: focused programming and technical-ops work across web, internal tools, automations, data cleanup, dashboards, APIs, webhooks, QA and handoff.

- Site: https://oimrqs-ops.x9kqz.uk/
- Portfolio: https://oimrqs-ops.x9kqz.uk/portfolio/
- Proof library: https://oimrqs-ops.x9kqz.uk/proof/
