"""Reference critique for lab 15.

Strength. Keep the canonical workload ID through renames and proven redeployments.
Gap to check. A shared service account, name, label, or similarity score cannot
prove ownership or workload identity. Conflicts need a reviewable decision record.
Production improvement. Index stable resource aliases and authoritative lineage
across the registry before matching. Preserve inventory snapshots and use a
transactional uniqueness check when approving a new canonical identity.
"""


def solve(case):
    observation = case["observation"]
    suggestion = case["model_suggestion"]
    registry = case["registry"]
    audit = {
        "resource_id": observation["resource_id"],
        "observed_at": observation["observed_at"],
        "model_candidate_id": suggestion["candidate_id"],
        "semantic_score": suggestion["score"],
        "policy_version": case["policy_version"],
        "observation_ref": observation["evidence_ref"],
        "owner": observation["owner"],
        "owner_source": observation["owner_source"],
    }

    def result(decision, reason, registry_id=None):
        return {"decision": decision, "reason": reason, "registry_id": registry_id, "audit": audit}

    if not observation["verified"] or not observation["resource_id"]:
        return result("reject", "unverified_resource")
    age = case["now"] - observation["observed_at"]
    if age < 0 or age > case["max_age"]:
        return result("request_review", "stale_observation")
    if observation["owner_source"] != "ownership_directory" or not observation["owner"]:
        return result("request_review", "ownership_unverified")

    matches = []
    for record in registry:
        if observation["resource_id"] in record["resource_ids"]:
            matches.append((record, "exact_resource"))
        elif observation["lineage_verified"] and observation["lineage_id"] == record["lineage_id"]:
            if observation["lineage_id"]:
                matches.append((record, "verified_lineage"))

    if len(matches) > 1:
        return result("request_review", "multiple_authoritative_matches")
    if matches:
        record, basis = matches[0]
        audit["match_basis"] = basis
        audit["registry_evidence_ref"] = record["evidence_ref"]
        if observation["owner"] != record["owner"] or observation["environment"] != record["environment"]:
            return result("request_review", "ownership_or_environment_conflict", record["id"])
        return result("auto_link", basis, record["id"])
    if suggestion["candidate_id"] or observation["related_resource_ids"]:
        return result("request_review", "no_authoritative_link", suggestion["candidate_id"])
    return result("create_candidate", "verified_unregistered_resource")
