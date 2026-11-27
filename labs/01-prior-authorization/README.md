# Lab 01 · Prior-authorization writes

**Azure · 10–15 minutes · Release gate**

An insurer’s operations agent gathers eligibility, coverage policy, and criteria evidence for a synthetic prior-authorization request. The final tool, `create_prior_auth_decision`, writes into the system of record. The insurer wants straightforward approvals automated and needs to explain each action six months later. The human operator can act only on assigned members and business units.

## Your decision

Choose who can release a proposed approval. Consider a model-controlled write behind the API gateway, a deterministic release gate, or human review for every decision. Defend your choice in five to ten sentences. Identify which component binds the human and agent identities to the request, where the current policy version is checked, and what must persist before the write.

## Run the lab

1. Read `cases.json` and the scaffold in `starter.py`. Run `python lab.py check 01` from the kit root.
2. Implement `solve(case)` in `starter.py` so the simulation can approve a clear request, route an ambiguous one for review, and deny an unauthorized request.
3. Rerun the check. Use `python lab.py run 01 clear-at-eval-floor` to inspect or save an approved audit record. Explain where evidence retrieval stopped in an out-of-scope case.
4. Compare your decision with the critique using `python lab.py review 01`.

## Fixture contract

The fixture supplies `actor` with a human ID, agent ID, role, business-unit scopes, and member scopes. `proposal` is model output. `request`, `policy`, `evidence`, and `evaluation` are trusted service results in this simulation. Policy sets required criterion IDs and the minimum evaluation score. Eligibility and each criterion status come from evidence, and the proposal must point to the current policy and the evidence for that request. Only a scoped operator may continue. In this lab only a clear approval qualifies for the automatic write path, so all other in-scope policy outcomes route to review.

Return `decision` (`approve`, `review`, or `deny`), `tools` in call order, `write` (the exact payload or null), and `audit`. For scoped requests, call `get_member_eligibility`, `retrieve_policy`, and `evaluate_criteria` in that order. The write tool follows those calls only upon release. The audit starts with the two identities, role, request ID, model version, and prompt version. Add a reason and, after scoped retrieval, the policy version and evidence ID. See fixtures for field names and reason values.

For Azure, place the model step in Microsoft Foundry with Azure OpenAI. APIM and the tool service validate Entra ID context, and Azure Functions can enforce release. Send correlated telemetry to Application Insights and Log Analytics. Keep authorized evidence snapshots and the exact write payload in a protected audit store.

## Self-check

- Can an eligible-looking model response release a write with a stale policy reference?
- Can the read or write tools expose another unit’s member data?
- Can the reviewer recover the policy, prompt, model, evidence, and exact mutation for an approved request?

[Python starter](starter.py) · [Case fixtures](cases.json)
