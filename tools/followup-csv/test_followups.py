import unittest
from datetime import date
from followups import inspect

class FollowupTests(unittest.TestCase):
    def test_dates_and_closed(self):
        r = inspect([dict(id="A", status="open", due="2026-12-31"),
                     dict(id="B", status="done", due=""),
                     dict(id="C", status="open", due="2027-01-01")], date(2027, 1, 1))
        self.assertEqual([x["state"] for x in r["due"]], ["overdue", "today"])
    def test_invalid_and_duplicate(self):
        r = inspect([dict(id="A", status="open", due="bad"),
                     dict(id="A", status="open", due="2027-01-01")], date(2027, 1, 1))
        self.assertEqual(len(r["errors"]), 2)

if __name__ == "__main__":
    unittest.main()
