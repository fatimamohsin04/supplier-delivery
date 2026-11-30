import csv
import html
import json
import sqlite3
from datetime import date
from pathlib import Path

from generate_data import generate

ROOT = Path(__file__).resolve().parent
CUTOFF = "2026-03-31"


def clean(lines, receipts):
    kept, rejected, accepted = {}, [], []
    for row in lines:
        try:
            identity = row["line_id"]
            ordered, promised = (
                date.fromisoformat(row["ordered_at"]),
                date.fromisoformat(row["promised_at"]),
            )
            quantity, cancelled = int(row["quantity"]), int(row["cancelled"])
            if (
                identity in kept
                or quantity <= 0
                or promised < ordered
                or cancelled not in (0, 1)
            ):
                raise ValueError("invalid or duplicate order line")
            kept[identity] = (
                identity,
                row["order_id"],
                row["supplier"],
                str(ordered),
                str(promised),
                quantity,
                cancelled,
            )
        except (ValueError, KeyError) as error:
            rejected.append({"row": row, "reason": str(error)})
    totals, seen = {}, set()
    for row in sorted(
        receipts, key=lambda r: (r.get("received_at", ""), r.get("receipt_id", ""))
    ):
        try:
            identity, line_id = row["receipt_id"], row["line_id"]
            received, quantity = (
                date.fromisoformat(row["received_at"]),
                int(row["quantity"]),
            )
            line = kept.get(line_id)
            if line is None:
                raise ValueError("receipt has no order line")
            if identity in seen or quantity <= 0 or str(received) < line[3] or line[6]:
                raise ValueError("invalid, cancelled or duplicate receipt")
            if totals.get(line_id, 0) + quantity > line[5]:
                raise ValueError("receipts exceed ordered quantity")
            totals[line_id] = totals.get(line_id, 0) + quantity
            seen.add(identity)
            accepted.append((identity, line_id, str(received), quantity))
        except (ValueError, KeyError) as error:
            rejected.append({"row": row, "reason": str(error)})
    return list(kept.values()), accepted, rejected


def database(lines, receipts, path=":memory:"):
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.executescript(
        "DROP TABLE IF EXISTS receipts; DROP TABLE IF EXISTS lines; CREATE TABLE lines(line_id TEXT PRIMARY KEY, order_id TEXT, supplier TEXT, ordered_at TEXT, promised_at TEXT, quantity INTEGER, cancelled INTEGER); CREATE TABLE receipts(receipt_id TEXT PRIMARY KEY, line_id TEXT REFERENCES lines(line_id), received_at TEXT, quantity INTEGER);"
    )
    connection.execute("PRAGMA foreign_keys=ON")
    connection.executemany("INSERT INTO lines VALUES(?,?,?,?,?,?,?)", lines)
    connection.executemany("INSERT INTO receipts VALUES(?,?,?,?)", receipts)
    connection.commit()
    return connection


def metrics(connection, cutoff=CUTOFF):
    return [
        dict(row)
        for row in connection.execute(
            (ROOT / "metrics.sql").read_text(), {"cutoff": cutoff}
        )
    ]


def main():
    if not (ROOT / "data/lines.csv").exists():
        generate(ROOT / "data")
    with (ROOT / "data/lines.csv").open(newline="") as stream:
        lines = list(csv.DictReader(stream))
    with (ROOT / "data/receipts.csv").open(newline="") as stream:
        receipts = list(csv.DictReader(stream))
    lines, receipts, rejected = clean(lines, receipts)
    output = ROOT / "outputs"
    output.mkdir(exist_ok=True)
    with database(lines, receipts, str(output / "delivery.sqlite")) as connection:
        result = metrics(connection)
    (output / "supplier-metrics.json").write_text(json.dumps(result, indent=2) + "\n")
    (output / "quarantine.json").write_text(json.dumps(rejected, indent=2) + "\n")
    heads = "".join(f"<th>{key.replace('_', ' ')}</th>" for key in result[0])
    body = "".join(
        '<tr data-supplier="'
        + row["supplier"]
        + '">'
        + "".join(f"<td>{html.escape(str(value))}</td>" for value in row.values())
        + "</tr>"
        for row in result
    )
    output.joinpath("dashboard.html").write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Supplier delivery</title><style>body{font:16px system-ui;background:#f5f4ed;color:#173b36;padding:5vw}main{max-width:1100px;margin:auto}h1{font-size:2.4rem}p{line-height:1.6;max-width:75ch}section{overflow:auto}table{border-collapse:collapse;min-width:800px;width:100%;background:white;margin-top:24px}th,td{text-align:left;padding:14px;border-bottom:1px solid #ccd8d3}th{background:#173b36;color:white}select{font:inherit;padding:8px}</style><main><p>SUPPLY / SCENARIO STUDY</p><h1>A partial delivery is not a completed order</h1><p>Synthetic purchase orders observed through 31 March 2026. OTIF means every line of an eligible order was received in full by its promised date. Cancelled lines and future promises are excluded.</p><label>Supplier <select><option value="all">All suppliers</option><option>Cedar</option><option>Palm</option><option>Dune</option></select></label><section><table><caption>Order-level delivery performance at the observation cutoff</caption><thead><tr>'
        + heads
        + "</tr></thead><tbody>"
        + body
        + '</tbody></table></section><p>Open overdue orders stay in the denominator. Receipts after the cutoff cannot improve the historical snapshot. These figures describe the generated scenario, not actual suppliers.</p><img src="otif.png" alt="Synthetic order-level OTIF by supplier" style="width:100%;max-width:850px"></main><script>document.querySelector("select").addEventListener("change",e=>document.querySelectorAll("tbody tr").forEach(row=>row.hidden=e.target.value!=="all"&&row.dataset.supplier!==e.target.value));</script></html>',
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "order_lines": len(lines),
                "receipts": len(receipts),
                "quarantined": len(rejected),
                "suppliers": result,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
