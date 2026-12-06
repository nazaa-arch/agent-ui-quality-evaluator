import json
import unittest

from ui_evaluator.auditor import audit_ui_source
from ui_evaluator.contrast import contrast_ratio, evaluate_wcag
from ui_evaluator.mcp_server import UiQualityMcpServer


class TestContrastCalculator(unittest.TestCase):
    def test_black_on_white_is_21_to_1(self):
        res = evaluate_wcag("#000000", "#ffffff")
        self.assertEqual(res.ratio, 21.0)
        self.assertTrue(res.aa_normal)
        self.assertTrue(res.aaa_normal)

    def test_low_contrast_fails_aa(self):
        res = evaluate_wcag("#94a3b8", "#ffffff")
        self.assertLess(res.ratio, 4.5)
        self.assertFalse(res.aa_normal)

    def test_shorthand_hex_supported(self):
        self.assertEqual(contrast_ratio("#000", "#fff"), 21.0)


class TestUiAuditorAndMcp(unittest.TestCase):
    def test_flags_tokens_a11y_headings_and_slop(self):
        bad_tsx = """
        <main style={{ color: "#ff00aa" }}>
          <h1>Unlock the power of our platform</h1>
          <h3>Skipped heading level</h3>
          <img src="/hero.png" />
          <button><svg viewBox="0 0 24 24"></svg></button>
        </main>
        """
        report = audit_ui_source(bad_tsx, "BadHero.tsx")
        rule_ids = {i.rule_id for i in report.issues}
        self.assertIn("design-token-hardcoded-hex", rule_ids)
        self.assertIn("a11y-img-missing-alt", rule_ids)
        self.assertIn("a11y-button-missing-aria-label", rule_ids)
        self.assertIn("a11y-heading-hierarchy-skip", rule_ids)
        self.assertIn("anti-ai-slop-copy", rule_ids)
        self.assertLess(report.score, 60)

    def test_clean_accessible_tsx_scores_100(self):
        good_tsx = """
        <main style={{ color: "var(--text-primary)" }}>
          <h1>Sensor Overview</h1>
          <h2>Active Ponds</h2>
          <img src="/pond.png" alt="Aquaculture pond layout" />
          <button aria-label="Refresh telemetry"><svg viewBox="0 0 24 24"></svg></button>
        </main>
        """
        report = audit_ui_source(good_tsx, "GoodView.tsx")
        self.assertEqual(report.issues, [])
        self.assertEqual(report.score, 100)

    def test_mcp_server_tools(self):
        server = UiQualityMcpServer()
        list_res = server.handle_request({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        self.assertEqual(len(list_res["result"]["tools"]), 2)

        call_res = server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {
                    "name": "check_contrast",
                    "arguments": {"foreground": "#0f172a", "background": "#ffffff"},
                },
            }
        )
        payload = json.loads(call_res["result"]["content"][0]["text"])
        self.assertTrue(payload["aa_normal"])
        self.assertTrue(payload["aaa_normal"])


if __name__ == "__main__":
    unittest.main()
