#!/usr/bin/env python3
"""End-to-end test: builds a fresh sample database, runs yelp_app.py and types
into its menu, then checks the output of every feature.

    python test_app.py
"""

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import db          # noqa: E402
import setup_db    # noqa: E402

AVA = "usrAvaDemo000000000001"
GRACE = "usrGraceDemo0000000007"
DINER = "bizRiverviewDiner00008"


def run_app(db_path, lines):
    env = dict(os.environ, YELP_DB_PATH=db_path, PYTHONIOENCODING="utf-8")
    env.pop("YELP_DB_HOST", None)
    result = subprocess.run(
        [sys.executable, os.path.join(HERE, "yelp_app.py")],
        input="\n".join(lines) + "\n", capture_output=True, text=True, env=env, timeout=60,
    )
    return result.stdout + result.stderr


class TranslateTest(unittest.TestCase):
    def test_sql_server_bits_become_sqlite(self):
        self.assertEqual(
            db.translate("SELECT * FROM dbo.Review WHERE user_id = %s AND date < GETDATE()"),
            "SELECT * FROM Review WHERE user_id = ? AND date < datetime('now', 'localtime')",
        )


class AppTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp.name, "yelp.db")
        setup_db.build(self.db_path, reset=True)

    def tearDown(self):
        self.tmp.cleanup()

    def test_login_rejects_unknown_user(self):
        out = run_app(self.db_path, ["nobody", AVA, "8"])
        self.assertIn("Invalid User ID", out)
        self.assertIn("Welcome, Ava!", out)
        self.assertIn("Goodbye!", out)

    def test_search_business_filters_and_sorts(self):
        out = run_app(self.db_path, [AVA, "1", "4", "vancouver", "", "3", "8"])
        self.assertIn("North Shore Bakery", out)       # 5 stars, North Vancouver
        self.assertIn("Blue Heron Cafe", out)          # 4.5 stars, Vancouver
        self.assertNotIn("Granville Street Tacos", out)  # 3 stars
        self.assertNotIn("Burnaby Bike Shop", out)     # wrong city
        self.assertLess(out.index("North Shore Bakery"), out.index("Blue Heron Cafe"))  # stars DESC

    def test_search_business_is_safe_from_sql_injection(self):
        out = run_app(self.db_path, [AVA, "1", "1", "", "' OR 1=1 --", "1", "8"])
        self.assertIn("No businesses found", out)

    def test_search_users(self):
        out = run_app(self.db_path, [AVA, "2", "", "3", "4", "8"])
        self.assertIn("Name: Grace", out)   # 3 reviews, 4.33 average
        self.assertNotIn("Name: Ben", out)  # only 2 reviews

    def test_make_friend_and_list_friends(self):
        out = run_app(self.db_path, [AVA, "3", GRACE, "3", GRACE, "4", "8"])
        self.assertIn("You are now friends with Grace!", out)
        self.assertIn("You are already friends with this user.", out)
        for name in ("Chloe", "Emma", "Grace"):
            self.assertIn(f"Name: {name}", out)

    def test_review_updates_business_through_trigger(self):
        # The diner starts with reviews of 2 and 3 stars (2.5 average).
        # A 5 star review makes the average 3.33, which rounds to 3.5 stars.
        out = run_app(self.db_path, [AVA, "5", DINER, "9", "5", "6", DINER, "7", AVA, "8"])
        self.assertIn("Stars must be an integer between 1 and 5", out)
        self.assertIn("Review submitted successfully for business 'Riverview Diner'", out)
        self.assertIn("Updated Business Info: Stars = 3.5, Review Count = 3", out)
        self.assertIn("Total Number of Reviews: 3", out)  # business reviews
        self.assertIn("Total Number of Reviews: 4", out)  # Ava's reviews, 3 + the new one

    def test_bad_ids_are_rejected(self):
        out = run_app(self.db_path, [AVA, "3", "nope", "5", "nope", "6", "nope", "7", "nope", "8"])
        self.assertIn("User ID not found", out)
        self.assertIn("Invalid Business ID", out)
        self.assertIn("Invalid User ID. No such user exists.", out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
