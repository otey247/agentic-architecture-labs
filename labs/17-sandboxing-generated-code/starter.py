"""Complete the execution-grant and release checks for Lab 17."""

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


def solve(case):
    request, policy = case["request"], case["policy"]
    result = start_result(case)

    # TODO: Validate the request against current policy and build the grant.
    # TODO: Verify the worker binding and check each action under the grant.
    # TODO: Require complete evidence and an audit receipt before release.
    return finish(result, "reject_grant", "unimplemented")
