import ast
import os
import tempfile
import unittest

from _load import SKILLS_DIR, load

panel = load("founder-consumer", "panel")
wf_lib = load("founder-consumer", "workflow_lib")


SAMPLE_CARD = {
    "id": "P001",
    "name": "Maya",
    "age": 31,
    "segment": "Office regulars",
    "income": 78000,
    "behaviour": "Routine buyer",
    "behaviour_how": "Buys a drink at the same cafe every weekday morning.",
    "objection": "$6.50 is steep for an everyday drink.",
    "habit": "Walks past two coffee shops on the way to the subway",
}


class RunPanelTests(unittest.TestCase):
    def test_schema_matches_panel_reasons(self):
        self.assertEqual(wf_lib.REASONS, panel.REASONS)
        self.assertEqual(
            wf_lib.BUYER_SCHEMA["properties"]["reason_code"]["enum"],
            panel.REASONS,
        )
        for field in (
            "id",
            "buys",
            "purchases_first_month",
            "reason_code",
            "reason",
            "objection",
            "would_change_my_mind",
            "price_too_cheap",
            "price_cheap",
            "price_expensive",
            "price_too_expensive",
        ):
            self.assertIn(field, wf_lib.BUYER_SCHEMA["required"])

    def test_build_buyer_prompt_contains_persona_pitch_and_finish(self):
        pitch = "Iced ceremonial matcha latte, $6.50, ready in 60 seconds."
        target = "Toronto commuters aged 24 to 38"
        prompt = wf_lib.build_buyer_prompt(SAMPLE_CARD, pitch, target)
        self.assertIn("Maya, 31", prompt)
        self.assertIn("$78,000", prompt)
        self.assertIn(pitch, prompt)
        self.assertIn("finish tool", prompt)
        self.assertIn('id="P001"', prompt)

    def test_normalize_buyer_answer_passes_panel_validation(self):
        raw = {
            "id": "WRONG_ID",
            "buys": False,
            "purchases_first_month": 5,
            "reason_code": "PRICE",
            "reason": "  $6.50 every day adds up fast.  ",
            "objection": "Price feels high compared to my usual latte.",
            "would_change_my_mind": "A 5-cup weekday pass at $5.25.",
            "price_too_cheap": 2.5,
            "price_cheap": 4.5,
            "price_expensive": 6.0,
            "price_too_expensive": 7.5,
        }
        cleaned = wf_lib.normalize_buyer_answer(raw, "P001")
        self.assertEqual(cleaned["id"], "P001")
        self.assertFalse(cleaned["buys"])
        self.assertEqual(cleaned["purchases_first_month"], 0)
        self.assertEqual(cleaned["reason_code"], "price")
        self.assertEqual(cleaned["reason"], "$6.50 every day adds up fast.")

        with tempfile.TemporaryDirectory() as tmp:
            ans_path = os.path.join(tmp, "P001.json")
            panel._write_json(ans_path, cleaned)
            self.assertIsNone(panel._answer_ok(ans_path, "P001"))

    def test_normalize_rejects_invalid_reason_code(self):
        raw = {
            "id": "P001",
            "buys": True,
            "purchases_first_month": 4,
            "reason_code": "vibes",
            "reason": "Looks good.",
            "objection": "",
            "would_change_my_mind": "",
            "price_too_cheap": 2,
            "price_cheap": 4,
            "price_expensive": 6,
            "price_too_expensive": 8,
        }
        with self.assertRaises(ValueError):
            wf_lib.normalize_buyer_answer(raw, "P001")

    def test_chunk_items(self):
        chunks = wf_lib.chunk_items(list(range(23)), 10)
        self.assertEqual([len(c) for c in chunks], [10, 10, 3])
        self.assertEqual(wf_lib.chunk_items([1, 2], 0), [[1], [2]])

    def test_run_panel_script_compiles_with_top_level_await(self):
        path = os.path.join(SKILLS_DIR, "founder-consumer", "run_panel.py")
        with open(path, encoding="utf-8") as fh:
            src = fh.read()
        compile(src, path, "exec", ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
        for required in (
            "with_budget",
            "BudgetExceeded",
            "parallel",
            "importlib.util.spec_from_file_location",
        ):
            self.assertIn(required, src)


if __name__ == "__main__":
    unittest.main()
