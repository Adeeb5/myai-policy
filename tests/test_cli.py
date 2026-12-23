import contextlib
import io
import json
import unittest

from myai_policy.cli import main


def run_cli(*args):
    stdout = io.StringIO()
    stderr = io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = main(list(args))
    return code, stdout.getvalue(), stderr.getvalue()


class CliTests(unittest.TestCase):
    def test_validate(self):
        code, out, err = run_cli("validate")
        self.assertEqual(code, 0, err)
        self.assertIn("OK: register 1.0 valid", out)
        self.assertIn("23 instruments", out)
        self.assertIn("19 obligations", out)

    def test_validate_json(self):
        code, out, _ = run_cli("validate", "--json")
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertTrue(payload["valid"])
        self.assertEqual(payload["errors"], [])
        self.assertEqual(payload["instruments"], 23)
        self.assertEqual(payload["obligations"], 19)

    def test_list(self):
        code, out, _ = run_cli("list")
        self.assertEqual(code, 0)
        self.assertIn("23 of 23 instruments", out)
        self.assertIn("pdpa-dpo-guideline-2025", out)
        self.assertIn("ai-governance-bill-2026", out)

    def test_list_filters(self):
        code, out, _ = run_cli("list", "--status", "proposed", "--json")
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["count"], 1)
        self.assertEqual(payload["instruments"][0]["id"], "ai-governance-bill-2026")
        code, out, _ = run_cli("list", "--ai-only", "--json")
        payload = json.loads(out)
        self.assertTrue(all(item["ai_specific"] for item in payload["instruments"]))
        self.assertNotIn("pdpa-2010", {item["id"] for item in payload["instruments"]})
        code, out, _ = run_cli("list", "-q", "zzzz-no-match")
        self.assertEqual(code, 0)
        self.assertIn("No instruments match", out)

    def test_show(self):
        code, out, err = run_cli("show", "pdpa-dbo-guideline-2025")
        self.assertEqual(code, 2)
        self.assertIn("unknown instrument id", err)
        code, out, err = run_cli("show", "pdpa-dpo-guideline-2025")
        self.assertEqual(code, 0, err)
        self.assertIn("Data Protection Officer", out)
        self.assertIn("20,000", out)
        self.assertIn("Sources", out)

    def test_show_json(self):
        code, out, _ = run_cli("show", "ai-governance-bill-2026", "--json")
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["status"], "proposed")

    def test_checklist_text_and_json(self):
        code, out, err = run_cli("checklist", "--profile", "fintech")
        self.assertEqual(code, 0, err)
        self.assertIn("NOT LEGAL ADVICE", out)
        self.assertIn("REQUIRED (10)", out)
        self.assertIn("bnm-ai-discussion-paper-2025", out)
        code, out, _ = run_cli("checklist", "--profile", "fintech", "--trigger", "automated_decisions", "--json")
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertIn("automated_decisions", payload["triggers"])
        self.assertIn("pdpa-admp", {entry["id"] for entry in payload["recommended"]})

    def test_checklist_markdown(self):
        code, out, _ = run_cli("checklist", "--profile", "startup", "--markdown")
        self.assertEqual(code, 0)
        self.assertIn("# Malaysia AI compliance checklist", out)
        self.assertIn("- [ ] ", out)
        self.assertIn("## Watchlist", out)

    def test_checklist_invalid_profile(self):
        code, out, err = run_cli("checklist", "--profile", "not-a-profile")
        self.assertEqual(code, 2)
        self.assertIn("unknown profile", err)

    def test_profiles(self):
        code, out, _ = run_cli("profiles")
        self.assertEqual(code, 0)
        self.assertIn("fintech", out)
        self.assertIn("automated_decisions", out)
        code, out, _ = run_cli("profiles", "--json")
        payload = json.loads(out)
        self.assertEqual(set(payload["profiles"]), {"startup", "enterprise", "fintech", "capital_market", "board"})

    def test_version(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            with self.assertRaises(SystemExit) as ctx:
                main(["--version"])
        self.assertEqual(ctx.exception.code, 0)
        self.assertIn("0.1.0", out.getvalue())


if __name__ == "__main__":
    unittest.main()
