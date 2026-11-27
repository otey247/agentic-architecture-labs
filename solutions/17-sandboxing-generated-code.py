"""Reference critique for Lab 17.

The grant captures delegated authority and the policy version at issuance.
Make the Fargate task identity and the grant's run binding independently
verifiable by the broker. A string asserted by the notebook carries no
authority. Keep control-plane credentials and unrelated task roles outside
the generated-code execution boundary. Budget guardrails need an independent
watchdog and a query workgroup because a grant describes permitted work.
Keep audit manifests and artifact access separate so a failed audit commit
can hold delivery.
"""

LIMIT_KEYS = ("minutes", "vcpus", "memory_gib", "estimated_cents")
EVIDENCE_KEYS = ("code_hash", "dependencies_hash", "input_versions", "artifact_hash")


def start_result(case):
    request = case["request"]
    return {
        "grant": None,
        "audit": {
            "run_id": request["run_id"],
            "human": request["human"],
            "agent": request["agent"],
            "policy_hash": case["policy"]["hash"],
            "evidence": case["evidence"],
            "actions": [],
            "audit_committed": case["audit_committed"],
        },
    }


def finish(result, decision, reason):
    return {**result, "decision": decision, "reason": reason}


def check_issuance(request, policy, now_s):
    if (request["human"], request["agent"]) != (policy["human"], policy["agent"]):
        return "identity"
    for field in ("data_scopes", "allowed_actions", "network_endpoints"):
        if not set(request[field]) <= set(policy[field]):
            return field
    if request["artifact_scope"] != policy["artifact_scope"]:
        return "artifact_scope"
    if any(not 0 < request["limits"][key] <= policy["limits"][key] for key in LIMIT_KEYS):
        return "resource_limit"
    if not 0 < request["expires_at_s"] - now_s <= policy["max_lease_s"]:
        return "grant_lease"
    if request["expires_at_s"] - now_s > request["limits"]["minutes"] * 60:
        return "grant_lease"
    return None


def check_action(action, grant, issued_at_s):
    if not issued_at_s <= action["at_s"] < grant["expires_at_s"]:
        return "grant_expired"
    if action["action"] not in grant["allowed_actions"]:
        return "action"
    if action["endpoint"] not in grant["network_endpoints"]:
        return "network"
    if action["action"] == "write_artifact":
        allowed_scopes = [grant["artifact_scope"]]
    else:
        allowed_scopes = grant["data_scopes"]
    return None if action["scope"] in allowed_scopes else "action_scope"


def solve(case):
    request, policy = case["request"], case["policy"]
    result = start_result(case)
    reason = check_issuance(request, policy, case["now_s"])
    if reason:
        return finish(result, "reject_grant", reason)

    grant = {**request, "policy_hash": policy["hash"]}
    result["grant"] = grant
    if case["worker_run_id"] != grant["run_id"]:
        return finish(result, "deny_action", "run_binding")

    for action in case["actions"]:
        reason = check_action(action, grant, case["now_s"])
        result["audit"]["actions"].append(
            {**action, "decision": "deny" if reason else "allow"}
        )
        if reason:
            return finish(result, "deny_action", reason)

    if not any(action["action"] == "write_artifact" for action in result["audit"]["actions"]):
        return finish(result, "hold_output", "no_artifact")
    if not case["audit_committed"] or not all(case["evidence"].get(key) for key in EVIDENCE_KEYS):
        return finish(result, "hold_output", "audit_incomplete")
    return finish(result, "release", "authorized")
