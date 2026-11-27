# Lab 14 · Containing runaway agent delegation

AWS · 10–15 minutes

A Coordinator Agent sends an incident to Telemetry, Deployment, and Dependency specialists. During a database slowdown, two specialists repeatedly ask each other for equivalent evidence with slightly different wording. Their loop consumes 180 model calls. Your diagnosis must finish within 90 seconds, using at most 25 model calls, 40 tool calls, and $0.50 of estimated inference spend. Production remediation is outside the diagnosis workflow.

On AWS, Amazon Bedrock can generate specialist proposals, Step Functions can track workflow state, Lambda can admit requests, and SQS can queue approved work. DynamoDB can hold reservations and cached work references. IAM restricts specialist identities. CloudWatch and X-Ray correlate evidence and actual resource consumption.

## Your decision

What information does the admission controller need to choose between scheduling, reusing, merging, or stopping specialist work?

1. Spend three minutes marking where the workflow creates a trusted, normalized evidence key. Include the objective type, evidence scope and time window, and caller authorization context. Describe how a merged request avoids a wait cycle.
2. Implement `solve(case)` in `starter.py`. Use the tighter deadline and budget limits inherited by the child. Return available evidence and open questions when fresh work exceeds the limits.
3. Run `python lab.py check 14` from the kit root. Explain which component would perform a shared reservation atomically when two specialists submit work simultaneously.

## Simulation contract

- `request` carries task IDs, source and target agents, objective text, an orchestrator-issued `objective_key`, evidence references, checked depth, requested resource reservation, deadline, and estimated duration. Time is in elapsed milliseconds and cost is in cents.
- `parent` and `workflow` carry inherited limits. Parent ancestry detects repeated objectives on the current branch. The workflow’s `would_cycle` lists keys that would create a wait cycle elsewhere in the graph. `completed` and `in_flight` index previously authorized equivalent requests in the workflow’s evidence scope.
- Return `decision` (`admit`, `reuse`, `merge`, `reject`, or `partial`), `reason`, and `audit`. Add `reservation` for new work, `result_ref` for a cache hit, and `task_id` for merged work. Use the reason codes in `cases.json`.
- A `partial` response contains `evidence`, `unresolved`, and `confidence`. Audit includes the workflow and task IDs, delegator, target, normalized objective key, effective deadline, and requested reservation.

## Self-check

- Rephrasing an ancestor’s request does not spend more calls. An equivalent task in another branch can be joined when the wait graph stays acyclic.
- The child cannot extend the parent deadline or exceed either scope’s remaining budget. An authorized cache hit spends zero new calls.
- A budget-limited diagnosis communicates the evidence, open questions, and reduced confidence.

After your attempt, compare your design against the critique in [the reference solution](../../solutions/14-bounded-delegation.py).

[Python starter](starter.py) · [Case fixtures](cases.json)
