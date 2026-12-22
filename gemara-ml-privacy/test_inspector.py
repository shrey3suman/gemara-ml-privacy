import tempfile
import unittest
from pathlib import Path
from inspector import evaluate_dataset, sanitize_dataset

class TestMLPrivacyInspector(unittest.TestCase):
    def test_dirty_then_sanitized(self):
        dirty = Path("sample_data/users_train.csv")
        self.assertEqual(evaluate_dataset(dirty)["overall-result"], "FAIL")

        with tempfile.TemporaryDirectory() as tmp:
            clean_csv = Path(tmp) / "clean.csv"
            sanitize_dataset(dirty, clean_csv)
            result = evaluate_dataset(clean_csv)
            self.assertEqual(result["overall-result"], "PASS")
            for ev in result["evaluations"]:
                self.assertEqual(ev["result"], "PASS")

if __name__ == "__main__":
    unittest.main()
