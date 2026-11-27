# Lab 18 · Publishing a trusted metric

Google Cloud · 10–15 minutes

A retailer has three gross margin percentages for the same reporting period. Finance reports 29.8%, Operations 33.1%, and Looker 31.4%. The calculations differ in their treatment of returns, stale exchange rates, and internal transfers. A Gemini agent proposes a new metric version and calculation. Finance requires reconciliation to a signed control total, source age under 24 hours, relative variance below 0.25%, and approval from the finance metric owner for any change in meaning. Existing dashboards must remain reproducible.

## Decision

Design the deterministic gate that decides when a model-proposed metric version can become queryable.

1. Inspect the proposal and trusted evidence with `python lab.py case 18 publish_approved` from the kit root. Sketch where the model proposes a definition, where finance signs the evidence, and where publication becomes visible.
2. Complete `solve(case)` in `starter.py`. Implement the gate order and record the exact version and evidence used. Leave existing dashboard pins intact.
3. From the kit root, run `python lab.py check 18`. Explain which controls would keep a concurrent publisher from replacing a version approved or used by another consumer.

## Fixture contract

`proposal` carries the metric ID and version, definition, SQL, source versions, lineage, exclusions, model and prompt versions, and the model's predicted compatibility impact. `proposal_hash` represents the digest computed by a trusted service over that immutable record. `registry` supplies the active definition, registered versions, owner, and dashboard pins. `sources` gives version-specific ages. `reconciliation` carries the proposed and signed control values as decimal strings, the verified signature flag, a control reference, and its bound proposal hash. The trusted `compatibility` record binds an independent meaning-impact check to the same proposal hash. `approval`, when present, carries the owner, the decision, the verified signature flag, the bound proposal hash, and a stable reference.

Return `decision` and `reason` using the codes in `cases.json`, `dashboard_pins` copied from the registry, and an `audit` object with proposal, source, lineage, exclusion, model, prompt, variance, reconciliation, compatibility, and approval references. A successful `publish` includes `published_version` and otherwise leaves it null. The fixture's `audit_committed` flag is the receipt for the pre-publication record binding the exact proposal to its evidence. Use relative variance `abs(proposed - control) / abs(control)` and compare the unrounded ratio to `0.0025`. The provided helper formats the ratio as a percentage for audit. Reject a binding error even if the arithmetic passes.

## Google Cloud mapping

Gemini proposes the definition and SQL. Run the candidate calculation over versioned BigQuery inputs and retain Dataplex lineage. Cloud Run or Workflows can coordinate the comparison and approval, with publisher IAM separated from the proposing agent. Publish a new immutable registry version using an atomic precondition, and keep Looker consumers pinned until a deliberate migration. Retain publication evidence and link it from Cloud Logging.

## Self-check

- Signed evidence and exact source versions control publication, including strict boundary cases.
- Approval must cover the candidate definition and SQL and come from the registered owner.
- Every dashboard resolves to its original metric version after publication.
- The publication record can reproduce the reported value and explain its exclusions.

[Python starter](starter.py) · [Case fixtures](cases.json)
