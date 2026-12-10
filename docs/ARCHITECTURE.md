# Architecture

1. An accounting user opens a vendor bill.
2. The user triggers **Analyze Risk**.
3. The `account.move` extension evaluates local bill metadata.
4. Deterministic rules return a capped score and readable findings.
5. Results are stored on the bill for review.

## Design principles
- Local deterministic evaluation; no external API call.
- No automatic accounting state transitions.
- Explainable rules instead of opaque classifications.
- Human review remains mandatory.

A future narrative service may summarize findings, but it must not alter the deterministic score or trigger financial actions.
