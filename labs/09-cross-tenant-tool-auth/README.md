# Lab 09 · Authorize cross-tenant MCP calls

Azure · 10–15 minutes

An investment analyst asks for one Acme exposure report covering trading, lending, and counterparty risk. The firm has 12 independently governed business units. The analyst can see two. Trading and Risk MCP use delegated user tokens. Lending MCP uses a managed identity with access to all 12 units. The model proposes the tool and query scope, and the workflow can reuse cached results.

**Decision.** Where do you enforce the analyst's effective access for all three tools, including the return path into model context?

1. Sketch how authorization and scope move from the caller to each MCP backend. Keep user entitlements and approved agent tools separate.
2. Complete `solve` in `starter.py`. Decide whether to deny the call, invoke the backend, or reuse a cache entry. Validate every returned row before releasing any rows to the model.
3. Run `python lab.py check 09` from the kit root. Use the fixtures to explain how an unauthorized request, an overbroad response, and a stale cache entry differ in your audit trail.

### Contract

The trusted `identity` contains a human, agent, allowed business units, approved tools, and current entitlement version. The model proposes `tool`, `company`, and `requested_units`. `backend_rows` is the synthetic tool response if a call proceeds. A cache entry contains `key` and `rows`. Use the supplied `cache_key` to partition cached results by the complete authorization context and query.

Return `forwarded`, `model_rows`, and `audit`. In the audit record include the outcome, effective units, requested company and units, human and agent identities, entitlement and policy versions, auth mode, `source` (`none`, `backend`, or `cache`), and `cache_status`. The fixtures specify the decision vocabulary.

### Self-check

- An authenticated analyst with valid multi-unit access can obtain a combined report.
- Scope and operation are enforced before a backend call. Out-of-scope rows are blocked before entering model context or a summary.
- Cache reuse depends on current entitlements, both identities, and the same query scope.

In Azure, map token validation to API Management and Entra ID. An Azure Functions authorization layer can resolve business-unit entitlements, enforce the selected tool mode, and validate responses. For delegated calls, propagate a delegated user token with the correct audience. For the lending service, use a scoped, verified request with its managed identity and enforce the scope in the service. Send policy and tool correlation records to Application Insights. [Microsoft Learn API Management token validation](https://learn.microsoft.com/azure/api-management/validate-azure-ad-token-policy)

[Python starter](starter.py) · [Case fixtures](cases.json)
