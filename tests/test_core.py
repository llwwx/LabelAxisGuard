import unittest, json
from pathlib import Path
from labelaxisguard import audit


def f(n="safe"):
    return json.loads(Path("examples/" + n + ".json").read_text(encoding="utf-8"))


class Test(unittest.TestCase):
    def test_safe(self):
        self.assertTrue(audit(f())["pass"])

    def test_bad(self):
        r = audit(f("broken"))
        self.assertEqual(r["semantic_accuracy"], 1)
        self.assertEqual(r["index_assumed_accuracy"], 0)

    def test_permutation(self):
        self.assertEqual(
            audit(f("broken"))["permutation_for_expected_order"], [1, 2, 0]
        )

    def test_ties(self):
        b = f()
        b["samples"][0]["scores"] = [1, 1, 0]
        self.assertEqual(audit(b)["tie_count"], 1)

    def test_duplicate(self):
        b = f()
        b["samples"].append(b["samples"][0])
        with self.assertRaises(ValueError):
            audit(b)

    def test_different_set(self):
        b = f()
        b["model_order"][-1] = "fish"
        with self.assertRaises(ValueError):
            audit(b)
