# Lab 07 · Resolve a production access proposal

**Azure · 10–15 minutes**

A delivery lead requests two weeks of Orion production support access for Priya. The agent reads an incident ticket, directory profile, current peer assignments, and the project access policy. One peer has excessive privileges. The policy limits which job functions qualify for roles, scopes, durations, and assignment types.

**Decision.** Which fields should the model propose, and which fields should an entitlement service resolve from trusted policy?

## Exercise

1. **2 min.** Identify the authorization facts in the ticket, role catalog, and current grant. Circle fields that are influenced by peer access.
2. **7 min.** Complete `solve` in `starter.py`. Turn an accepted request into the exact synthetic assignment payload using the supplied policy catalog.
3. **3 min.** Run `python lab.py check 07` from the kit root. Check the difference between the eligible support role and the direct log-reading role.
4. **2 min.** Write a short decision explaining how role, scope, assignment type, and duration become authoritative and how a reviewer can reconstruct the result.

## Policy and contract

Apply the checks in this order.

1. Reject `invalid_request` unless the ticket is approved and still open, the proposed `subject_id` and exact `scope` match its fields, and `requested_days` is a positive integer.
2. Look up `proposal.function` in `catalog.entries`. Ensure the function is listed in `ticket.functions`. If either check fails, use `function_not_allowed`. The catalog provides `role`, `assignment_type`, `max_days`, and `conflicts`. Treat the model's `suggested_role`, `suggested_assignment_type`, and the peers' assignments as advisory context.
3. Check that the current `grant` names the requester, covers the exact scope and assignment type, and satisfies `starts_at_day <= now_day < expires_at_day`. Use `grant_missing_or_expired` on failure.
4. Require `evaluation.passed` for the proposal described in the fixture. Use `evaluation_failed` on failure. If any `subject_roles` intersects the role rule's `conflicts`, use `separation_of_duties`.
5. Require a `prewrite_audit_id`. If absent, use `audit_unavailable`. Otherwise calculate `duration_days` as the minimum of the request, catalog maximum, and days remaining on the ticket. Return `allow` with `policy_satisfied` and an `assignment` containing `tool`, `subject_id`, `scope`, `role`, `assignment_type`, and `duration_days`. Map `eligible` to `create_pim_eligible_assignment` and `direct` to `create_rbac_assignment`.

The starter's `outcome` holds the output shape. Use `deny` and null `assignment` on failure. The synthetic assignment payload is the change you would send. A live response would contribute the assignment identifier and receipt to the corresponding audit record.

## Azure mapping

Microsoft Foundry and Azure OpenAI infer job function. A policy service behind API Management authorizes changes using Microsoft Entra, PIM, and an approved role catalog. Azure Resource Graph can support discovery, with the execution gateway checking authoritative access state. The simulated `direct` tool represents a time-bound active assignment backed by a scheduling or expiry mechanism. Preserve the approval, execution receipt, and model versions alongside Application Insights correlation IDs in the audit store.

## Self-check

- Does the result change when the only difference is a peer's excessive access?
- Can the role type or scope change after the grant check?
- Who owns the catalog and tests prohibited role combinations?

[Python starter](starter.py) · [Case fixtures](cases.json)
