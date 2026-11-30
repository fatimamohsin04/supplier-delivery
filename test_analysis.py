import unittest

from analysis import clean, database, metrics


def line(identity, order="p", quantity=10, cancelled=0):
    return {
        "line_id": identity,
        "order_id": order,
        "supplier": "Palm",
        "ordered_at": "2026-03-01",
        "promised_at": "2026-03-10",
        "quantity": str(quantity),
        "cancelled": str(cancelled),
    }


def receipt(identity, item, day, quantity):
    return {
        "receipt_id": identity,
        "line_id": item,
        "received_at": day,
        "quantity": str(quantity),
    }


class DeliveryTests(unittest.TestCase):
    def test_partial_receipts_complete_once(self):
        lines, receipts, _ = clean(
            [line("a")],
            [receipt("r1", "a", "2026-03-08", 4), receipt("r2", "a", "2026-03-10", 6)],
        )
        result = metrics(database(lines, receipts))[0]
        self.assertEqual((result["eligible_orders"], result["otif_orders"]), (1, 1))

    def test_one_late_line_fails_whole_order(self):
        lines, receipts, _ = clean(
            [line("a"), line("b")],
            [
                receipt("r1", "a", "2026-03-09", 10),
                receipt("r2", "b", "2026-03-11", 10),
            ],
        )
        result = metrics(database(lines, receipts))[0]
        self.assertEqual((result["eligible_orders"], result["otif_orders"]), (1, 0))

    def test_future_receipt_does_not_close_snapshot(self):
        lines, receipts, _ = clean([line("a")], [receipt("r1", "a", "2026-04-01", 10)])
        result = metrics(database(lines, receipts))[0]
        self.assertEqual(
            (result["incomplete_orders"], result["outstanding_units"]), (1, 10)
        )

    def test_excess_and_orphan_are_rejected(self):
        _lines, receipts, errors = clean(
            [line("a")],
            [
                receipt("r1", "a", "2026-03-09", 11),
                receipt("r2", "missing", "2026-03-09", 1),
            ],
        )
        self.assertEqual((len(receipts), len(errors)), (0, 2))

    def test_cancelled_is_excluded(self):
        lines, receipts, _ = clean([line("a", cancelled=1)], [])
        self.assertEqual(metrics(database(lines, receipts)), [])

    def test_order_with_future_line_is_not_yet_eligible(self):
        future = line("b")
        future["promised_at"] = "2026-04-05"
        lines, receipts, _ = clean(
            [line("a"), future], [receipt("r1", "a", "2026-03-09", 10)]
        )
        self.assertEqual(metrics(database(lines, receipts)), [])


if __name__ == "__main__":
    unittest.main()
