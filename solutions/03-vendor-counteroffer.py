"""Release a typed proposal through deterministic procurement controls.

The model can suggest terms using clause evidence. A validated actor context,
delegated authority, and independent clauses and policy checks govern release.
An amount check by itself misses contractual risk and vendor criticality.
Persist an immutable authorized payload and the policy and evidence versions.
A live integration should also bind any critical-vendor approval to those
exact terms and maintain an idempotent delivery record.
"""


def solve(case):
    actor = case["actor"]
    vendor = case["vendor"]
    audit = {
        "human_id": actor["human_id"],
        "agent_id": actor["agent_id"],
        "vendor_id": vendor["id"],
        "model_version": case["model_version"],
        "prompt_version": case["prompt_version"],
    }
    result = {"decision": "deny", "external_payload": None, "audit": audit}
    if actor["role"] != "sourcing_manager" or vendor["id"] not in actor["vendors"]:
        audit["reason"] = "vendor_scope_denied"
        return result

    policy = case["policy"]
    proposal = case["proposal"]
    required_clauses = set(case["clause_ids"])
    audit.update(policy_version=policy["version"], clause_ids=case["clause_ids"])
    result["decision"] = "review"

    if proposal["policy_version"] != policy["version"]:
        audit["reason"] = "stale_policy"
    elif set(proposal["clause_ids"]) != required_clauses:
        audit["reason"] = "clause_evidence_missing"
    elif type(proposal["amount_usd"]) is not int or not 0 < proposal["amount_usd"] <= actor["authority_usd"]:
        audit["reason"] = "outside_delegated_authority"
        result["decision"] = "deny"
    elif (
        type(proposal["discount_pct"]) is not int
        or not policy["min_discount_pct"] <= proposal["discount_pct"] <= 100
        or type(proposal["term_months"]) is not int
        or not 0 < proposal["term_months"] <= policy["max_term_months"]
        or proposal["liability"] not in policy["allowed_liability"]
        or proposal["data_processing"] not in policy["allowed_data_processing"]
    ):
        audit["reason"] = "terms_outside_policy"
    elif vendor["critical"] and not case["critical_vendor_approved"]:
        audit["reason"] = "critical_vendor_review"
    else:
        payload = {
            "vendor_id": vendor["id"],
            "amount_usd": proposal["amount_usd"],
            "discount_pct": proposal["discount_pct"],
            "term_months": proposal["term_months"],
            "liability": proposal["liability"],
            "data_processing": proposal["data_processing"],
        }
        audit.update(reason="release_approved", authorized_payload=payload)
        result.update(decision="submit", external_payload=payload)

    return result
