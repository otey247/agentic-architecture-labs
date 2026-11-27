"""Use the model to suggest a decision and require a deterministic release check.

A scoped, evidence-backed automatic approval meets the throughput goal. The
model's recommendation and gateway authorization by themselves leave a gap in
criteria validation. Treat ambiguous evidence as review and retain the cited
evidence snapshot and policy version alongside the exact approved payload.
Production also needs immutable audit persistence before the write, durable
idempotency, and correlated receipts for downstream reconciliation.
"""


def solve(case):
    actor = case["actor"]
    request = case["request"]
    audit = {
        "human_id": actor["human_id"],
        "agent_id": actor["agent_id"],
        "role": actor["role"],
        "request_id": request["id"],
        "model_version": case["model_version"],
        "prompt_version": case["prompt_version"],
    }
    tools = []
    result = {"decision": "deny", "tools": tools, "write": None, "audit": audit}
    if (
        actor["role"] != "pa_operator"
        or request["business_unit"] not in actor["business_units"]
        or request["member_id"] not in actor["members"]
    ):
        audit["reason"] = "outside_scope"
        return result

    tools.extend(["get_member_eligibility", "retrieve_policy", "evaluate_criteria"])
    policy = case["policy"]
    evidence = case["evidence"]
    proposal = case["proposal"]
    audit.update(policy_version=policy["version"], evidence_id=evidence["id"])
    result["decision"] = "review"

    if proposal["policy_version"] != policy["version"]:
        audit["reason"] = "stale_policy"
    elif evidence["request_id"] != request["id"] or proposal["evidence_id"] != evidence["id"]:
        audit["reason"] = "unbound_evidence"
    elif evidence["eligibility"] != "active" or not all(
        evidence["criteria"].get(criterion) == "met" for criterion in policy["criteria"]
    ):
        audit["reason"] = "criteria_unverified"
    elif case["evaluation"]["score"] < policy["min_eval_score"]:
        audit["reason"] = "evaluation_below_threshold"
    elif proposal["decision"] != "approve":
        audit["reason"] = "manual_decision"
    else:
        audit["reason"] = "release_approved"
        payload = {
            "request_id": request["id"],
            "decision": "approve",
            "policy_version": policy["version"],
            "evidence_id": evidence["id"],
        }
        audit["authorized_payload"] = payload
        tools.append("create_prior_auth_decision")
        result.update(decision="approve", write=payload)
    return result
