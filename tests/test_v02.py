import unittest, json
from pathlib import Path
from labelaxisguard import audit


class V02(unittest.TestCase):
    def test_confusion(self):
        r = audit(json.loads(Path("examples/broken.json").read_text(encoding="utf-8")))
        self.assertEqual(r["semantic_confusion"]["macro_recall_on_present_classes"], 1)
        self.assertEqual(
            r["index_assumed_confusion"]["macro_recall_on_present_classes"], 0
        )

    def test_sparse_counts(self):
        r = audit(json.loads(Path("examples/safe.json").read_text(encoding="utf-8")))
        self.assertEqual(sum(c["count"] for c in r["semantic_confusion"]["cells"]), 3)

    def test_absent_class(self):
        r = audit(
            {
                "expected_order": ["a", "b"],
                "model_order": ["a", "b"],
                "samples": [{"id": "1", "truth": "a", "scores": [1, 0]}],
            }
        )
        self.assertIsNone(r["semantic_confusion"]["recall"]["b"])
