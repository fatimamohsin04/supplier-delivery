# Validation

Checked 14 Oct 2026.

`python analysis.py`, `python -m unittest -v` and `python explore.py` ran successfully. Six boundary checks passed: split receipt completion, one late line failing an order, a receipt after the cutoff, orphan/excess receipts, cancelled orders and an order with a future line promise. The pandas script independently matched order denominators and OTIF counts for every supplier.

The results apply to the included synthetic fixture and named boundary examples. No company system or real operational performance was tested.

The browser report was checked in Microsoft Edge. Supplier filtering changed the visible rows, the chart loaded, and desktop and mobile views had no page-level overflow or JavaScript errors. Screenshots are in `reports/images/`.
