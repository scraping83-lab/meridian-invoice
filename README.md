# Meridian Invoice

A small command line tool that turns a CSV of line items into one invoice file per client, plus a `summary.json` with the totals. Used by the Meridian Coaching practice's billing run.

## Install and run

```bash
pip install -e .
meridian-invoice generate --input sample/items.csv --out out --tax-rate 0.08
```

Input CSV columns: `client,description,quantity,unit_price`.

## Development

```bash
pip install -e . pytest build
pytest -v
python -m build   # wheel and sdist in dist/
```

## Releasing

Releases are produced by the `Release` workflow when a pull request merges into `main`. The pull request label chooses the bump: `minor`, `major`, or the default patch. `scripts/bump_version.py` updates the version and prepends the pull request title to `CHANGELOG.md`.

## Requirements
Python 3.11 or newer. No third-party dependencies.
