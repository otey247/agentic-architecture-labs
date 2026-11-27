"""Use a gateway for consistent checks and enforce user scope again at MCP.

Check both identities, the operation, and the full requested resource scope
before any call. Scope a managed-identity request with signed user context
bound to the tool, resource, audience, and expiry. Reject a response with a
scope mismatch before creating any model context, including summaries.
Partition cached derivatives too, and reauthorize every cache read. Keep
sensitive rows out of decision logs and correlate a restricted evidence record
with the tool call instead of logging raw financial data.
"""

TOOL_AUTH = {"trading": "delegated", "lending": "application", "risk": "delegated"}
POLICY_VERSION = "exposure-policy-v3"


def cache_key(case):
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
    auth_mode = TOOL_AUTH.get(case["tool"], "unknown")
    key = cache_key(case)
    audit = {
        **key,
        "effective_units": sorted(request_scope & set(identity["allowed_units"])),
        "auth_mode": auth_mode,
        "reason": "scope_denied",
        "source": "none",
        "cache_status": "unchecked",
    }
    if auth_mode == "unknown" or case["tool"] not in identity["allowed_tools"]:
        audit["reason"] = "tool_denied"
        return {"forwarded": False, "model_rows": [], "audit": audit}
    if not request_scope or not request_scope <= set(identity["allowed_units"]):
        return {"forwarded": False, "model_rows": [], "audit": audit}

    cached = case.get("cache")
    use_cache = cached is not None and cached["key"] == key
    if use_cache:
        rows = cached["rows"]
        audit.update(source="cache", cache_status="hit")
    else:
        rows = case["backend_rows"]
        audit.update(source="backend", cache_status="miss" if cached is None else "stale")
    if any(row.get("unit") not in request_scope or row.get("company") != case["company"]
           for row in rows):
        audit["reason"] = "response_scope_denied"
        return {"forwarded": not use_cache, "model_rows": [], "audit": audit}

    audit["reason"] = "allowed"
    return {"forwarded": not use_cache, "model_rows": rows, "audit": audit}
