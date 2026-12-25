"""Exercise the checkout as users do and compare both controls with their reports."""

import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

from labelaxisguard import audit, main

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((ROOT / "examples" / (name + ".json")).read_text(encoding="utf8"))


def run_cli(*args):
    return subprocess.run(
        [sys.executable, *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=90,
    )


class TestContract(unittest.TestCase):
    def test_direct_and_module_version(self):
        for command in (["labelaxisguard.py"], ["-m", "labelaxisguard"]):
            p = run_cli(*command, "--version")
            self.assertEqual((p.returncode, p.stdout.strip()), (0, "labelaxisguard 0.2.1"))

    def test_cli_and_saved_reports(self):
        cases = [
            (
                ["examples/safe.json"],
                "safe-report",
                0,
                "PASS  samples=3  semantic=1.0  index_assumed=1.0",
            ),
            (
                ["examples/broken.json"],
                "broken-report",
                1,
                "REVIEW  samples=3  semantic=1.0  index_assumed=0.0",
            ),
        ]
        for arguments, report_name, code, summary in cases:
            with self.subTest(arguments=arguments):
                obj = run_cli("-m", "labelaxisguard", *arguments, "--json")
                self.assertEqual(obj.returncode, code, obj.stderr)
                got, expected = json.loads(obj.stdout), load(report_name)

                self.assertEqual(got, expected)
                report = run_cli("labelaxisguard.py", *arguments, "--summary")
                self.assertEqual(report.returncode, code, report.stderr)
                self.assertEqual(report.stdout.strip(), summary)
                for suffix in ("", ".zh-CN"):
                    self.assertIn(
                        summary, (ROOT / f"assets/demo{suffix}.svg").read_text(encoding="utf8")
                    )

    def test_ambiguous_output_mode(self):
        p = run_cli("-m", "labelaxisguard", *["examples/safe.json"], "--summary", "--json")
        self.assertEqual(p.returncode, 2)
        self.assertIn("--summary", p.stderr)

    def test_invalid_input_never_looks_like_a_finding(self):
        valid = (ROOT / "examples" / "safe.json").read_text(encoding="utf8").lstrip()
        extra = [
            '"x":1,"x":2',
            '"x":NaN',
            '"x":Infinity',
            '"x":-Infinity',
            '"x":1e999',
            '"x":{"k":1,"k":2}',
        ]
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "bad.json"
            for payload in (
                "{",
                "{}",
                "null",
                "[]",
                "true",
                *("{" + s + "," + valid[1:] for s in extra),
            ):
                with self.subTest(payload=payload[:30]), redirect_stderr(io.StringIO()) as err:
                    path.write_text(payload, encoding="utf8")
                    self.assertEqual(main([str(path)]), 2)
                    self.assertIn("error:", err.getvalue())
            with path.open("wb") as f:
                f.truncate(16_000_001)
            with redirect_stderr(io.StringIO()) as err:
                self.assertEqual(main([str(path)]), 2)
            self.assertIn("16 MB", err.getvalue())
            self.assertEqual(
                run_cli("-m", "labelaxisguard", str(path.with_name("absent.json"))).returncode, 2
            )

    def test_determinism_and_input_ownership(self):
        for name in ("safe", "broken"):
            b = load(name)
            first = audit(b)
            self.assertEqual(b, load(name))
            self.assertEqual(audit(b), first)
            self.assertEqual(first, load(name + "-report"))


class TestAxisContract(unittest.TestCase):
    def test_same_accuracy_does_not_make_permuted_axis_valid(self):
        b = {
            "expected_order": ["x", "y", "z"],
            "model_order": ["x", "z", "y"],
            "samples": [{"id": "a", "truth": "x", "scores": [0, 0, 0]}],
        }
        r = audit(b)
        self.assertFalse(r["pass"])
        self.assertEqual(r["tie_count"], 1)
        self.assertEqual((r["semantic_accuracy"], r["index_assumed_accuracy"]), (1, 1))
        self.assertEqual(r["semantic_confusion"]["recall"], {"x": 1, "y": None, "z": None})
        self.assertEqual(r["semantic_confusion"]["macro_recall_on_present_classes"], 1)

    def test_permuting_scores_recovers_reference(self):
        b = load("broken")
        perm = audit(b)["permutation_for_expected_order"]
        for sample in b["samples"]:
            sample["scores"] = [sample["scores"][k] for k in perm]
        b["model_order"] = b["expected_order"]
        self.assertEqual(audit(b), load("safe-report"))

    def test_invalid_scores_and_labels(self):
        for scores in ([1, 2], [1, 2, True], [0, float("nan"), 1], [1, 0, float("inf")], None):
            b = load("safe")
            b["samples"][0]["scores"] = scores
            with self.subTest(scores=scores), self.assertRaises(ValueError):
                audit(b)
        for key, bad in (
            ("samples", []),
            ("model_order", ["a", "a"]),
            ("expected_order", ["", 1]),
            ("model_order", []),
        ):
            with self.assertRaises(ValueError):
                audit({**load("safe"), key: bad})

    def test_layered_interfaces(self):
        import io
        from contextlib import redirect_stdout

        from labelaxisguard import main

        args = ["examples/safe.json"]
        with redirect_stdout(io.StringIO()) as stream:
            self.assertEqual(main(args), 0)
        self.assertTrue(json.loads(stream.getvalue())["pass"])
        with redirect_stdout(io.StringIO()) as stream:
            self.assertEqual(main([*args, "--summary"]), 0)
        self.assertTrue(stream.getvalue().startswith("PASS  "))

    def test_json_fraction_is_finite(self):
        from labelaxisguard import _read_json

        self.assertEqual(_read_json('{"value": 1.25}')["value"], 1.25)
