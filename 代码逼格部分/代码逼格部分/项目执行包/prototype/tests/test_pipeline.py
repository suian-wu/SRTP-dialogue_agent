from __future__ import annotations

import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from srtp_agent.demo import load_samples, run_pipeline


class PipelineTestCase(unittest.TestCase):
    def test_pipeline_outputs_expected_keys(self) -> None:
        samples = load_samples(ROOT / "data" / "sample_dialogues.jsonl")
        sample = next(item for item in samples if item.session_id == "story_reading_001")
        result = run_pipeline(sample, ROOT / "outputs")

        self.assertIn("features", result)
        self.assertIn("decision", result)
        self.assertIn("prompt_bundle", result)
        self.assertGreater(result["features"]["avg_mlu"], 0)
        self.assertTrue(result["decision"]["generated_reply"])


if __name__ == "__main__":
    unittest.main()
