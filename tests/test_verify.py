import unittest
import urllib.error
from unittest.mock import patch

from myai_policy.model import load_register
from myai_policy.verify import check_url, verify_sources


class _FakeResponse:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, count):
        return b"ok"


class VerifyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.register = load_register()

    def test_check_url_ok(self):
        with patch("urllib.request.urlopen", return_value=_FakeResponse()):
            result = check_url("https://example.gov.my/page")
        self.assertTrue(result["ok"])
        self.assertEqual(result["status"], 200)
        self.assertFalse(result.get("blocked"))

    def test_check_url_http_error(self):
        error = urllib.error.HTTPError("https://example.gov.my/x", 404, "Not Found", {}, None)
        with patch("urllib.request.urlopen", side_effect=error):
            result = check_url("https://example.gov.my/x")
        error.close()
        self.assertFalse(result["ok"])
        self.assertFalse(result["blocked"])
        self.assertEqual(result["status"], 404)

    def test_check_url_bot_blocked_is_classified(self):
        error = urllib.error.HTTPError("https://example.gov.my/x", 403, "Forbidden", {}, None)
        with patch("urllib.request.urlopen", side_effect=error):
            result = check_url("https://example.gov.my/x")
        error.close()
        self.assertFalse(result["ok"])
        self.assertTrue(result["blocked"])
        self.assertIn("bot protection", result["error"])

    def test_check_url_network_error(self):
        with patch("urllib.request.urlopen", side_effect=OSError("timed out")):
            result = check_url("https://example.gov.my/x")
        self.assertFalse(result["ok"])
        self.assertFalse(result["blocked"])
        self.assertEqual(result["error"], "timed out")

    def test_verify_sources_deduplicates_and_summarises(self):
        def fake_check(url, timeout):
            if "asean" in url:
                return {"url": url, "status": 200, "ok": True}
            if "bnm" in url:
                return {"url": url, "status": 403, "ok": False, "blocked": True, "error": "HTTP 403"}
            return {"url": url, "status": 404, "ok": False, "blocked": False, "error": "HTTP 404"}

        with patch("myai_policy.verify.check_url", side_effect=fake_check):
            report = verify_sources(self.register, timeout=1)
        self.assertEqual(report["checked"], report["ok"] + report["blocked"] + report["failed"])
        self.assertGreaterEqual(report["ok"], 1)
        self.assertGreaterEqual(report["blocked"], 1)
        self.assertGreaterEqual(report["failed"], 1)
        self.assertEqual(len(report["results"]), report["checked"])
        self.assertTrue(any(entry.get("instruments") for entry in report["results"]))


if __name__ == "__main__":
    unittest.main()
