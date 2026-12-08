# Risk model notes: what the weights mean

Date: 2026-12-08

The tail score is a transparent weighted sum (see src/risk_model.py):
open critical defects 0.35, overdue maintenance 0.25, parts stockout
0.20, low fleet readiness 0.10, recent AOG history 0.10. Bands: High
>= 60, Medium >= 35, Low < 35.

Two things to keep in mind when reading a score. First, the weights are
a starting point, not a fitted model — if the data ever shows one factor
dominating real AOG events, the weights should move. Second, the parts
stockout factor only fires when the required part is out of stock at the
defect's own station; a part available elsewhere does not help a grounded
tail until it is shipped.

Current sample snapshot: 36 AOG events, 999.4
grounded hours, 16 open critical defects,
29 overdue maintenance records.

All inputs are SYNTHETIC sample data.
