# Lab 22 · Verify an agent-to-agent handoff

**Azure · 10–15 minutes · Semantic contracts and write authorization**

A supplier intake agent emits two-letter country codes. The ERP expects three-letter codes. A screening agent returns `passed`, which means its checks are clear. Procurement grants creation authority separately. The intake model has also started filling missing ERP company codes with plausible guesses.

## Your decision

Choose the evidence the final gate must require before authorizing `create_vendor`.

1. Inspect the three versioned handoff contracts and the input cases. Implement `authorize_create` in `starter.py`. Require the correct subject and contract version at each handoff. Resolve the country and company codes from the supplied reference data.
2. Require a procurement approval bound to the user, agent, and exact canonical create payload plus an effective `erp.vendor.create` grant. Capture the raw value, normalized value, rule version and source for the country transformation. Keep authoritative lookup references and the separate screening and approval references.
3. Run `python lab.py check 22` from the kit root. Verify an exact retry returns the original vendor ID and a conflicting payload reusing the same operation ID creates zero additional records.

## Contract

| Handoff | Accepted fields and meaning | Authority |
| --- | --- | --- |
| `intake.v1` | Supplier name, legal entity, and two-letter country on the same tenant and request. | Intake provides a sourced proposal. |
| `screening.v2` | `passed` maps to `screening_clear` for the same tenant and request. | Screening confirms completed compliance checks. |
| `procurement.v1` | `approved_to_create`, evidence, grantee, agent, delegated write scope, and canonical payload fingerprint for the same tenant and request. | An authenticated procurement approval authorizes the exact write. |

The fixture's trusted country map supplies the three-letter code and mapping version. Its trusted ERP lookup supplies the company code for the legal entity and tenant. The audit records the user, agent, approved canonical payload, field provenance, and resulting record ID. `solve(case)` returns `decision` (`created`, `replayed`, or `rejected`), `reason`, `operation_id`, `vendor_id`, `writes`, and `audit`. The simulation models a durable lookup keyed by tenant and intake request.

In Azure, use Foundry and Agent Framework for intake and screening. Carry contract and subject IDs through Service Bus. Validate them in Azure Functions behind API Management with Entra-backed grants. Store the operation state and pre-write evidence in Cosmos DB and correlate the outcome in Application Insights. The real ERP adapter also needs an idempotent create keyed by the operation ID, or authoritative reconciliation before retrying an ambiguous result.

## Self-check

- Can a screening result grant creation authority?
- Can a model suggestion satisfy the company code lookup?
- Can you trace the canonical write fields to the original values, mappings, and authorized sources?
- Can the same logical operation issue a second write after a replay or payload change?

[Python starter](starter.py) · [Case fixtures](cases.json)
