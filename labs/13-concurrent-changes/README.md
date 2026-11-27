# Lab 13 · Coordinating concurrent agent changes

Azure · 10–15 minutes

The retailer’s Schema Agent reads canonical data-product version 41 and proposes renaming `customer_id`. During planning, the Pipeline Agent commits a transformation that depends on that field. Version 42 now contains a change the rename could break. A Quality Agent can also propose independent validation rules. Breaking schema and PII changes require approval, and a workflow can retry after it loses the response to a commit.

In Azure, Foundry agents submit proposed changes through API Management. A Durable Functions workflow can coordinate the commit service and Service Bus delivery. Cosmos DB holds canonical state and mutation receipts. Entra ID establishes the effective principal, and Application Insights connects attempts with evidence in the audit store.

## Your decision

Where can a proposal commit or rebase automatically once another agent has changed the canonical definition?

1. Sketch the commit boundary in three minutes. Mark what the model proposes and what the commit service verifies. Include where an ETag comparison and an idempotent receipt belong.
2. Implement `solve(case)` in `starter.py`. Test scope, retries, proposal freshness, dependency overlap, and approval binding. Use the reason codes in `cases.json`.
3. Run `python lab.py check 13` from the kit root. Write two sentences explaining what happens to the stale rename and a stale independent quality rule.

## Simulation contract

- `proposal` carries a mutation ID, agent and human principal, base version, resources written, dependency references, typed operations, and advisory risk. `authorized_resources` is an externally verified write scope. The fixture assumes the operation kinds have already been validated by the tool contract.
- `state.version` is the canonical version observed by the commit service. `history` contains the impact sets of intervening commits, including newly introduced dependencies. `history_floor` is the oldest version available for comparison. `receipts` stores successful mutations by ID with their request and committed version.
- `approval`, when present, includes the authorized proposal and target version. Commit-time policy determines which operation kinds require it.
- Return `decision` (`commit`, `rebase_commit`, `request_approval`, `reject`, or `replay`), `reason`, `result_version`, `applied_operations`, and `audit`. A commit advances the observed version by one. A replay returns the original committed version and applies zero operations.
- In `audit`, identify the mutation, both identities, observed and base versions, policy version, authorization decision, and applicable overlaps or approval. On a commit, record intent before the canonical update and a completion event after it.

## Self-check

- A stale change that overlaps an intervening dependency leaves version 42 intact. An independent compatible proposal can advance it.
- A breaking operation still requires approval when the proposal labels its risk `low`. Approval must cover the exact proposed change and observed target version.
- Replaying a successful request yields its original version. Reusing the ID with a different request is rejected.

After your attempt, compare your design against the critique in [the reference solution](../../solutions/13-concurrent-changes.py).

[Python starter](starter.py) · [Case fixtures](cases.json)
