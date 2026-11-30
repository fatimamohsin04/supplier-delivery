# Data dictionary

| File / field | Meaning |
| --- | --- |
| lines.line_id | Fictional unique purchase order line |
| lines.order_id | Parent order; several lines may share it |
| lines.supplier | Fictional supplier label |
| lines.ordered_at | Scenario order date |
| lines.promised_at | Promise for this line |
| lines.quantity | Positive integer units ordered |
| lines.cancelled | 0 active, 1 cancelled |
| receipts.receipt_id | Unique receipt event |
| receipts.line_id | Order line receiving the units |
| receipts.received_at | Scenario receipt date |
| receipts.quantity | Positive integer units in this receipt |

The cleaner rejects orphan receipts, receipts before ordering, cancelled-line receipts, duplicate IDs and cumulative receipts above the ordered quantity. Invalid or duplicate order lines are rejected; the first valid unique line is retained. The fixture includes an orphan and a negative receipt. No actual supplier information is used.
