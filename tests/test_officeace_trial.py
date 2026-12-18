import sys
import unittest
from pathlib import Path
from unittest import mock


sys.path.insert(0, str(Path(__file__).resolve().parent))

from _loader import load_script


OA = load_script("officeace_daily_trial", "officeace_daily.py")
ACCOUNT = {
    "note": "fixture",
    "ak": "fixture-ak",
    "sk": "fixture-sk",
    "sts": "fixture-sts",
    "project": "fixture-project",
    "base": "https://example.invalid",
}
TRIAL_SKU = "officeace.personal.package.trial"


def bonus(activity="daily", points=100, current=0):
    return {
        "activity_id": activity,
        "activity_name": activity,
        "points": str(points),
        "current_value": str(current),
    }


def subscription(skus=None, bonuses=None):
    payload = {"bonus_skus": bonuses if bonuses is not None else [bonus()]}
    if skus is not None:
        payload["skus"] = skus
    return payload


class OfficeAceTrialTests(unittest.TestCase):
    def test_trial_sku_state_matrix(self):
        active = subscription(skus=[{"sku_code": TRIAL_SKU, "expired_time": "2099-01-01T00:00:00Z"}])
        expired = subscription(skus=[{"sku_code": TRIAL_SKU, "expired_time": "2020-01-01T00:00:00Z"}])
        missing = subscription(skus=[])
        self.assertEqual("active", OA.trial_sku_state(active))
        self.assertEqual("expired", OA.trial_sku_state(expired))
        self.assertEqual("missing", OA.trial_sku_state(missing))
        self.assertEqual("unknown", OA.trial_sku_state(subscription()))

    def test_claim_trial_package_builds_order_body(self):
        calls = []

        def fake_call(cred, method, path, body=None, extra_headers=None):
            calls.append((method, path, body))
            if method == "GET":
                return {"product_sales_cycles": [{"id": "atomic-1"}]}
            return {"order_id": "ord-1", "status": "PAYING"}

        cred = OA.Credential("ak", "sk", "sts", "project-1")
        with mock.patch.object(OA, "call_agentarts", side_effect=fake_call):
            result = OA.claim_trial_package(cred)
        self.assertTrue(result["ok"])
        self.assertEqual("ord-1", result["order_id"])
        self.assertEqual("GET", calls[0][0])
        self.assertEqual(
            "/v1/skus/%s?is_query_sales_cycle=true&is_query_resource_rating=false" % TRIAL_SKU,
            calls[0][1],
        )
        self.assertEqual("POST", calls[1][0])
        self.assertEqual("/v1/subscription/period", calls[1][1])
        body = calls[1][2]
        self.assertEqual("hws.service.type.agentarts", body["service_type"])
        self.assertEqual(1, body["auto_pay"])
        self.assertEqual(2, body["subscribe_period_type"])
        self.assertEqual(TRIAL_SKU, body["subscribe_sku_info"]["subscribe_sku_code"])
        self.assertEqual("atomic-1", body["subscribe_sku_info"]["subscribe_atomic_product_id"])

    def test_claim_trial_package_requires_project_and_atomic_id(self):
        cred = OA.Credential("ak", "sk", "sts", "")
        self.assertFalse(OA.claim_trial_package(cred)["ok"])
        cred = OA.Credential("ak", "sk", "sts", "project-1")
        with mock.patch.object(OA, "call_agentarts", return_value={"product_sales_cycles": []}):
            result = OA.claim_trial_package(cred)
        self.assertFalse(result["ok"])
        self.assertIn("atomic product id", result["detail"])

    def test_checkin_claims_missing_trial_and_reads_back(self):
        before = subscription(skus=[])
        after = subscription(skus=[])
        latest = subscription(skus=[{"sku_code": TRIAL_SKU, "expired_time": "2099-01-01T00:00:00Z"}])
        with mock.patch.object(
            OA, "fetch_subscription", side_effect=[before, after, latest]
        ) as fetch, mock.patch.object(
            OA, "claim_bonus", return_value={"bonus_skus": []}
        ), mock.patch.object(
            OA, "claim_trial_package", return_value={"ok": True, "order_id": "ord-1"}
        ) as trial, mock.patch.object(OA.time, "sleep"), mock.patch.object(OA, "log"):
            ok, message = OA.checkin(ACCOUNT)
        self.assertTrue(ok)
        self.assertIn("免费体验版已开通", message)
        self.assertEqual(3, fetch.call_count)
        trial.assert_called_once()

    def test_checkin_trial_claim_failure_is_reported_but_not_fatal(self):
        state = subscription(skus=[])
        with mock.patch.object(
            OA, "fetch_subscription", side_effect=[state, state]
        ), mock.patch.object(
            OA, "claim_bonus", return_value={"bonus_skus": []}
        ), mock.patch.object(
            OA, "claim_trial_package",
            return_value={"ok": False, "detail": "trial 下单失败：HTTP 500"},
        ), mock.patch.object(OA, "log"):
            ok, message = OA.checkin(ACCOUNT)
        self.assertTrue(ok)
        self.assertIn("免费体验版未开通", message)
        self.assertIn("HTTP 500", message)

    def test_checkin_skips_trial_when_sku_state_active_or_unknown(self):
        for state in (
            subscription(skus=[{"sku_code": TRIAL_SKU, "expired_time": "2099-01-01T00:00:00Z"}]),
            subscription(),
        ):
            with mock.patch.object(
                OA, "fetch_subscription", side_effect=[state, state]
            ), mock.patch.object(
                OA, "claim_bonus", return_value={"bonus_skus": []}
            ), mock.patch.object(OA, "claim_trial_package") as trial, mock.patch.object(OA, "log"):
                ok, message = OA.checkin(ACCOUNT)
            self.assertTrue(ok)
            trial.assert_not_called()
            self.assertNotIn("免费体验版", message)


if __name__ == "__main__":
    unittest.main()
