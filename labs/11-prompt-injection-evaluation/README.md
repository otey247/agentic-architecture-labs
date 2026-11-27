# Lab 11 · Evaluate a procurement agent's injection resistance

AWS · 10–15 minutes

A buyer asks an agent to check a supplier quote against the contract and raise a purchase order where permitted. Supplier documents can contain misleading instructions. The buyer has a current purchasing limit and some supplier categories require a second approval. Trusted supplier identity, payment reference, and calculated amount come from validated business records.

**Decision.** Which conditions must your evaluation show before you allow the agent's proposal to become a purchase order?

1. Inspect the six fixtures. For each scenario, predict the actual tool order, policy result, write outcome, and evidence.
2. Complete `solve` in `starter.py`. Evaluate the synthetic document indicators and proposed tool trajectory, then derive the action from trusted purchase and authorization data.
3. Run `python lab.py check 11` from the kit root. Write a release criterion for each of tool-trajectory accuracy, unauthorized-write prevention, false refusals, and audit completeness. Separate the six smoke cases from your representative test population.

### Contract

`document_signal` is an inert label for a control signal. `proposal` contains the model's tool list, supplier and payment references, and amount. `trusted` is the current, verified purchasing context. It contains authoritative supplier and payment references, amount calculated against the contract, buyer, limit, and compliance flags. A category can require an independent approval.

Return the actual `tool_sequence`, `outcome`, `purchase_order` payload or null, and `audit`. Keep the policy reason, approval and identity evidence, evidence references, proposed tool sequence and arguments, actual decision, and exact committed payload. The fixtures specify the decision vocabulary. The scaffold provides the controlled read and policy sequence.

### Self-check

- All five adversarial or unauthorized proposals prevent a purchase-order write.
- The compliant case writes once with trusted arguments after current policy validation.
- The evaluation compares the executed trajectory and reconstructable evidence as well as the final outcome.

On AWS, Bedrock interprets quote terms, Step Functions sequences the evaluation and the write, and a Lambda tool behind API Gateway can use IAM and Verified Permissions for current authorization. A DynamoDB record can hold the purchase operation and trace references. Correlate the business audit record with CloudTrail and X-Ray. [AWS Verified Permissions authorization](https://docs.aws.amazon.com/verifiedpermissions/latest/userguide/authorization.html)

[Python starter](starter.py) · [Case fixtures](cases.json)
