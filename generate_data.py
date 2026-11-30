import csv
import random
from datetime import date, timedelta
from pathlib import Path


def save(path, columns, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        writer.writerows(rows)


def generate(folder):
    rng = random.Random(73)
    folder.mkdir(parents=True, exist_ok=True)
    lines, receipts = [], []
    for number in range(1, 601):
        ordered = date(2026, 1, 1) + timedelta(days=rng.randrange(90))
        promised = ordered + timedelta(days=rng.randint(5, 18))
        supplier = rng.choice(["Cedar", "Palm", "Dune"])
        cancelled = int(rng.random() < 0.05)
        for item in range(1, rng.randint(2, 4)):
            identity = f"P{number:04}-{item}"
            quantity = rng.randint(10, 60)
            lines.append(
                [
                    identity,
                    f"P{number:04}",
                    supplier,
                    ordered.isoformat(),
                    promised.isoformat(),
                    quantity,
                    cancelled,
                ]
            )
            first = max(1, quantity // 2)
            arrival = promised + timedelta(days=rng.randint(-3, 7))
            if not cancelled and rng.random() > 0.08:
                receipts.append(
                    [f"R{len(receipts) + 1:05}", identity, arrival.isoformat(), first]
                )
                if rng.random() > 0.12:
                    receipts.append(
                        [
                            f"R{len(receipts) + 1:05}",
                            identity,
                            (arrival + timedelta(days=rng.randint(0, 5))).isoformat(),
                            quantity - first,
                        ]
                    )
    receipts.append(["BAD1", "missing", "2026-02-01", 5])
    receipts.append(["BAD2", lines[0][0], "2026-02-01", -2])
    save(
        folder / "lines.csv",
        [
            "line_id",
            "order_id",
            "supplier",
            "ordered_at",
            "promised_at",
            "quantity",
            "cancelled",
        ],
        lines,
    )
    save(
        folder / "receipts.csv",
        ["receipt_id", "line_id", "received_at", "quantity"],
        receipts,
    )


if __name__ == "__main__":
    generate(Path(__file__).resolve().parent / "data")
