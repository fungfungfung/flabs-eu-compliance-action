"""Unit tests for F Labs EU AI Act & EmpCo Compliance GitHub Action."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from audit_eu_action import audit_html_compliance, evaluate_exit_code, render_markdown_summary


class TestEuComplianceAction(unittest.TestCase):
    def test_clean_html_scores_high(self) -> None:
        html = "<html><body><h1>Industrial Tools</h1><p>ISO 14001 certified factory. Human support only.</p></body></html>"
        res = audit_html_compliance(html, "clean.html")
        self.assertGreaterEqual(res["overallScore"], 90)
        self.assertEqual(res["grade"], "A")
        self.assertEqual(res["issuesCount"], 0)

    def test_risky_html_flags_both_laws(self) -> None:
        html = (
            '<html><head><script src="https://www.chatbase.co/embed.min.js"></script></head>'
            '<body><h1>100% Eco-Friendly Carbon Neutral Shop</h1>'
            '<p>All orders are climate neutral via tree planting carbon offsets.</p></body></html>'
        )
        res = audit_html_compliance(html, "risky.html")
        self.assertLess(res["overallScore"], 60)
        self.assertTrue(res["offsetNeutralityRisk"])
        self.assertEqual(res["chatbotsDetected"], ["Chatbase AI"])
        md = render_markdown_summary(res)
        self.assertIn("https://eu-compliance-suite-api-w9d7.vercel.app/eu-ai-act-checker", md)
        self.assertIn("https://apify.com/deft_pumice/eu-ai-act-article50-auditor", md)
        self.assertIn("https://apify.com/deft_pumice/eu-empco-greenwashing-auditor", md)

    def test_exit_gate(self) -> None:
        self.assertEqual(evaluate_exit_code(50, 70, False), 0)
        self.assertEqual(evaluate_exit_code(50, 70, True), 1)
        self.assertEqual(evaluate_exit_code(80, 70, True), 0)


if __name__ == "__main__":
    unittest.main()
