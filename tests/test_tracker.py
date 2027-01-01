"""Tests for tracker.py — run with: python3 -m unittest discover -s tests"""

import json
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import tracker  # noqa: E402


class TrackerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name) / "data.json"

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_then_list_round_trip(self):
        expiry = (date.today() + timedelta(days=29)).isoformat()
        rc = tracker.main(["add", "Example Cloud", "--expires", expiry,
                           "--cost-after", "3.00", "--file", str(self.data)])
        self.assertEqual(rc, 0)
        items = json.loads(self.data.read_text(encoding="utf-8"))
        self.assertEqual(items[0]["name"], "Example Cloud")
        self.assertEqual(items[0]["cost_after"], 3.0)
        self.assertEqual(tracker.main(["list", "--file", str(self.data)]), 0)

    def test_file_flag_before_subcommand_still_works(self):
        rc = tracker.main(["--file", str(self.data), "list"])
        self.assertEqual(rc, 0)

    def test_check_flags_soon_and_expired(self):
        soon = (date.today() + timedelta(days=3)).isoformat()
        past = (date.today() - timedelta(days=1)).isoformat()
        tracker.main(["add", "Soon", "--expires", soon, "--file", str(self.data)])
        tracker.main(["add", "Past", "--expires", past, "--file", str(self.data)])
        # Non-zero exit so cron/scripts can alert.
        self.assertEqual(tracker.main(["check", "--days", "7", "--file", str(self.data)]), 1)

    def test_check_quiet_when_nothing_due(self):
        far = (date.today() + timedelta(days=90)).isoformat()
        tracker.main(["add", "Far", "--expires", far, "--file", str(self.data)])
        self.assertEqual(tracker.main(["check", "--days", "7", "--file", str(self.data)]), 0)

    def test_bad_date_rejected(self):
        rc = tracker.main(["add", "Bad", "--expires", "19/01/2027", "--file", str(self.data)])
        self.assertEqual(rc, 2)
        self.assertFalse(self.data.exists())


if __name__ == "__main__":
    unittest.main()
