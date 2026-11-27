"""Regression tests for the lab checker."""

from contextlib import redirect_stdout
from io import StringIO
from runpy import run_path
from unittest import TestCase
from unittest.mock import patch

import lab


class LabCheckerTests(TestCase):
    def test_redacted_records_reject_sensitive_fields(self):
        folder = lab.labs()["19"]
        fixture = next(case for case in lab.read_cases(folder) if case["id"] == "retry_duplicate")
        reference = run_path(str(lab.reference_path(folder)))["solve"]

        for field, key in (("diagnostic", "customer_message"), ("audit", "raw_result")):
            with self.subTest(field=field, key=key):
                def leaking_solve(case):
                    result = reference(case)
                    result[field][0][key] = "Synthetic customer text"
                    return result

                output = StringIO()
                with (
                    patch.object(lab, "read_cases", return_value=[fixture]),
                    patch.object(lab, "run_path", return_value={"solve": leaking_solve}),
                    redirect_stdout(output),
                ):
                    self.assertEqual(lab.check(folder, use_reference=True), (0, 1))

                self.assertIn(f"result.{field}[0] contains unexpected field {key!r}", output.getvalue())
                self.assertNotIn("Synthetic customer text", output.getvalue())

    def test_unmarked_audit_records_allow_extra_metadata(self):
        fixture = {"expect": {"audit": [{"outcome": "allowed"}]}}
        result = {"audit": [{"outcome": "allowed", "trace_id": "trace-12"}]}
        self.assertIsNone(lab.fixture_difference(fixture, result))
