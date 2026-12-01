# Findings

At the cutoff, 509 generated orders are eligible and 25 were received on time and in full (4.91%). There are 207 incomplete eligible orders with 6,262 outstanding units. The low rate is intentional: the generator creates a difficult delivery scenario to test the report.

A split receipt is accumulated at line level before an order is classified. A single late or incomplete line makes the whole order fail OTIF. Orders with a future line promise wait until that promise is due before entering the denominator. Cancelled lines are excluded; an entirely cancelled order has no denominator entry.

The report measures delivery against the generated promised dates.
