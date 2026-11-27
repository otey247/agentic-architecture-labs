# Lab 08 · Validate evidence before an underwriting decision

**Azure · 10–15 minutes**

An Inspection Agent, Risk Agent, and Renewal Agent assess a commercial property renewal. The Inspection Agent reads report version 7 and finds no serious defects. Ten minutes later, an inspector uploads version 8 with a critical fire-suppression deficiency. The Renewal Agent still has the earlier report. Underwriters can access only assigned portfolios, and recommendations should complete within 15 seconds under normal conditions.

**Decision.** Where should the workflow enforce freshness across the three agents?

## Exercise

1. **2 min.** Inspect the fresh-cache and revised-inspection cases. Estimate when agent-level cache checks, a shared evidence service, or a pinned snapshot could see the revision.
2. **7 min.** Implement the final validation policy in `starter.py`. Use current version metadata and model a bounded refresh of only the evidence that needs one.
3. **3 min.** Run `python lab.py check 08` from the kit root. Compare the evidence trail in the fresh, refreshed, and blocked cases.
4. **2 min.** Write a short decision about where freshness and portfolio access are enforced. Explain how you would prevent a change between final validation and publishing a recommendation.

## Policy and contract

- Use the live `allowed_portfolios` and verify all supplied evidence belongs to `portfolio_id`. Return `deny` with `portfolio_forbidden` before exposing any evidence metadata when scope fails.
- For each required kind from `TTL_MS`, `current` contains the latest authorized record and mock refresh cost. A missing current record triggers `review` with `evidence_conflict`. Use the same outcome when a cached record claims the current version but its ID or finding differs.
- Reuse a cached record if its version matches `current` and its `age_ms` is within the kind's TTL, including the boundary. All ages are measured at the final validation point for this fixture. If a record is absent, older, or expired, plan a refresh. A cached version ahead of current is a conflict. A refresh must supply a current record within TTL, otherwise return `review` with `evidence_conflict`.
- Add the required `refresh_ms` costs to `elapsed_ms`. If projected elapsed time exceeds 15,000 ms, return `review` with `deadline_exceeded`. On any of these early exits, `versions` is empty and `refreshes` is empty. No refresh is issued until the complete plan passes.
- Once validated, return `review` with `risk_found` if any current finding is `critical`. Otherwise return `recommend_renewal` with `evidence_valid`. Include exact evidence IDs and versions by kind. `refreshes` lists refreshed kinds in the order defined by `TTL_MS`. The starter holds the audit shape.

## Azure mapping

The agents use Microsoft Agent Framework with Microsoft Foundry and Azure OpenAI. Route scoped reads through API Management and Microsoft Entra. A shared Azure Functions evidence service can record exact source versions and reads in Cosmos DB. Keep the workflow's decision record linked to Application Insights spans. Where the publication store supports a conditional write, validate the version binding there and handle conflicts explicitly.

## Self-check

- Can the older report support a final recommendation after a critical revision arrives?
- Which lookup can you reuse, and what evidence must still be checked?
- Can a cached portfolio result survive a change in the underwriter's entitlements?

[Python starter](starter.py) · [Case fixtures](cases.json)
