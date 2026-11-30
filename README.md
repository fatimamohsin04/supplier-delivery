# Supplier delivery analysis

When do partial receipts count as an order delivered on time and in full?

The generator uses seed 73. All suppliers, orders and receipts are fictional. It deliberately creates late and partial deliveries to exercise the reporting rules. This is a stress scenario, not a benchmark for Saudi suppliers. The observation cutoff is 31 March 2026.

An order becomes eligible when the last promised date among its non-cancelled lines is at or before the cutoff. Every eligible line must be received in full by its own promised date for the order to count as on time and in full (OTIF). A line is not complete at its first partial receipt. SQL running totals find the first date cumulative quantity reaches the order quantity. Receipts after the cutoff cannot close the historical snapshot.

## Run

The core pipeline needs Python 3.10 or later and no extra packages.

```sh
python analysis.py
python -m unittest -v
```

The CSV fixtures are included. `generate_data.py` recreates them with the same seed. `analysis.py` writes a SQLite database, JSON results, a quarantine log and a filterable browser report under `outputs/`.

For the independent pandas check and chart:

```sh
python -m pip install -r requirements.txt
python explore.py
python -m http.server 8000
```

Open `http://localhost:8000/outputs/dashboard.html`. The chart is included, so the report can also be opened directly. The filter changes visible table rows. No data leaves the browser.

## Files to inspect

- `metrics.sql`: denominator, cutoff and aggregation rules.
- `analysis.py`: validation, database loading and report export.
- `explore.py`: pandas cross-check and matplotlib chart.
- `test_analysis.py`: small examples for the important boundary cases.
- `data/DICTIONARY.md`: fields and definitions.
- `reports/findings.md`: results and interpretation limits.
