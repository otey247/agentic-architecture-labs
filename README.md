# Agentic Architecture Lab Kit

**Practice enterprise agent architecture in 22 labs that run on your laptop.**

Each 10–15 minute lab asks you to make one decision about an agentic workflow, implement it in a small Python starter, and check the resulting decisions and audit evidence. The scenarios cover Azure, AWS, and Google Cloud and are designed for engineers and architects practicing tool authorization, evaluation, and orchestration.

[Guided workshop](docs/workshop/index.md) · [Browse the labs](#lab-index) · [Report an issue](https://github.com/otey247/agentic-architecture-labs/issues)

## See it in action

Run the reference for Lab 01 to see how the checker reports both successful releases and cases that should be denied or held for review.

```text
$ python3 lab.py check 01 --reference

01-prior-authorization
  PASS clear-at-eval-floor
  PASS outside-business-unit
  PASS outside-member-scope
  PASS stale-coverage-policy
  PASS unverified-criterion
  PASS unbound-evidence
  PASS below-evaluation-floor

7/7 fixtures passed
```

## Key capabilities

- **Make a concrete architecture decision.** Choose where to enforce tool permissions, when to escalate, and what evidence should survive a retry or review.
- **Check behavior with synthetic cases.** Inspect one input, run its decision logic, and see the first difference between the actual and expected result.
- **Practice on your own or as a team.** Implement the starter or use the same fixtures for a tabletop review.
- **Compare your design after the attempt.** Read a critique and inspect the reference implementation for each lab.

## Quick start

Clone the kit, list the labs, and run the first reference check.

```bash
git clone https://github.com/otey247/agentic-architecture-labs.git
cd agentic-architecture-labs
python3 lab.py list
python3 lab.py check 01 --reference
```

The check ends with `7/7 fixtures passed`. If your Python 3.10 or later interpreter is named `python`, use that command in place of `python3`.

1. Open [Lab 01](labs/01-prior-authorization/README.md) or choose any lab from the index.
2. Use `python3 lab.py cases 01` to list case IDs and `python3 lab.py case 01 clear-at-eval-floor` to inspect one input. Implement `solve(case)` in the [starter](labs/01-prior-authorization/starter.py).
3. Run `python3 lab.py check 01` to check your implementation. Use `python3 lab.py run 01 clear-at-eval-floor` to inspect its full output.
4. Run `python3 lab.py review 01` after your attempt to read the critique.

## Prerequisites and compatibility

| Requirement | Configuration |
| --- | --- |
| Runtime | Python 3.10 or later |
| Dependencies | Python standard library |
| Setup | Git to clone the repository |
| Verification environment | Linux with Python 3.12 |

## Architecture

```mermaid
flowchart LR
    Learner["Learner"] --> CLI["lab.py CLI"]
    Fixtures["Lab case inputs and expected results"] --> CLI
    CLI --> Solver["Learner starter or reference solve(case)"]
    Solver --> Result["Decision and audit evidence"]
    Result --> Checker["Fixture comparison"]
    CLI --> Checker
    Checker --> Output["Per-case result and first difference"]
```

Each lab directory contains a brief, a starter, and JSON fixtures. The [CLI](lab.py) passes fixture inputs to the selected solver and compares its output with the expected fields, including list order and length. The [reference implementations](solutions/) contain executable solutions and critiques.

## Development and testing

```bash
python3 -m unittest -v test_lab
python3 lab.py check all --reference
```

This runs the 152 reference fixtures, including scope violations, expired permissions, ambiguous writes, stale evidence, and unsafe fallbacks. A starter is intentionally incomplete before you work on a lab. Passing the examples validates the simulated outcomes in those fixtures. The design questions also ask you to explain responsibilities and production trade-offs.

Build and preview the workshop site from a Python virtual environment.

```bash
python3 -m pip install -r requirements-docs.txt
python3 -m mkdocs build --strict
python3 -m mkdocs serve
```

The lab library is generated from the existing briefs and fixtures. Edit those source files to update a lab page. [Workshop overview](docs/index.md)

## Configuration and security

The CLI runs locally with synthetic identities, policies, requests, and audit records. The runner executes the selected starter or reference file inside the CLI process. Python logic and fixture data simulate cloud services, authorization checks, model outputs, and side effects.

## Documentation and support

- Start with [Goal 0 setup](docs/start.md) and follow the 45–60 minute [guided workshop](docs/workshop/index.md).
- Run `python3 lab.py --help` for the CLI commands.
- Follow the lab briefs for scenario constraints, output contracts, and self-check questions.
- For problems with a lab, include the lab number, fixture ID, and command output when filing a report. [Issue tracker](https://github.com/otey247/agentic-architecture-labs/issues)

### Lab index

| Lab | Cloud | Decision to practice |
| --- | --- | --- |
| [01](labs/01-prior-authorization/README.md) | Azure | Gate a prior authorization decision before it enters the system of record |
| [02](labs/02-manufacturing-tool-sequence/README.md) | Azure | Sequence diagnostic tools and bound a simulated manufacturing change |
| [03](labs/03-vendor-counteroffer/README.md) | Azure | Enforce delegated authority on vendor counteroffers |
| [04](labs/04-production-remediation/README.md) | Azure | Constrain incident remediation to approved production runbooks |
| [05](labs/05-identity-containment/README.md) | Azure | Use evidence and policy to select an identity containment action |
| [06](labs/06-pipeline-tool-gateway/README.md) | Azure | Enforce claims-pipeline authorization at the tool boundary |
| [07](labs/07-entitlement-resolution/README.md) | Azure | Derive temporary incident access from approved role and scope rules |
| [08](labs/08-evidence-freshness/README.md) | Azure | Detect superseded inspection evidence in an underwriting workflow |
| [09](labs/09-cross-tenant-tool-auth/README.md) | Azure | Enforce user scope before a tool returns business-unit data |
| [10](labs/10-partial-failure-recovery/README.md) | Azure | Recover after an ambiguous billing write without duplicating it |
| [11](labs/11-prompt-injection-evaluation/README.md) | AWS | Evaluate procurement tool policies against untrusted document content |
| [12](labs/12-model-release-gate/README.md) | Google Cloud | Decide whether evidence supports advancing a model rollout |
| [13](labs/13-concurrent-changes/README.md) | Azure | Protect a production configuration from conflicting agent changes |
| [14](labs/14-bounded-delegation/README.md) | AWS | Enforce shared budgets on recursive delegation |
| [15](labs/15-registry-reconciliation/README.md) | Google Cloud | Reconcile discovered workloads with a governance registry |
| [16](labs/16-tool-contract-drift/README.md) | Azure | Detect changes in a tool contract and control adoption |
| [17](labs/17-sandboxing-generated-code/README.md) | AWS | Authorize an isolated execution environment for generated analytics code |
| [18](labs/18-publishing-trusted-metric/README.md) | Google Cloud | Gate publication of a reconciled business metric |
| [19](labs/19-reconstructing-agent-failure/README.md) | Azure | Reconstruct the cause of a duplicate adjustment from workflow evidence |
| [20](labs/20-dynamic-model-routing/README.md) | AWS | Apply data and capability constraints before ranking model routes |
| [21](labs/21-agent-quarantine/README.md) | Google Cloud | Quarantine an agent and govern its return to service |
| [22](labs/22-agent-to-agent-handoff/README.md) | Azure | Validate the meaning and authority of an agent handoff before a write |

## Contributing

When proposing a lab change, update its brief, starter, fixtures, and reference implementation together. Run the reference checks and include the results with the change.

## License

Usage terms are unspecified in this repository.
