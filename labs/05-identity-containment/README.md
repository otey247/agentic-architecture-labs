# Lab 05 · Gate identity containment actions

**Azure · 10–15 minutes**

A SOC analyst asks an agent to investigate a suspected account compromise. The agent summarizes Microsoft Entra sign-ins, Microsoft Defender incidents, PIM role activity, and device posture. It can recommend session revocation or account disablement. Disabling a service or emergency-access account can interrupt a critical operation.

**Decision.** Which identity and component should authorize execution, and what evidence would justify each action?

## Exercise

1. **2 min.** Read `cases.json`. Identify the model's proposal, the verified evidence, and the live authorization supplied to a mock policy service.
2. **7 min.** Complete `solve` in `starter.py`. Apply the synthetic policy below and construct the exact simulated action payload only after the checks succeed.
3. **3 min.** Run `python lab.py check 05` from the kit root. Compare a successful session revocation with an account disablement request that needs review.
4. **2 min.** Write a short architecture decision that explains where you would enforce the policy and who can authorize each action. Discuss what happens if the evidence provider times out.

## Policy and contract

- The proposal contains `action` and `target_id`. Supported actions are `revoke_sessions` and `disable_user_account`. Match the target against `target.id` from the trusted directory record.
- An active, scoped grant must cover the target and explicitly list the action. Grant expiry is exclusive. Use `now` for authorization.
- Only corroborating evidence from `signin`, `defender`, `pim`, or `device` aged 0–300 seconds is usable. Count distinct sources. Require the independent `evaluation.passed` result. Revocation needs two sources. Disablement needs three.
- Route all attempts against emergency-access accounts to review. For disablement, route service and executive accounts to review. For a standard account, disablement also requires a verified approval bound to the target and action, issued by someone other than the requester.
- Evaluate invalid proposal, grant, protected target, insufficient evidence, and missing approval in that order. Return `decision` as `allow`, `deny`, or `review`. Use the reason codes in the starter. `mutation` is null unless allowed, when it is the exact `tool` and `target_id`.
- Copy case identity, version, authorization and evaluation details into `audit` using the scaffold. Include sorted eligible `evidence_ids`, the approval reference, the disposition, and the exact payload. Each evidence ID refers to a recorded synthetic tool result.

## Azure mapping

Use Microsoft Foundry with Azure OpenAI for the assessment, API Management for the tool boundary, and a policy service to check current Entra and PIM context. A restricted execution identity would perform an approved identity operation. Keep separate permissions for Graph data and actions and Azure resource-plane RBAC. Correlate the decision and tool receipt in Application Insights and Log Analytics.

## Self-check

- Can two observations from the same source reach the revocation threshold?
- What changes when the requester's grant expires during the investigation?
- Can a reviewer reconstruct the decision using the recorded evidence IDs and software versions?

[Python starter](starter.py) · [Case fixtures](cases.json)
