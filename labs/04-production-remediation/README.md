# Lab 04 · Production remediation

**Azure · 10–15 minutes · Risk-tiered actions**

Checkout latency spikes across an enterprise’s production estate. An operations agent can compare Application Insights traces, Azure Monitor metrics, deployment history, and a change ticket. A restart may be appropriate after checking service recovery evidence. A rollback has extra risk because the previous application version could be incompatible with the current schema. Some engineers have read-only access and write roles are temporary and subscription-scoped.

## Your decision

Decide whether the agent executes its chosen action or proposes a typed remediation plan for a separate control layer. Describe the role of the model, where Azure RBAC is checked, and how evidence and approval differ for restart and rollback. Specify what must be committed immediately before the mutation. Use five to ten sentences.

## Run the lab

1. Inspect the traces and role assignments in `cases.json`. Run `python lab.py check 04` from the kit root.
2. Implement `solve(case)` in the scaffold. Keep read access, the simulation’s write eligibility, and different action prerequisites explicit.
3. Compare an approved restart with a blocked rollback. Use `python lab.py run 04 rollback-schema-incompatible` to capture the decision trail and explain why an active elevation and a matched subscription cannot establish schema compatibility.
4. Compare your decision with the critique using `python lab.py review 04`.

## Fixture contract

`resource` identifies the service and subscription. `actor.read_subscriptions` controls the four evidence reads. `actor.elevation` describes the effective write role, expiry tick, and subscription. The gate checks it at `now_tick`, with the role invalid at expiry. `evidence` supplies record IDs, anomaly and restart readiness, recent deployment correlation, schema compatibility, and change ticket state. `proposal` contains an action and, for rollback, a deployment ID. `policy` defines the role and minimum evaluation score.

A restart needs an active anomaly and restart-ready service. A rollback needs the anomaly and deployment correlation, compatible schema, and an approved ticket for the same subscription, service, and target deployment. A missing mutation prerequisite goes to review, and a scope or role violation is denied. Return `decision` (`execute`, `review`, or `deny`), `tools` in call order, `mutation` (payload or null), and `audit`. Include both identities, role and role expiry, target service and subscription, model, prompt, policy and evaluation, evidence IDs after authorized reads, reason, and exact authorized mutation when released.

Entra ID and PIM provide scoped, time-limited context. APIM routes authenticated calls and a mutation service can enforce action policy as well as verify effective authorization. For a production Azure service, use narrowly scoped managed identities, Application Insights and Azure Monitor for evidence, and protected correlation records for audit.

## Self-check

- Can a scoped reader turn a recommendation into a write with an expired elevation?
- Does an approved change ticket authorize a rollback for a different target?
- How would your production design bind an intent record to the resulting service state?

[Python starter](starter.py) · [Case fixtures](cases.json)
