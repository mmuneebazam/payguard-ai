# Risk rules

| Rule | Points | Rationale |
|---|---:|---|
| Exact vendor + invoice reference duplicate | 65 | Strong duplicate indicator requiring review |
| Same vendor + same total within 7 days | 35 | Possible repeated billing pattern |
| Missing supplier invoice reference | 15 | Weakens traceability |
| Total >= 100,000 | 15 | High-value bill deserves additional review |
| Exact multiple of 1,000 | 5 | Low-confidence signal only |

The score is capped at 100. A high score means "review carefully", not "fraud confirmed". Tune thresholds to company policy and currency. Combine signals with human verification before any payment decision.
