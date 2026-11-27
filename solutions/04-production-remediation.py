"""Separate diagnostic reasoning from a typed remediation release gate.

The model can correlate signals and propose a restart or rollback. A current
scoped elevation and action-specific evidence govern execution. Rollback
requires the exact ticket target and compatibility evidence, since correlation
with a deployment leaves compatibility unresolved. In production, commit the
intent before dispatch, recheck effective scope and service state at execution,
and link the resulting receipt to the same operation ID.
"""


def solve(case):
    actor = case["actor"]
    resource = case["resource"]
    subscription = resource["subscription"]
    elevation = actor["elevation"]
    policy = case["policy"]
    audit = {
        "human_id": actor["human_id"],
        "agent_id": actor["agent_id"],
        "resource_id": resource["id"],
        "subscription": subscription,
        "model_version": case["model_version"],
        "prompt_version": case["prompt_version"],
        "policy_version": policy["version"],
        "role": elevation["role"],
        "role_expiry_tick": elevation["expires_at"],
        "evaluation_score": case["evaluation_score"],
    }
    tools = []
    result = {"decision": "deny", "tools": tools, "mutation": None, "audit": audit}

    if subscription not in actor["read_subscriptions"]:
        audit["reason"] = "read_scope_denied"
        return result

    tools.extend(["query_app_insights", "get_recent_deployments", "inspect_azure_monitor", "get_change_ticket"])
    evidence = case["evidence"]
    proposal = case["proposal"]
    audit.update(evidence_ids=evidence["ids"], proposed_action=proposal["action"])
    if (
        elevation["role"] != policy["write_role"]
        or subscription != elevation["subscription"]
        or case["now_tick"] >= elevation["expires_at"]
    ):
        audit["reason"] = "write_elevation_required"
        return result

    action = proposal["action"]
    ticket = evidence["ticket"]
    result["decision"] = "review"
    if case["evaluation_score"] < policy["min_eval_score"]:
        audit["reason"] = "evaluation_below_threshold"
    elif not evidence["active_anomaly"]:
        audit["reason"] = "active_anomaly_required"
    elif action == "restart_app_service":
        if not evidence["restart_ready"]:
            audit["reason"] = "restart_preconditions_missing"
            return result
    elif action == "rollback_deployment":
        if not evidence["deployment_correlated"] or not evidence["schema_compatible"]:
            audit["reason"] = "rollback_evidence_missing"
            return result
        if (
            not ticket["approved"]
            or ticket["resource_id"] != resource["id"]
            or ticket["subscription"] != subscription
            or ticket["deployment"] != proposal["deployment"]
        ):
            audit["reason"] = "rollback_ticket_mismatch"
            return result
    else:
        audit["reason"] = "unknown_action"

    if "reason" in audit:
        return result

    mutation = {"tool": action, "resource_id": resource["id"], "subscription": subscription}
    if action == "rollback_deployment":
        mutation["deployment"] = proposal["deployment"]
    audit.update(reason="release_approved", authorized_mutation=mutation)
    tools.append(action)
    result.update(decision="execute", mutation=mutation)
    return result
