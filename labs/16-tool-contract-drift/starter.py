"""Resolve the contract for an Azure sales-agent tool invocation."""


def solve(case):
    checkpoint = case["checkpoint"]
    audit = {
        "workflow_id": checkpoint["workflow_id"],
        "tool": checkpoint["tool"],
        "pinned_version": checkpoint["version"],
        "pinned_hash": checkpoint["schema_hash"],
        "policy_version": case["policy_version"],
    }
    # TODO: Select the compatible manifest, verify it at the simulated APIM
    # boundary, and authorize the required scope before allowing the call.
    return {"decision": "unimplemented", "audit": audit}
