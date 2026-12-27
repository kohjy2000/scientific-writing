"""Exercise the shipped checker as a user would. All passages are synthetic."""
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest

from harness.writing_harness_v01.workflow import SKILL


class PolishTests(unittest.TestCase):
    def check(self, old, new, *options, status=1):
        with tempfile.TemporaryDirectory() as tmp:
            paths = [Path(tmp) / filename for filename in ("source.txt", "revision.txt")]
            for p, s in zip(paths, (old, new)):
                p.write_text(s, encoding="utf-8")
            p = subprocess.run([sys.executable, "-BS", SKILL / "scripts/check_polish.py",
                                *paths, *options], capture_output=True, text=True)
        self.assertEqual(p.returncode, status, p.stderr)
        return p.stdout

    def test_language_only(self):
        text = "The median delay was 4 days (Table 2).\n\nData were complete for 40% [3]."
        self.check("Notably, " + text, text, "--protect", "median delay", status=0)

    def test_changed_number_sign_precision_repeat_or_comparison(self):
        for a, b in [("−0.4", "0.4"), ("4.0%", "4%"), ("P < 0.05", "P > 0.05"),
                     ("1,025", "1,026"), ("5e-6", "5e-4"), ("10 and 10", "10"),
                     ("4 and 6", "6 and 4"), ("P < .05", "P > .05")]:
            with self.subTest(a=a):
                self.assertIn("numbers", self.check(a, b))

    def test_formula_and_citation(self):
        for formula in [r"$a+b$", r"$$a+b$$", r"\(a+b\)", r"\[a+b\]",
                        r"\begin{equation}a+b\end{equation}"]:
            with self.subTest(s=formula):
                self.assertIn("equations", self.check(formula, formula.replace("+", "-")))
        for cite in [r"\citep[see]{keyA}", "[@keyA]", "(Lee et al., 2021)", "[5–7]"]:
            self.assertIn("citations", self.check("Source " + cite, "Source omitted."))
        self.assertIn("figure/table", self.check("Fig. 1a", "Fig. 1b"))

    def test_paragraph_boundaries_and_moved_numbers(self):
        self.assertIn("Paragraph count", self.check("A.\n\nB.", "A. B."))
        out = self.check("A 12.\n\nB 7.", "A 7.\n\nB 12.")
        self.assertIn("Paragraph 1", out)
        self.assertIn("Paragraph 2", out)

    def test_protected_wording_and_privacy(self):
        out = self.check("ConfidentialTerm here", "Something here", "--protect", "ConfidentialTerm")
        self.assertIn("protected phrase", out)
        self.assertNotIn("ConfidentialTerm", out)
        self.assertIn("missing from source", self.check("A", "A", "--protect", "X"))
        self.assertIn("Empty", self.check("", ""))

    def test_meaning_requires_review(self):
        out = self.check("Group A had 4 and group B had 6.", "Group B had 4 and group A had 6.", status=0)
        self.assertIn("Review meaning", out)

    def test_proposal_aims_and_commitments(self):
        aim = "Aim 1. Estimate agreement between the two readers in 50 scans."
        aim2 = "Aim 2. Test feasibility by month 6."
        start = aim + "\n\n" + aim2
        self.check(start, start.replace("Estimate agreement", "Measure agreement"), status=0)
        self.assertIn("Paragraph 2", self.check(start, start.replace("month 6", "month 9")))
        self.assertIn("protected phrase", self.check(start, start.replace("two readers", "readers"),
                                                   "--protect", "two readers"))
