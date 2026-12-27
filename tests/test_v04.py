"""Synthetic replies exercise routing and selection. No model is called."""
import json
from pathlib import Path
import re
import unittest

from harness.writing_harness_v01.workflow import SKILL
from harness.writing_harness_v03.workflow import review_sections
from harness.writing_harness_v04.__main__ import advance

ROOT = Path(__file__).resolve().parents[1]
A = "Of 30 records, 18 were complete (Fig. 1a)."
B = "Complete data were available for 18 of 30 records (Fig. 1a)."
BAD = B.replace("18 of 30", "30 of 18")


def report(body):
    passing = {"pass": True, "reason": "Simulated pass"}
    return {"science": passing, "intent": passing, "claims": {"E1": {"complete": [body]}},
            "opening": {"completeness": {"claim": "M1", "evidence": "E1", "quote": body}}}


def review(left=A, right=B, choice="RIGHT"):
    return {"LEFT": report(left), "RIGHT": report(right), "shared_gap": None,
            "preference": {"choice": choice, "reason": "Simulated preference"}}


class Workflow(unittest.TestCase):
    def setUp(self):
        self.state = json.loads((ROOT / "tests/example.json").read_text())
        self.case = self.state["case"]

    def reply(self, stage, answer):
        request = advance(self.state)
        self.assertEqual(request.get("stage"), stage, request.get("reason"))
        log = self.state["replies"]
        log.append({"context_id": str(len(log)), "request_id": request["request_id"], "answer": answer})
        return request["prompt"]

    def test_release_and_routing(self):
        self.assertEqual(SKILL, ROOT / "skills" / "scientific-writing")
        principles = (SKILL / "references/writing-principles.md").read_text()
        cases = (SKILL / "references/editing-examples.md").read_text()
        self.assertEqual(re.findall(r"^(\d+)\. \*\*", principles, re.M), list(map(str, range(1, 19))))
        self.assertEqual(re.findall(r"^## (\d+)\.", cases, re.M), list(map(str, range(1, 13))))
        draft = self.reply("draft", {"paragraph": A})
        edit = self.reply("revise", {"paragraph": B})
        verify = self.reply("verify", review())
        for guide in ((SKILL / "SKILL.md").read_text(), principles, cases):
            self.assertIn(guide, draft)
            self.assertIn(guide, edit)
            self.assertNotIn(guide.splitlines()[0], verify)
        self.assertNotIn(review_sections(), draft)
        self.assertIn(review_sections(), edit)
        self.assertNotIn("## Six perspectives", verify)
        language = (SKILL / "references/language-editing.md").read_text()
        checks = language.split("## Sentence checks\n", 1)[1].split("\n## Preservation check", 1)[0].strip()
        proposal = (SKILL / "references/proposal-editing.md").read_text()
        self.assertIn(checks, edit)
        self.assertNotIn(checks, draft)
        self.assertNotIn(checks, verify)
        for stage in (draft, edit, verify):
            self.assertNotIn(proposal, stage)
            self.assertNotIn("## Preservation check", stage)
        for prompt in (draft, edit, verify):
            data = json.loads(prompt.rsplit("INPUT (JSON)\n", 1)[1])
            self.assertEqual(data["paragraph_plan"], self.case["paragraph_plan"])
            self.assertEqual(set(data["scientific_claims"]["supporting_evidence"]), {"E1"})
            self.assertNotIn("77", json.dumps(data))
        self.assertEqual(set(data), {"scientific_claims", "paragraph_plan", "LEFT", "RIGHT"})
        result = advance(self.state)
        self.assertEqual((result["status"], result["paragraph"]), ("adopted", B))

    def test_from_draft_tie(self):
        self.case.update(mode="from_draft", original=A)
        self.reply("revise", {"paragraph": B})
        self.reply("verify", review(choice="TIE"))
        self.assertEqual(advance(self.state)["paragraph"], A)

    def test_independent_review(self):
        self.case.update(mode="review_only", original=A, revision=B)
        p = advance(self.state)["prompt"]
        self.case.update(original=B, revision=A, original_side="RIGHT")
        self.assertEqual(self.reply("verify", review()), p)
        self.assertEqual(advance(self.state)["status"], "reviewed")

    def test_required_failure_retries_once(self):
        self.case.update(mode="from_draft", original=A)
        for stage in ("revise", "retry_revision"):
            prompt = self.reply(stage, {"paragraph": BAD})
            self.assertEqual("## Sentence checks\n" in prompt, stage == "revise")
            self.reply("verify", review(right=BAD))
        result = advance(self.state)
        self.assertEqual((result["status"], result["paragraph"]), ("kept", A))
        self.assertFalse(result["audit"][0]["candidates"]["RIGHT"]["science_pass"])

    def test_link_and_reply_guards(self):
        self.case["scientific_claims"]["mid_level"]["M1"]["parents"] = ["unknown"]
        self.assertEqual(advance(self.state)["reason"], "missing_parent")
        self.case["scientific_claims"]["mid_level"]["M1"]["parents"] = ["H1"]
        self.reply("draft", {"paragraph": A})
        self.reply("revise", {"paragraph": B})
        self.state["replies"][1]["context_id"] = "0"
        self.assertEqual(advance(self.state)["reason"], "reused_context")
        self.case["paragraph_plan"]["goal"] += " Changed."
        self.assertEqual(advance(self.state)["reason"], "stale_or_reordered_reply")

    def test_shared_scientific_error(self):
        self.case.update(mode="review_only", original=A, revision=B)
        both = review()
        both["shared_gap"] = {"kind": "science", "reason": "Simulated contradiction"}
        self.reply("verify", both)
        self.assertEqual(advance(self.state)["reason"], "inconsistent_shared_failure")
