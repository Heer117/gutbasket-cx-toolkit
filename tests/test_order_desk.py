"""Unit and API tests for Order Desk (Part C) covering normal and edge cases."""

import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import app as app_module
from order_desk import db, templates


class TestOrderDeskTemplates(unittest.TestCase):
    def test_suggested_replies_for_all_statuses(self):
        base = {
            "customer_name": "Asha R",
            "order_id": "DB10231",
            "courier": "Delhivery",
            "awb": "DL883201",
            "items": "Cold Brew 6-pack x1",
        }
        for status in ("packed", "shipped", "delivered", "returned"):
            reply = templates.build_suggested_reply({**base, "status": status})
            self.assertIn("DB10231", reply)
            self.assertIn("Asha R", reply)

        delayed_reply = templates.build_suggested_reply({**base, "status": "shipped", "is_delayed": True})
        self.assertIn("escalating", delayed_reply.lower())

        missing_reply = templates.build_suggested_reply(None)
        self.assertIn("order id", missing_reply.lower())


class TestOrderDeskDBAndAPI(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.tmp_db = Path(self.tmp_dir.name) / "test_order_desk.db"
        self.db_patch = patch.object(db, "DB_PATH", self.tmp_db)
        self.db_patch.start()
        db.init_db(force_reload=True)

    def tearDown(self):
        self.db_patch.stop()
        self.tmp_dir.cleanup()

    def test_csv_import_preserves_sample_rows_and_counts(self):
        stats = db.get_stats()
        self.assertEqual(stats["total_orders"], 1000)
        self.assertGreaterEqual(stats["open_tickets"], 18)

        for oid in ("DB10231", "DB10232", "DB10233", "DB10234"):
            res = db.search_orders(oid)
            self.assertTrue(any(o["order_id"] == oid for o in res["orders"]), f"Missing {oid}")

    def test_search_by_phone_order_id_awb_and_edge_cases(self):
        # Phone search returns all customer orders newest first
        by_phone = db.search_orders("9876500011")
        self.assertEqual([o["order_id"] for o in by_phone["orders"]], ["DB10233", "DB10231"])

        # Case-insensitive order ID & AWB search
        by_oid = db.search_orders("db10232")
        self.assertEqual(by_oid["orders"][0]["customer_name"], "Rohit K")

        by_awb = db.search_orders("dl883355")
        self.assertEqual(by_awb["orders"][0]["order_id"], "DB10234")

        # Empty and unknown queries
        self.assertEqual(db.search_orders("   ")["orders"], [])
        self.assertEqual(db.search_orders("ZZZ999999")["orders"], [])

    def test_delayed_shipment_threshold_logic(self):
        now = datetime(2026, 12, 12, 12, 0, 0)
        old_shipped = {"status": "shipped", "created_at": (now - timedelta(days=8)).isoformat()}
        recent_shipped = {"status": "shipped", "created_at": (now - timedelta(days=3)).isoformat()}
        old_delivered = {"status": "delivered", "created_at": (now - timedelta(days=15)).isoformat()}
        old_packed = {"status": "packed", "created_at": (now - timedelta(days=10)).isoformat()}

        self.assertTrue(db._is_delayed(old_shipped, now))
        self.assertFalse(db._is_delayed(recent_shipped, now))
        self.assertFalse(db._is_delayed(old_delivered, now))
        self.assertFalse(db._is_delayed(old_packed, now))

    def test_open_tickets_flags_and_reply_workflow(self):
        with TestClient(app_module.app) as client:
            resp = client.get("/api/tickets")
            self.assertEqual(resp.status_code, 200)
            tickets = resp.json()["tickets"]
            t501 = next(t for t in tickets if t["ticket_id"] == "T501")
            self.assertTrue(t501["multi_open_tickets"])
            self.assertEqual(t501["latest_order"]["order_id"], "DB10233")

            # Empty reply rejected
            bad = client.post("/api/tickets/T501/reply", json={"reply_text": "   "})
            self.assertEqual(bad.status_code, 400)

            # Unknown ticket rejected
            missing = client.post("/api/tickets/T9999/reply", json={"reply_text": "Hello"})
            self.assertEqual(missing.status_code, 404)

            # Valid reply resolves ticket and decrements open count
            before_open = client.get("/api/stats").json()["open_tickets"]
            ok = client.post("/api/tickets/T501/reply", json={"reply_text": "Edited support reply"})
            self.assertEqual(ok.status_code, 200)
            self.assertEqual(ok.json()["ticket"]["status"], "closed")
            after_open = client.get("/api/stats").json()["open_tickets"]
            self.assertEqual(after_open, before_open - 1)


if __name__ == "__main__":
    unittest.main()
