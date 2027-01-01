import unittest
from compare import compare

class CompareTests(unittest.TestCase):
    def test_changes(self):
        a = [{"id":"1","company":"A","stage":"lead","value":100},
             {"id":"2","company":"B","stage":"won","value":50}]
        b = [{"id":"1","company":"A","stage":"proposal","value":100},
             {"id":"3","company":"C","stage":"won","value":20}]
        result = compare(a,b)
        self.assertEqual(result["added"], ["3"])
        self.assertEqual(result["removed"], ["2"])
        self.assertEqual(result["changed"][0]["id"], "1")
        self.assertEqual(result["weighted_delta"], "20.00")
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):
            compare([], [{"id":"1","company":"A"}]*2)
    def test_no_change(self):
        self.assertEqual(compare([],[])["weighted_delta"], "0.00")

if __name__ == "__main__":
    unittest.main()
