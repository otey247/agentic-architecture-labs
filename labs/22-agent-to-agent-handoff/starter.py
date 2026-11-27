"""Implement the contract and authority checks at the final ERP write gate."""

import hashlib
import json


def fingerprint(payload):
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def same_subject(request, handoff, version):
    return (
        handoff.get("version") == version
        and handoff.get("tenant") == request["tenant"]
        and handoff.get("request_id") == request["id"]
    )


def authorize_create(case):
    """Return (payload, evidence, reason).

    Rejections return None for payload. Use invalid_intake, invalid_country,
    screening_required, authoritative_company_required, or approval_required.
    Success returns the canonical payload and evidence, with reason authorized.

    Payload fields are tenant, supplier_name, country_iso3, and company_code.
    """
    # TODO: Validate the intake and screening contract, trusted field mappings,
    # and the exact procurement grant for the canonical create payload.
    return None, {}, "approval_required"


def solve(case):
    request = case["request"]
    operation_id = f"{request['tenant']}/{request['id']}"
    payload, evidence, reason = authorize_create(case)
    audit = {
        "request_id": request["id"],
        "actor": request["actor"],
        "agent": request["agent"],
        "evidence": evidence,
    }
    result = {
        "decision": "rejected",
        "reason": reason,
        "operation_id": operation_id,
        "vendor_id": None,
        "writes": 0,
        "audit": audit,
    }
    if payload is None:
        return result

    payload_hash = fingerprint(payload)
    audit["before_write"] = {
        "operation_id": operation_id,
        "payload": payload,
        "fingerprint": payload_hash,
    }
    existing = case["operations"].get(operation_id)
    if existing and existing["fingerprint"] != payload_hash:
        result["reason"] = "operation_payload_conflict"
        return result

    if existing:
        vendor_id = existing["vendor_id"]
        result.update(decision="replayed", reason="same_operation", vendor_id=vendor_id)
    else:
        vendor_id = "erp-" + request["id"]
        result.update(decision="created", reason="authorized", vendor_id=vendor_id, writes=1)
    audit["after_write"] = {"outcome": result["decision"], "vendor_id": vendor_id}
    return result
