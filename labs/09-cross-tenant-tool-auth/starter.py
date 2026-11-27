"""Implement the authorization boundary before data reaches the model."""

TOOL_AUTH = {"trading": "delegated", "lending": "application", "risk": "delegated"}
POLICY_VERSION = "exposure-policy-v3"


def cache_key(case):
    """The authorization service supplies the identity and entitlement version."""
    identity = case["identity"]
    return {
        "human": identity["human"],
        "agent": identity["agent"],
        "entitlement_version": identity["entitlement_version"],
        "policy_version": POLICY_VERSION,
        "tool": case["tool"],
        "company": case["company"],
        "units": sorted(set(case["requested_units"])),
    }


def solve(case):
    identity = case["identity"]
    request_scope = set(case["requested_units"])
    effective_scope = sorted(request_scope & set(identity["allowed_units"]))
    audit = {
        **cache_key(case),
        "effective_units": effective_scope,
        "auth_mode": TOOL_AUTH.get(case["tool"], "unknown"),
    }
    # TODO: Authorize scope and operation, select a source, then validate its rows.
    return {
        "forwarded": False,
        "model_rows": [],
        "audit": {**audit, "reason": "todo", "source": "none", "cache_status": "unchecked"},
    }
