# Lab 16 · Handling tool contract drift

Azure · 10–15 minutes

A sales agent resumes a checkpoint that planned to call version 2 of `update_opportunity_stage`. The CRM team has deployed version 3, which replaces `opportunity_id` with `record_ref`, changes the valid stage values, and introduces `change_reason`. A call assembled through field coercion can pass schema validation and still move the wrong opportunity to the wrong stage. Read-only tools such as `get_open_opportunities` may support verified backward-compatible upgrades.

In Azure, Microsoft Foundry receives the resolved tool schema. Cosmos DB retains the workflow checkpoint and a registry describes available contracts. API Management validates the selected contract and Entra ID scope before dispatching to an Azure Functions implementation. Service Bus can carry suspended work for later recovery, and Application Insights correlates the request with the policy and implementation evidence.

## Your decision

When can a workflow use an implementation other than the one originally deployed for its pinned tool contract?

1. Sketch the resolution point before tool planning or workflow resume. Decide when an exact contract, verified adapter, or compatible read manifest is eligible.
2. Implement `solve(case)` in `starter.py`. Model the gateway comparison immediately before invocation. Keep the checkpoint when a pin cannot be resolved.
3. Run `python lab.py check 16` from the kit root. Write one regression case for the opportunity identity mapping and one for stage semantics, approval, or reason preservation.

## Simulation contract

- `checkpoint` carries the workflow ID, tool, pinned semantic version, schema digest, side-effect class, and request evidence reference.
- A manifest describes a tool, exposed version and schema digest, endpoint, deployed implementation version, side-effect class, required scopes, compatibility evidence, availability, and deprecation date. `available` is the status calculated by the simulated registry. An approved adapter exposes the pinned legacy contract and has passed semantic compatibility checks. Read compatibility is scoped to explicit predecessor schema digests.
- `gateway` maps endpoints to observed implementation and schema digests. `effective_scopes` comes from the verified execution identity. They are authoritative inputs to the simulation.
- Return `decision` (`invoke`, `suspend`, or `reject`), `reason`, `endpoint` or `null`, `checkpoint_preserved`, and `audit`. Use the reason codes in `cases.json`. Audit includes the workflow, tool, pinned version and digest, request reference, policy version, and any selected version, digest, and implementation.

## Self-check

- A resumed mutation invokes an exact version and schema digest, either natively or through a verified legacy adapter. The workflow suspends when neither is available.
- A manifest with a different running implementation cannot invoke. A compatible manifest still requires the appropriate scope.
- An auditor can reconstruct the request, selected schema, gateway decision, and implementation for each attempt.

After your attempt, compare your design against the critique in [the reference solution](../../solutions/16-tool-contract-drift.py).

[Python starter](starter.py) · [Case fixtures](cases.json)
