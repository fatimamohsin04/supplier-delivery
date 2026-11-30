import json
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
with sqlite3.connect(ROOT / "outputs/delivery.sqlite") as connection:
    lines = pd.read_sql_query("SELECT * FROM lines", connection)
    receipts = pd.read_sql_query("SELECT * FROM receipts", connection)
cutoff = "2026-03-31"
active = lines[lines.cancelled == 0]
last_promise = active.groupby("order_id").promised_at.max()
eligible = last_promise[last_promise <= cutoff].index
valid = active[active.order_id.isin(eligible)].copy()
observed = receipts[receipts.received_at <= cutoff].sort_values(
    ["line_id", "received_at", "receipt_id"]
)
observed["running"] = observed.groupby("line_id").quantity.cumsum()
joined = observed.merge(
    valid[["line_id", "quantity"]], on="line_id", suffixes=("_receipt", "_ordered")
)
completion = (
    joined[joined.running >= joined.quantity_ordered]
    .groupby("line_id")
    .received_at.min()
)
valid["completed_at"] = valid.line_id.map(completion)
valid["otif"] = valid.completed_at.notna() & (valid.completed_at <= valid.promised_at)
orders = valid.groupby(["supplier", "order_id"]).otif.min()
checks = orders.groupby("supplier").agg(["size", "sum"])
sql = pd.DataFrame(
    json.loads((ROOT / "outputs/supplier-metrics.json").read_text())
).set_index("supplier")
assert checks["size"].to_dict() == sql.eligible_orders.to_dict()
assert checks["sum"].to_dict() == sql.otif_orders.to_dict()
sql.otif_pct.plot.bar(color="#1c6257", rot=0)
plt.ylabel("Orders on time and in full (%)")
plt.ylim(0, 100)
plt.xlabel("Synthetic supplier")
plt.tight_layout()
plt.savefig(ROOT / "outputs/otif.png", dpi=160)
checks.to_csv(ROOT / "outputs/pandas-check.csv")
print("pandas order counts and OTIF totals match SQL")
