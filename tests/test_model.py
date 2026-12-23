import copy
import unittest

from myai_policy.model import (
    PROPOSED_EFFECTS,
    build_checklist,
    eval_condition,
    get_instrument,
    load_register,
    resolve_triggers,
    search_instruments,
    validate_register,
)


class RegisterValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.register = load_register()

    def test_bundled_register_is_valid(self):
        self.assertEqual(validate_register(self.register), [])
        self.assertEqual(self.register["schema_version"], "1.0")
        self.assertEqual(self.register["as_of"], "2026-12-23")
        self.assertGreaterEqual(len(self.register["instruments"]), 20)
        self.assertGreaterEqual(len(self.register["obligations"]), 15)

    def test_every_source_is_https_with_verification_date(self):
        for instrument in self.register["instruments"]:
            self.assertTrue(instrument["sources"], instrument["id"])
            self.assertEqual(instrument["last_verified"], "2026-12-23", instrument["id"])
            urls = [source["url"] for source in instrument["sources"]]
            self.assertEqual(len(urls), len(set(urls)), instrument["id"])
            for url in urls:
                self.assertTrue(url.startswith("https://"), (instrument["id"], url))

    def test_required_dates_and_proposed_labels(self):
        ids = {instrument["id"] for instrument in self.register["instruments"]}
        self.assertIn("pdpa-dpo-guideline-2025", ids)
        self.assertIn("ai-governance-bill-2026", ids)
        bill = get_instrument(self.register, "ai-governance-bill-2026")
        self.assertEqual(bill["status"], "proposed")
        self.assertEqual(bill["legal_effect"], "proposed_law")
        consultation = get_instrument(self.register, "jpdp-ai-pdp-framework-consultation-2026")
        self.assertEqual(consultation["status"], "closed_consultation")
        self.assertEqual(consultation["legal_effect"], "proposed_guidance")
        self.assertEqual(consultation["consultation_closed"], "2026-10-23")
        for instrument in self.register["instruments"]:
            if instrument["status"] in ("proposed", "closed_consultation"):
                self.assertIn(instrument["legal_effect"], PROPOSED_EFFECTS, instrument["id"])

    def test_missing_field_is_reported(self):
        broken = copy.deepcopy(self.register)
        del broken["instruments"][0]["why_it_matters"]
        errors = validate_register(broken)
        self.assertTrue(any("missing 'why_it_matters'" in error for error in errors), errors)

    def test_duplicate_instrument_id_is_reported(self):
        broken = copy.deepcopy(self.register)
        broken["instruments"].append(copy.deepcopy(broken["instruments"][0]))
        self.assertTrue(any("duplicate id" in error for error in validate_register(broken)))

    def test_invalid_date_for_precision_is_reported(self):
        broken = copy.deepcopy(self.register)
        item = next(entry for entry in broken["instruments"] if entry["date_precision"] == "day")
        item["issued"] = "2024-13-40"
        errors = validate_register(broken)
        self.assertTrue(any("does not match precision" in error for error in errors), errors)

        broken = copy.deepcopy(self.register)
        item = next(entry for entry in broken["instruments"] if entry["date_precision"] == "month")
        item["issued"] = "2026-13"
        self.assertTrue(any("does not match precision" in error for error in validate_register(broken)))

    def test_unknown_trigger_is_reported(self):
        broken = copy.deepcopy(self.register)
        broken["obligations"][0]["applies_when"] = {"all": ["personal_data", "not_a_trigger"]}
        errors = validate_register(broken)
        self.assertTrue(any("unknown trigger 'not_a_trigger'" in error for error in errors), errors)

        broken = copy.deepcopy(self.register)
        broken["profiles"]["startup"]["triggers"].append("mystery")
        self.assertTrue(any("unknown trigger 'mystery'" in error for error in validate_register(broken)))

    def test_malformed_condition_is_reported(self):
        broken = copy.deepcopy(self.register)
        broken["obligations"][0]["applies_when"] = {"all": []}
        self.assertTrue(any("non-empty list" in error for error in validate_register(broken)))
        broken = copy.deepcopy(self.register)
        broken["obligations"][0]["applies_when"] = {"all": ["personal_data"], "any": ["uses_ai"]}
        self.assertTrue(any("exactly one of" in error for error in validate_register(broken)))

    def test_obligation_must_reference_final_instrument(self):
        broken = copy.deepcopy(self.register)
        broken["obligations"][0]["instrument_id"] = "ai-governance-bill-2026"
        errors = validate_register(broken)
        self.assertTrue(any("must reference a final instrument" in error for error in errors), errors)
        broken = copy.deepcopy(self.register)
        broken["obligations"][0]["instrument_id"] = "does-not-exist"
        self.assertTrue(any("unknown instrument" in error for error in validate_register(broken)))

    def test_proposed_instrument_cannot_claim_binding_effect(self):
        broken = copy.deepcopy(self.register)
        bill = next(entry for entry in broken["instruments"] if entry["id"] == "ai-governance-bill-2026")
        bill["legal_effect"] = "binding_law"
        self.assertTrue(any("proposed instruments must use a proposed legal effect" in error for error in validate_register(broken)))

    def test_duplicate_source_url_is_reported(self):
        broken = copy.deepcopy(self.register)
        item = broken["instruments"][0]
        item["sources"].append(copy.deepcopy(item["sources"][0]))
        self.assertTrue(any("duplicate url" in error for error in validate_register(broken)))

    def test_disclaimer_must_say_not_legal_advice(self):
        broken = copy.deepcopy(self.register)
        broken["disclaimer"] = "General information."
        self.assertTrue(any("not legal advice" in error for error in validate_register(broken)))


class ChecklistTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.register = load_register()

    def test_eval_condition(self):
        self.assertTrue(eval_condition("uses_ai", {"uses_ai"}))
        self.assertFalse(eval_condition("uses_ai", set()))
        self.assertTrue(eval_condition({"all": ["uses_ai", {"any": ["a", "b"]}]}, {"uses_ai", "b"}))
        self.assertFalse(eval_condition({"all": ["uses_ai", {"any": ["a", "b"]}]}, {"a"}))
        with self.assertRaises(ValueError):
            eval_condition({"all": ["a"], "any": ["b"]}, {"a"})

    def test_resolve_triggers_and_errors(self):
        self.assertEqual(resolve_triggers(self.register, "startup"), {"uses_ai", "personal_data"})
        self.assertEqual(resolve_triggers(self.register, profile=None, extra=["cross_border"]), {"uses_ai", "cross_border"})
        with self.assertRaises(ValueError):
            resolve_triggers(self.register, "unknown-profile")
        with self.assertRaises(ValueError):
            resolve_triggers(self.register, "startup", ["unknown-trigger"])

    def test_build_requires_profile_or_trigger(self):
        with self.assertRaises(ValueError):
            build_checklist(self.register)

    def test_startup_checklist(self):
        result = build_checklist(self.register, "startup")
        required_ids = [entry["id"] for entry in result["required"]]
        recommended_ids = [entry["id"] for entry in result["recommended"]]
        self.assertEqual(
            required_ids,
            [
                "pdpa-lawful-basis",
                "pdpa-notice",
                "pdpa-security",
                "pdpa-retention",
                "pdpa-rights",
                "pdpa-portability",
                "pdpa-breach",
            ],
        )
        self.assertEqual(
            recommended_ids,
            ["pdpa-dpbd", "aige-principles", "aice-implement", "asean-ai-guide"],
        )
        self.assertEqual(
            {entry["id"] for entry in result["watchlist"]},
            {"jpdp-ai-pdp-framework-consultation-2026", "ai-governance-bill-2026"},
        )
        self.assertTrue(all(entry["source"].startswith("https://") for entry in result["required"]))
        self.assertIn("not legal advice", result["disclaimer"].lower())

    def test_fintech_adds_bnm_and_dpia(self):
        result = build_checklist(self.register, "fintech")
        required_ids = {entry["id"] for entry in result["required"]}
        recommended_ids = {entry["id"] for entry in result["recommended"]}
        self.assertIn("pdpa-dpia", required_ids)
        self.assertIn("pdpa-dpo", required_ids)
        self.assertIn("bnm-ai-governance", recommended_ids)
        self.assertIn("bnm-ai-discussion-paper-2025", {entry["id"] for entry in result["watchlist"]})

    def test_automated_decisions_adds_admp(self):
        result = build_checklist(self.register, "startup", ["automated_decisions", "large_scale", "sensitive_data"])
        self.assertIn("pdpa-dpia", {entry["id"] for entry in result["required"]})
        self.assertIn("pdpa-dpo", {entry["id"] for entry in result["required"]})
        self.assertIn("pdpa-sensitive", {entry["id"] for entry in result["required"]})
        self.assertIn("pdpa-admp", {entry["id"] for entry in result["recommended"]})

    def test_capital_market_and_board_profiles(self):
        capital = build_checklist(self.register, "capital_market")
        self.assertIn("sc-ai-principles", {entry["id"] for entry in capital["required"]})
        self.assertIn("sc-technology-risk-management-2024", {entry["id"] for entry in capital["active_instruments"]})
        board = build_checklist(self.register, "board")
        self.assertIn("board-ai-oversight", {entry["id"] for entry in board["recommended"]})
        self.assertIn("boardroom-primer-2026", {entry["id"] for entry in board["watchlist"] + board["active_instruments"]})

    def test_watchlist_is_never_in_obligations(self):
        for profile in self.register["profiles"]:
            result = build_checklist(self.register, profile)
            watch = {entry["id"] for entry in result["watchlist"]}
            obligations_instruments = {entry["instrument_id"] for entry in result["required"] + result["recommended"]}
            self.assertTrue(watch.isdisjoint(obligations_instruments), profile)

    def test_custom_trigger_always_includes_uses_ai(self):
        result = build_checklist(self.register, None, ["personal_data", "cross_border"])
        self.assertEqual(result["triggers"], ["cross_border", "personal_data", "uses_ai"])
        self.assertIn("pdpa-cross-border", {entry["id"] for entry in result["required"]})


class SearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.register = load_register()

    def test_search_by_query(self):
        results = search_instruments(self.register, query="DPO")
        ids = {entry["id"] for entry in results}
        self.assertIn("pdpa-dpo-guideline-2025", ids)

    def test_search_multiple_terms_are_anded(self):
        results = search_instruments(self.register, query="data breach")
        self.assertIn("pdpa-dbn-guideline-2025", {entry["id"] for entry in results})
        self.assertEqual(search_instruments(self.register, query="data-breach-nonsense"), [])

    def test_filters(self):
        proposed = search_instruments(self.register, status="proposed")
        self.assertEqual([entry["id"] for entry in proposed], ["ai-governance-bill-2026"])
        ai_specific = search_instruments(self.register, ai_specific=True)
        self.assertTrue(all(entry["ai_specific"] for entry in ai_specific))
        self.assertNotIn("pdpa-2010", {entry["id"] for entry in ai_specific})
        guidance = search_instruments(self.register, category="guideline", legal_effect="regulatory_guidance")
        self.assertIn("pdpa-dpia-guideline-2026", {entry["id"] for entry in guidance})

    def test_get_instrument(self):
        item = get_instrument(self.register, "pdpa-2010")
        self.assertEqual(item["short_title"], "PDPA 2010")
        self.assertIsNone(get_instrument(self.register, "missing"))


if __name__ == "__main__":
    unittest.main()
