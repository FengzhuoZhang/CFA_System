"""Check the source-preserving PZ vignette/question boundary repair."""

from __future__ import annotations

import json
from pathlib import Path
import re
import unittest

from website.build_exam_questions import repair_pz_prompt_boundary


ITEMS = Path(__file__).resolve().parents[1] / "extraction_codes/qa/pz_exam_items.json"


class PZPromptBoundaryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.items = {item["id"]: item for item in json.loads(ITEMS.read_text(encoding="utf-8"))}

    def repaired(self, item_id: str) -> tuple[str, str]:
        item = self.items[item_id]
        return repair_pz_prompt_boundary(item, item.get("context_text", ""), item["prompt_text"])

    def test_wrapped_question_openings_move_into_question_card(self) -> None:
        self.assertTrue(self.repaired("pz-76b76e0427-q004")[1].startswith(
            "Which of the sub-portfolios dedicated to Lennon's aspirational goals"))
        self.assertTrue(self.repaired("pz-76b76e0427-q005")[1].startswith(
            "The most appropriate statement in regards to approaches"))
        self.assertTrue(self.repaired("pz-76b76e0427-q032")[1].startswith("Contrast, using"))
        self.assertTrue(self.repaired("pz-76b76e0427-q019")[1].startswith(
            "When discussing asset allocation corridors"))

    def test_case_prefaces_stay_with_context(self) -> None:
        self.assertTrue(self.repaired("pz-76b76e0427-q027")[1].startswith("D. Support,"))
        self.assertTrue(self.repaired("pz-76b76e0427-q051")[1].startswith("C. Construct"))
        self.assertTrue(self.repaired("pz-0c92fe67a0-q030")[1].startswith(
            "Which of Fournier's 2014 comments"))
        self.assertTrue(self.repaired("pz-d00e666920-q040")[1].startswith(
            "Estimate the expected return"))
        self.assertTrue(self.repaired("pz-f31a717dc3-q008")[1].startswith(
            "Determine which algorithm Minchow"))
        self.assertTrue(self.repaired("pz-b06a93770f-q019")[1].startswith(
            "The risk tolerance of the Wolf University Endowment Fund"))
        self.assertTrue(self.repaired("pz-0c92fe67a0-q047")[1].startswith(
            "To achieve the new allocation,"))
        self.assertTrue(self.repaired("pz-57d795d869-q075")[1].startswith(
            "What is the investor's approximate mark-to-market gain"))

    def test_source_lowercase_question_is_not_changed(self) -> None:
        item = self.items["pz-76b76e0427-q048"]
        self.assertEqual(self.repaired(item["id"]),
                         (item["context_text"], item["prompt_text"]))

    def test_all_items_preserve_text_order(self) -> None:
        changed = []
        remaining_lowercase = []
        for item in self.items.values():
            context = item.get("context_text", "")
            prompt = item["prompt_text"]
            repaired_context, repaired_prompt = self.repaired(item["id"])
            if (context, prompt) != (repaired_context, repaired_prompt):
                changed.append(item["id"])
            original = re.sub(r"\s", "", context + prompt)
            repaired = re.sub(r"\s", "", repaired_context + repaired_prompt)
            self.assertEqual(original, repaired, item["id"])
            first_word = re.match(r"[A-Za-z]+", repaired_prompt.lstrip())
            if first_word and first_word.group()[0].islower():
                remaining_lowercase.append(item["id"])
        self.assertEqual(len(changed), 133)
        self.assertEqual(remaining_lowercase, ["pz-76b76e0427-q048"])


if __name__ == "__main__":
    unittest.main()
