import unittest
import tempfile
from pathlib import Path
import csv
from main import rows, export
class TestPipeline(unittest.TestCase):
    def test_weight(self):
        r=rows([{"id":"1","company":"A","stage":"qualified","value":100}])
        self.assertEqual(r[0]["WeightedValue"],"30.00")
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            rows([{"id":"1","company":"A"},{"id":"1","company":"B"}])
    def test_export(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"out.csv"
            export([{"id":"1","company":"A","value":100}],p)
            with p.open(encoding="utf-8-sig") as f:
                self.assertEqual(next(csv.DictReader(f))["DealId"],"1")
            with self.assertRaises(FileExistsError):
                export([],p)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            rows([{"id":"1","company":"A","value":"NaN"}])
if __name__=="__main__": unittest.main()
