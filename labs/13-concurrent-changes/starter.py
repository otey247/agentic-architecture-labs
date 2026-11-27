"""Implement the commit decision for one proposed data-product mutation."""


def affected_resources(proposal):
    return set(proposal["resources"]) | set(proposal["dependencies"])


def solve(case):
    proposal = case["proposal"]
    state = case["state"]
    audit = {
        "mutation_id": proposal["id"],
        "agent": proposal["agent"],
        "principal": proposal["principal"],
        "base_version": proposal["base_version"],
        "observed_version": state["version"],
        "policy_version": case["policy_version"],
    }
    # TODO: Resolve retries, authorize the resource scope, check conflicts, and
    # decide whether this proposal can commit against the version you observed.
    return {"decision": "unimplemented", "audit": audit}
