import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_archival_microdata import main, read


class ArchivalMicrodataTests(unittest.TestCase):
    def test_source_templates_have_no_fabricated_rows(self):
        self.assertEqual(read("south_carolina_plantation_ledger_entries.csv"), [])
        self.assertEqual(read("new_york_naval_office_entries.csv"), [])

    def test_virginia_register_keeps_finding_aids_distinct_from_transcriptions(self):
        rows = read("virginia_county_tithable_register.csv")
        self.assertGreaterEqual(len(rows), 6)
        self.assertTrue(all(r["transcription_status"] == "not_transcribed" for r in rows))
        self.assertTrue(all(r["quantitative_rows_transcribed"] == "0" for r in rows))

    def test_new_york_published_annual_flows_are_loaded_as_non_original_aggregate(self):
        rows = read("colonial_new_york_slave_trade_flows.csv")
        self.assertGreaterEqual(len(rows), 35)
        self.assertTrue(all(r["data_class"] == "published_aggregate_series_not_original_naval_office_manifest" for r in rows))
        by_year = {r["year"]: r for r in rows}
        self.assertEqual(by_year["1718"]["enslaved_persons_imported_total"], "517")
        self.assertEqual(by_year["1721"]["enslaved_persons_exported_from_new_york"], "4")
        self.assertNotIn("1713", by_year)  # missing year is not silently filled with zero
    def test_pipeline_emits_empty_bridge_until_ledger_entries_are_transcribed(self):
        result = main()
        self.assertEqual(result["gdp_value_added_bridge_rows"], 0)
        bridge = ROOT / "data" / "colonial_archival_gdp_value_added_bridge.csv"
        with bridge.open(encoding="utf-8", newline="") as f:
            self.assertEqual(list(csv.DictReader(f)), [])


if __name__ == "__main__":
    unittest.main()
