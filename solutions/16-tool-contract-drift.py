"""Reference critique for lab 16.

Strength. Pin the contract before planning and recheck it when a workflow resumes.
Gap to check. Syntactic coercion cannot prove that opportunity IDs and business
stages have the same meaning. Keep the checkpoint intact on an unsupported pin.
Production improvement. Expose a reviewed adapter as the pinned legacy contract.
Require request/response, stage-mapping, scope, and resume tests before release.
Verify manifest integrity and implementation identity at the execution boundary.
"""


def solve(case):
    checkpoint = case["checkpoint"]
    tool = checkpoint["tool"]
    version = checkpoint["version"]
    schema_hash = checkpoint["schema_hash"]
    effect = checkpoint["effect"]
    audit = {
        "workflow_id": checkpoint["workflow_id"],
        "tool": tool,
        "pinned_version": version,
        "pinned_hash": schema_hash,
        "policy_version": case["policy_version"],
        "request_ref": checkpoint["request_ref"],
    }

    def result(decision, reason, manifest=None):
        return {
            "decision": decision,
            "reason": reason,
            "endpoint": manifest["endpoint"] if manifest else None,
            "checkpoint_preserved": True,
            "audit": audit,
        }

    manifests = [m for m in case["manifests"] if m["tool"] == tool and m["available"]]
    exact = [m for m in manifests if m["version"] == version and m["kind"] == "native"]
    adapters = [
        m for m in manifests
        if m["version"] == version and m["kind"] == "adapter" and m["compatibility_verified"]
    ]
    compatible_reads = [
        m for m in manifests
        if effect == "read" and m["kind"] == "native" and m["compatibility_verified"]
        and schema_hash in m["compatible_read_hashes"]
    ]
    candidates = exact or adapters or compatible_reads
    if not candidates:
        return result("suspend", "unsupported_pin")
    if len(candidates) != 1:
        return result("reject", "ambiguous_manifest")

    selected = candidates[0]
    audit["resolved_version"] = selected["version"]
    audit["resolved_hash"] = selected["schema_hash"]
    audit["implementation"] = selected["implementation"]
    observation = case["gateway"].get(selected["endpoint"])
    expected = {key: selected[key] for key in ("schema_hash", "implementation")}
    if observation != expected or selected["effect"] != effect:
        return result("reject", "deployment_mismatch")
    if (exact or adapters) and selected["schema_hash"] != schema_hash:
        return result("reject", "pinned_hash_mismatch")
    if not set(selected["scopes"]) <= set(case["effective_scopes"]):
        return result("reject", "scope_denied")

    reason = "exact_pin" if exact else "approved_adapter" if adapters else "compatible_read"
    return result("invoke", reason, selected)
