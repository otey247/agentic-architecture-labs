"""Run the Agentic Architecture Lab Kit with Python 3.10 or later."""

import argparse
import json
from copy import deepcopy
from inspect import cleandoc
from pathlib import Path
from runpy import run_path


ROOT = Path(__file__).resolve().parent


def labs():
    return {
        folder.name.split("-", 1)[0]: folder
        for folder in sorted((ROOT / "labs").glob("[0-9][0-9]-*"))
        if folder.is_dir()
    }


def read_cases(folder):
    return json.loads((folder / "cases.json").read_text(encoding="utf-8"))


def reference_path(folder):
    return ROOT / "solutions" / f"{folder.name}.py"


def first_difference(expected, actual, path="result"):
    if isinstance(expected, dict) and isinstance(actual, dict):
        for key, value in expected.items():
            field = f"{path}.{key}"
            if key not in actual:
                return f"{field} is missing"
            difference = first_difference(value, actual[key], field)
            if difference:
                return difference
        return None

    if isinstance(expected, list) and isinstance(actual, list):
        if len(expected) != len(actual):
            return f"{path} expected {len(expected)} items, got {len(actual)}"
        for index, (wanted, observed) in enumerate(zip(expected, actual)):
            difference = first_difference(wanted, observed, f"{path}[{index}]")
            if difference:
                return difference
        return None

    both_numbers = type(expected) in (int, float) and type(actual) in (int, float)
    if expected != actual or (type(expected) is not type(actual) and not both_numbers):
        return f"{path} expected {expected!r}, got {actual!r}"
    return None


def fixture_difference(fixture, result):
    expected = fixture["expect"]
    difference = first_difference(expected, result)
    if difference:
        return difference

    for field in fixture.get("exact_record_keys", ()):
        for index, (wanted, observed) in enumerate(zip(expected[field], result[field])):
            extra = observed.keys() - wanted.keys()
            if extra:
                key = min(extra, key=repr)
                return f"result.{field}[{index}] contains unexpected field {key!r}"
    return None


def check(folder, use_reference=False):
    path = reference_path(folder) if use_reference else folder / "starter.py"
    fixtures = read_cases(folder)
    print(f"\n{folder.name}")
    try:
        solve = run_path(str(path))["solve"]
    except Exception as error:
        print(f"  ERROR loading {path.name} ({type(error).__name__}: {error})")
        return 0, len(fixtures)

    passed = 0
    for case in fixtures:
        try:
            result = solve(deepcopy(case["input"]))
            if not isinstance(result, dict):
                raise TypeError("solve(case) must return a dictionary")
            json.dumps(result, allow_nan=False)
            difference = fixture_difference(case, result)
        except NotImplementedError:
            difference = "complete solve(case) in starter.py"
        except Exception as error:
            difference = f"{type(error).__name__}: {error}"
        if difference:
            print(f"  FAIL {case['id']}  {difference}")
        else:
            print(f"  PASS {case['id']}")
            passed += 1
    return passed, len(fixtures)


def get_case(folder, case_id, parser):
    for case in read_cases(folder):
        if case["id"] == case_id:
            return case
    parser.error(f"Unknown case {case_id!r}. Use 'cases {folder.name[:2]}' to list cases.")


def main():
    choices = labs()
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="List the lab titles and folders.")
    commands.add_parser("cases", help="List a lab's fixture IDs.").add_argument(
        "lab", choices=choices
    )
    for command, help_text in (
        ("case", "Read one fixture's input."),
        ("run", "Run the starter against one fixture and print its output."),
    ):
        subparser = commands.add_parser(command, help=help_text)
        subparser.add_argument("lab", choices=choices)
        subparser.add_argument("case_id")
    check_parser = commands.add_parser("check", help="Check one lab or all labs.")
    check_parser.add_argument("lab", choices=[*choices, "all"])
    check_parser.add_argument("--reference", action="store_true", help="Check the solutions.")
    commands.add_parser("review", help="Read the reference critique after your attempt.").add_argument(
        "lab", choices=choices
    )
    args = parser.parse_args()

    if args.command == "list":
        for folder in choices.values():
            title = (folder / "README.md").read_text(encoding="utf-8").splitlines()[0]
            print(f"{title.removeprefix('# ')}  (labs/{folder.name})")
        return 0

    if args.command == "check":
        selected = choices.values() if args.lab == "all" else [choices[args.lab]]
        results = [check(folder, args.reference) for folder in selected]
        passed = sum(result[0] for result in results)
        total = sum(result[1] for result in results)
        print(f"\n{passed}/{total} fixtures passed")
        return 0 if passed == total else 1

    folder = choices[args.lab]
    if args.command == "cases":
        for case in read_cases(folder):
            description = case.get("description", "")
            print(f"{case['id']}  {description}".rstrip())
    elif args.command == "case":
        case = get_case(folder, args.case_id, parser)
        print(json.dumps(case["input"], indent=2))
    elif args.command == "run":
        case = get_case(folder, args.case_id, parser)
        try:
            solve = run_path(str(folder / "starter.py"))["solve"]
            print(json.dumps(solve(case["input"]), indent=2, allow_nan=False))
        except Exception as error:
            print(f"Could not run {case['id']} ({type(error).__name__}: {error})")
            return 1
    elif args.command == "review":
        reference = run_path(str(reference_path(folder)))
        print(cleandoc(reference["__doc__"]))
        print(f"\nReference implementation\n{reference_path(folder).relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
