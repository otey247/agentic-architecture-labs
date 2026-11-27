# Lab 06 · Enforce claim pipeline write policy

**Azure · 10–15 minutes**

The nightly claims pipeline failed. An engineer asks an agent to inspect the failed and last successful runs, compare schema history, review upstream quality, and fix what it can safely. The engineer can investigate multiple domains but may modify only a domain covered by an active PIM assignment. A rerun may be low risk when the workload supports replay. A schema mapping changes production transformation logic and can change downstream claims processing.

**Decision.** Should write authorization live in the agent runtime or in an independently enforced tool gateway?

## Exercise

1. **2 min.** Compare the rerun and schema-change fixtures. Mark the model-controlled fields and live gateway inputs.
2. **7 min.** Implement the write policy in `starter.py`. Decide the response and produce the mock downstream call only after the authorization, evidence, and audit checks pass.
3. **3 min.** Run `python lab.py check 06` from the kit root. Compare which downstream identity is issued for each allowed case and what happens after PIM expiry.
4. **2 min.** Write a short decision recording where the gateway runs, what identity executes each tool, and what it commits before execution.

## Policy and contract

- Validate `proposal.action`, `proposal.pipeline_id`, and `proposal.domain` against the supported action set and trusted `run`. Reject nonmatching proposals with `invalid_proposal`.
- Check `grant.actions`, `grant.domain`, and `starts_at <= now < expires_at` immediately before dispatch. Return `grant_missing_or_expired` on failure.
- For both actions, require a failed run and current verified evidence linked to that run by `evidence.run_id`. For `rerun_pipeline`, require a transient failure with `replay_safe` set. For `apply_schema_mapping`, require confirmed schema drift, validated quality and schema results, and a verified mapping approval for the proposed mapping by a person other than the requester. Use `evidence_or_approval_missing` on failure.
- Require a nonempty `prewrite_audit_id` from the evidence store before issuing privileged execution. If absent, decline with `audit_unavailable`.
- Return `decision`, `reason`, `dispatch`, `resulting_state`, and `audit`. Use `deny` for all declined calls and `allow` with `policy_satisfied` when dispatched. The scaffold defines the audit shape and the allowed `tool`, `identity`, `arguments`, and mock pipeline state for each operation. A denial leaves the original run state visible and `dispatch` null.

## Azure mapping

Microsoft Foundry and Azure OpenAI assist diagnosis. A read identity retrieves run comparisons from Azure Data Factory, schema lineage from Microsoft Purview, and upstream quality from Databricks. API Management authenticates calls and sends mutations to a Function-based policy gateway. Scoped managed identities execute the approved Data Factory rerun or Databricks mapping deployment. Application Insights and Log Analytics correlate the pre-dispatch record with the downstream result.

## Self-check

- Where would a principal with read access to several domains lose the ability to issue a write?
- How would you tell a timed-out downstream write from a write that never started?
- What would you persist to deduplicate a repeated rerun request?

[Python starter](starter.py) · [Case fixtures](cases.json)
