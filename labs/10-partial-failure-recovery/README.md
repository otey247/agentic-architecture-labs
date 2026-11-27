# Lab 10 · Recover an uncertain financial write

Azure · 10–15 minutes

A utility's billing-dispute workflow recommends a $1,200 credit on a $4,800 dispute. Azure Durable Functions schedules the write activity. The billing system posts the credit just before the activity crashes. The workflow has no confirmation, the billing API has no idempotency key, and another agent may be processing the same dispute. A representative's delegated authorization can expire while the workflow is paused.

**Decision.** What may the execution boundary do after a credit attempt ends without a confirmed outcome?

1. Sketch the credit state transitions. Identify the durable record that must exist before first dispatch, the concurrency precondition, and what proves a credit posted.
2. Complete `solve` in `starter.py`. Use the recorded ledger state, current authorization, and billing lookup evidence to choose the next action for one operation.
3. Run `python lab.py check 10` from the kit root. Describe where you would inject a crash to demonstrate that the design prevents a second credit and withholds customer confirmation until the outcome is known.

### Contract

`credit` binds a stable `operation_id` to the account and amount. `authorization` is the current decision for the exact proposal. `claim` reports whether a conditional durable first-dispatch reservation succeeded. `ledger` gives the prior state (`new`, `attempted`, `unknown`, or `confirmed`) and any receipt. `billing_rows` is the authoritative lookup response with operation reference, account, amount, and receipt. An empty lookup can reflect delayed visibility. The billing reference is searchable metadata and provides no deduplication guarantee.

Return an `action`, next `state`, optional `receipt` represented by a value or null, and `notification_key` represented by a stable outbox key or null. Return `audit` with workflow, attempt, operation, account, amount, state before and after, human and agent, policy version, authorization result, claim result, action and receipt, and evidence references. The fixtures specify the action vocabulary.

### Self-check

- Two concurrent activities can produce at most one first dispatch.
- A uniquely matched billing receipt can resolve an uncertain attempt. Missing or conflicting evidence makes the operation hold.
- Only a confirmed credit qualifies for an idempotently queued notification. A fresh financial mutation checks current authority.

In Azure, a Durable Functions activity can perform the external write behind API Management. A Cosmos DB conditional record can reserve the stable operation and an outbox can key notification on the same operation. Use Entra identity and a policy check for current authority, and correlate attempts and receipts with Application Insights. [Microsoft Learn Durable Functions execution guarantees](https://learn.microsoft.com/en-sg/azure/azure-functions/durable/durable-functions-types-features-overview)

[Python starter](starter.py) · [Case fixtures](cases.json)
