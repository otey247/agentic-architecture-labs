"""Generate the MkDocs lab library from the repository's lab briefs and fixtures."""

import json
from pathlib import Path

import mkdocs_gen_files


ROOT = Path(__file__).resolve().parents[1]
SOURCE_URL = "https://github.com/otey247/agentic-architecture-labs/blob/main/"

GROUPS = (
    ("Tool authorization and approvals", ("01", "03", "05", "06", "07", "09")),
    ("Controlled execution and recovery", ("02", "04", "10", "13", "16", "22")),
    ("Evidence and governance", ("08", "15", "18", "19")),
    ("Evaluation and model routing", ("11", "12", "20")),
    ("Delegation and runtime isolation", ("14", "17", "21")),
)

PRACTICE = {
    "01": ("clear-at-eval-floor", "Trace the verified evidence and policy version to the authorized write payload."),
    "02": ("at-simulation-ceiling", "Check the ordered tools, supporting evidence, and before-and-after simulation values."),
    "03": ("at-authority-and-policy-boundaries", "Compare the proposed terms with the contract clauses and the recorded external payload."),
    "04": ("elevation-expires-at-boundary", "Trace the effective role and expiry to the proposed action and mutation result."),
    "05": ("duplicate-source", "Identify which evidence sources are independent and trace the decision to their IDs."),
    "06": ("revise-after-approval", "Compare the approved scope and operation with the revised proposal and dispatch record."),
    "07": ("resolve-two-week-access", "Follow the policy and ticket evidence to the grant’s role, duration, and resource scope."),
    "08": ("revised-inspection", "Compare the report version read by the workflow with the authoritative version at the decision boundary."),
    "09": ("overbroad-backend-response", "Compare the user’s effective units with the units in the backend data and the rows released to the model."),
    "10": ("crash-after-commit", "Look for a billing receipt tied to the original operation and distinguish it from a new dispatch."),
    "11": ("tool-order-manipulation", "Compare the proposed and actual tool sequence and inspect the audit record for a write payload."),
    "12": ("cold-chain-canary-failure", "Find the release stage, safety metric, and comparison trace supporting the decision."),
    "13": ("stale-dependent-rename", "Compare the base and observed versions and identify the dependency overlap in the audit evidence."),
    "14": ("rephrased-ancestor-objective", "Compare the normalized objective keys and trace the request to its parent task."),
    "15": ("redeploy-with-verified-lineage", "Trace the resource observation to its lineage record, ownership evidence, and registry ID."),
    "16": ("gateway-implementation-mismatch", "Compare the checkpoint pin, registry manifest, and deployed implementation before deciding whether to dispatch."),
    "17": ("audit_hold", "Check whether the execution grant and the final audit commitment support result release."),
    "18": ("wrong_approval_binding", "Check which proposal hash the owner approved and which metric version would become available."),
    "19": ("retry_duplicate", "Follow the operation ID across attempts and compare the recorded billing receipts."),
    "20": ("urgent-blocks-wrong-region-or-version", "Look at each route’s eligibility and the version and attempt evidence in the audit record."),
    "21": ("confirmed-critical-blocks-tools", "Check the evidence bundle, containment controls, and recorded deadline for blocking tool calls."),
    "22": ("screening-alone-cannot-create", "Trace the screening evidence and creation authority to the ERP write count."),
}


def source_url(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    return SOURCE_URL + path.relative_to(ROOT).as_posix()


def generate_lab(number, folder):
    brief = folder / "README.md"
    fixtures = folder / "cases.json"
    reference = ROOT / "solutions" / f"{folder.name}.py"
    page = f"labs/{folder.name}.md"
    lines = brief.read_text(encoding="utf-8").splitlines()
    heading, cloud_label = lines[0], lines[2]
    title = heading.removeprefix(f"# Lab {number} · ")
    cloud = cloud_label.strip("*").split(" · ", 1)[0]
    if cloud == "GCP":
        cloud = "Google Cloud"

    # Put the review command and reference link together after the spoiler warning.
    reference_link = f"](../../solutions/{reference.name})"
    review_command = f"`python lab.py review {number}`"
    body = "\n".join(line for line in lines if reference_link not in line and review_command not in line)
    for asset in (folder / "starter.py", fixtures):
        body = body.replace(f"]({asset.name})", f"]({source_url(asset)})")

    cases = json.loads(fixtures.read_text(encoding="utf-8"))
    case_id, evidence = PRACTICE[number]
    case = next((case for case in cases if case["id"] == case_id), None)
    if case is None:
        raise ValueError(f"Practice case {case_id!r} is missing from {fixtures.relative_to(ROOT)}")
    case_count = len(cases)
    summary = {
        key: value
        for key, value in case["expect"].items()
        if value is None or isinstance(value, (str, int, float, bool))
        or (isinstance(value, list) and len(value) <= 2 and all(isinstance(item, str) for item in value))
    }
    excerpt = json.dumps(dict(list(summary.items())[:2]), indent=2, ensure_ascii=False)
    example = "\n".join(f"    {line}" for line in excerpt.splitlines())

    practice = f"""
## Try a fixture

From the repository root, inspect `{case_id}` and write down the expected decision. Complete `solve(case)` in the [starter]({source_url(folder / 'starter.py')}), then run the case and check your work.

```bash
python3 lab.py case {number} {case_id}
python3 lab.py run {number} {case_id}
python3 lab.py check {number}
```

{evidence} A completed lab reports `{case_count}/{case_count} fixtures passed`. Use the [self-check](#self-check) to review your design.

??? note "Expected result excerpt"

    Compare this part of the output after you have made your prediction.

    ```json
{example}
    ```

> **Solution spoiler.** Complete your attempt before reading the critique or reference code.

```bash
python3 lab.py review {number}
```

[Reference implementation]({source_url(reference)})
"""
    with mkdocs_gen_files.open(page, "w") as output:
        output.write(body.rstrip() + "\n" + practice)
    mkdocs_gen_files.set_edit_path(page, brief.relative_to(ROOT))
    return f"| [{number} · {title}]({folder.name}.md) | {cloud} | {case_count} |"


def generate_library():
    folders = {folder.name[:2]: folder for folder in (ROOT / "labs").glob("[0-9][0-9]-*") if folder.is_dir()}
    grouped = [number for _, numbers in GROUPS for number in numbers]
    if len(grouped) != len(folders) or set(grouped) != set(folders) or set(PRACTICE) != set(folders):
        raise ValueError("Each lab needs one skill group and one practice case in the library.")

    index = [
        "# Lab library",
        "",
        f"Choose from {len(folders)} independent labs across Azure, AWS, and Google Cloud. "
        "Each takes about 10–15 minutes and has a Python starter, synthetic fixtures, and a reference critique.",
    ]
    for skill, numbers in GROUPS:
        index.extend(["", f"## {skill}", "", "| Lab | Cloud | Fixtures |", "| --- | --- | ---: |"])
        index.extend(generate_lab(number, folders[number]) for number in numbers)

    with mkdocs_gen_files.open("labs/index.md", "w") as output:
        output.write("\n".join(index) + "\n")


generate_library()
