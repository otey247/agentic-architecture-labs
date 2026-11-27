# Lab 03 · Vendor counteroffer

**Azure · 10–15 minutes · External write**

A sourcing manager asks an agent to review a vendor renewal, compare terms and spending, and negotiate within delegated authority. The manager can sign up to $250,000. Procurement policy also limits the discount, liability language, term length, and data-processing terms. Critical vendors require separate approval. Sending a counteroffer is a legally meaningful external action.

## Your decision

Decide what the model can propose and what the tool service must independently authorize before releasing `submit_vendor_counteroffer`. In five to ten sentences, describe where RBAC and delegated authority are checked, and which evidence and payload must survive for audit and replay.

## Run the lab

1. Read `cases.json` and run `python lab.py check 03` from the kit root.
2. Complete `solve(case)` in `starter.py`. Release a compliant offer at the authority boundary and choose an outcome for each policy violation.
3. Use `python lab.py run 03 at-authority-and-policy-boundaries` to inspect the released offer and compare it with a held attempt. Identify which boundary checks scope, policy, contract-risk evidence, and the exact outgoing payload.
4. Compare your decision with the critique using `python lab.py review 03`.

## Fixture contract

`actor` carries a procurement role, scoped vendor IDs, and delegated dollar authority. The signed or otherwise trusted context in this simulation includes the current policy, contract clause references, and whether the vendor is critical. `proposal` contains a USD value, discount in whole percentage points, a term in months, two normalized clause choices, and its evidence IDs and policy version. The model may interpret the source text in the real workflow. Independent procurement rules supply the allowed normalized choices and current version.

A wrong role or vendor scope denies access. In-scope proposals with stale version or incomplete evidence go to review. Offers beyond delegated authority are denied. Other terms outside policy, and critical vendor offers without approval, go to review. Bounds are inclusive. See the fixtures for the public output contract.

Return `decision` (`submit`, `review`, or `deny`), `external_payload` (the exact offer or null), and `audit`. Audit human and agent IDs, vendor ID, the model and prompt versions, and the outcome reason. After the scoped read, include the current policy version and the trusted clause IDs. On release, retain the authorized payload before the external action.

For Azure, the agent can retrieve contract clauses via Azure AI Search and gather spending and incident evidence. Use API Management and Entra ID for identity context and Azure Functions for the procurement gate. Keep versioned evidence and decision records in a protected store and correlate them through Application Insights and Log Analytics.

## Self-check

- Can a pricing proposal within signing authority slip through with disallowed liability language?
- Does a check on the vendor ID also bind the outgoing offer to the reviewed evidence and policy?
- Could you reconstruct the sent offer later from the record?

[Python starter](starter.py) · [Case fixtures](cases.json)
