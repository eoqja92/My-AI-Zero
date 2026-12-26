import io
import json
import unittest
from pathlib import Path

from vote_audit import FIELDS, audit

BASE = Path(__file__).parent / "examples"
HEADER = ",".join(FIELDS) + "\n"
ROW = "id1,테스트,query,"


def run_rows(rows):
    return audit(io.StringIO(HEADER + rows))


class TestVotes(unittest.TestCase):
    def test_snapshot(self):
        with (BASE / "demo.csv").open(encoding="utf8") as f:
            result = audit(f)
        self.assertEqual(result, json.loads((BASE / "expected.json").read_text()))
        self.assertEqual(result["all_wrong"], ["K05", "K07"])
        self.assertEqual(result["unanimous_wrong"], ["K05"])

    def test_split(self):
        result = run_rows(ROW + "query,query,query,edit,edit,edit")
        for entry in result["thresholds"].values():
            self.assertEqual(entry["held"], ["id1"])
            self.assertIsNone(entry["accepted_accuracy"])

    def test_four_votes(self):
        result = run_rows(ROW + "edit,edit,query,edit,delete,edit")["thresholds"]
        self.assertEqual(result["4"]["false_action"], ["id1"])
        self.assertEqual(result["5"]["held"], ["id1"])

    def test_action_confusion(self):
        result = run_rows(ROW.replace("query", "edit") + ",".join(["delete"] * 6))
        self.assertEqual(result["thresholds"]["6"]["false_action"], [])
        self.assertEqual(result["thresholds"]["6"]["wrong"], ["id1"])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            run_rows((ROW + ",".join(["query"] * 6) + "\n") * 2)

    def test_invalid_data(self):
        for rows in ("", ROW, ROW + "x," * 5 + "query", ROW + "query," * 6):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                run_rows(rows)

    def test_no_sentence_in_report(self):
        result = run_rows(ROW + ",".join(["query"] * 6))
        self.assertNotIn("테스트", json.dumps(result, ensure_ascii=False))
