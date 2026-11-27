"""Reference critique.

    Strong designs pin the contract version and preserve provenance across
    every transition. A common gap is checking that a payload looks valid
    while using a generic approval or screening flag to authorize the write.
    Bind the approval to the canonical payload and persist the operation key
    before calling the ERP. When the ERP result is ambiguous, recover by
    reconciling that key against authoritative records.
"""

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
    request = case["request"]
    intake = case["intake"]
    screening = case["screening"]
    approval = case["approval"]
    country_map = case["country_mapping"]
    lookup = case["erp_company_lookup"]
    evidence = {}

    if not (
        same_subject(request, intake, "intake.v1")
        and all(intake.get(key) for key in ("supplier_name", "legal_entity", "country_iso2", "source_ref"))
    ):
        return None, evidence, "invalid_intake"
    raw_country = intake["country_iso2"]
    country = country_map["values"].get(raw_country)
    if not country:
        return None, evidence, "invalid_country"
    evidence["country"] = {
        "raw": raw_country,
        "normalized": country,
        "source": intake["source_ref"],
        "mapping_version": country_map["version"],
    }
    if not (
        same_subject(request, screening, "screening.v2")
        and screening.get("result") == "passed"
        and screening.get("evidence_ref")
    ):
        return None, evidence, "screening_required"
    evidence["screening"] = {
        "raw": screening["result"],
        "status": "screening_clear",
        "mapping_version": screening["version"],
        "reference": screening["evidence_ref"],
    }
    if not (
        lookup
        and lookup.get("tenant") == request["tenant"]
        and lookup.get("legal_entity") == intake["legal_entity"]
        and lookup.get("company_code")
        and lookup.get("reference")
    ):
        return None, evidence, "authoritative_company_required"

    company_code = lookup["company_code"]
    evidence["company_code"] = {"value": company_code, "source": lookup["reference"]}
    payload = {
        "tenant": request["tenant"],
        "supplier_name": intake["supplier_name"],
        "country_iso3": country,
        "company_code": company_code,
    }
    if not (
        same_subject(request, approval, "procurement.v1")
        and approval.get("status") == "approved_to_create"
        and approval.get("grantee") == request["actor"]
        and approval.get("agent") == request["agent"]
        and "erp.vendor.create" in approval.get("scopes", [])
        and approval.get("payload_fingerprint") == fingerprint(payload)
        and approval.get("evidence_ref")
    ):
        return None, evidence, "approval_required"
    evidence["approval"] = approval["evidence_ref"]
    return payload, evidence, "authorized"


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
