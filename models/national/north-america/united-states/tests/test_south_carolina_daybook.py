import csv
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def read_rows(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


class SouthCarolinaDaybookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read_rows("south_carolina_merchant_daybook_transactions.csv")
        cls.inventory = {r["record_id"]: r for r in read_rows("colonial_archival_record_inventory.csv")}

    def test_daybook_rows_are_well_formed_and_validation_only(self):
        with (DATA / "south_carolina_merchant_daybook_transactions.csv").open(
                encoding="utf-8-sig", newline="") as f:
            raw = list(csv.reader(f))
        self.assertTrue(all(len(row) == len(raw[0]) for row in raw))
        self.assertEqual(len(self.rows), 7)
        self.assertTrue(all(r["model_use"] == "validation_only" for r in self.rows))
        self.assertTrue(all(r["source_id"] == "JAMES_POYAS_DAYBOOK_1760_1765" for r in self.rows))

    def test_enslaved_customer_purchases_preserve_quantities_without_invented_prices(self):
        dina = next(r for r in self.rows if r["entry_id"] == "SC_POYAS_DINA_COFFEE_1760")
        files = next(r for r in self.rows if r["entry_id"] == "SC_POYAS_UNNAMED_FILES_1760")
        self.assertEqual((dina["quantity"], dina["unit"], dina["person_count"]), ("2", "pounds", "1"))
        self.assertEqual((files["quantity"], files["unit"], files["person_count"]), ("12", "files", "1"))
        self.assertEqual(dina["amount"], "")
        self.assertEqual(files["amount"], "")

    def test_goods_supplied_for_two_enslaved_girls_are_separate_physical_inputs(self):
        blankets = next(r for r in self.rows if r["entry_id"] == "SC_POYAS_HORRY_BLANKETS_1760")
        linen = next(r for r in self.rows if r["entry_id"] == "SC_POYAS_HORRY_LINEN_1760")
        tailoring = next(r for r in self.rows if r["entry_id"] == "SC_POYAS_HORRY_TAILORING_1760")
        self.assertEqual((blankets["quantity"], blankets["unit"]), ("2", "blankets"))
        self.assertEqual((linen["quantity"], linen["unit"]), ("10", "yards"))
        self.assertEqual(tailoring["person_count"], "2")
        self.assertEqual(tailoring["amount"], "")

    def test_person_sale_and_hire_out_prices_are_not_treated_as_output(self):
        sale = next(r for r in self.rows if r["entry_id"] == "SC_POYAS_PRINCE_SALE_1763")
        hire = next(r for r in self.rows if r["entry_id"] == "SC_POYAS_PRIMUS_HIRE_1764")
        self.assertEqual((sale["amount"], sale["currency"]), ("350", "£ (currency basis unspecified)"))
        self.assertEqual((hire["amount"], hire["currency"]), ("50", "£ (currency basis unspecified)"))
        self.assertEqual(sale["model_use"], "validation_only")
        self.assertEqual(hire["model_use"], "validation_only")
        self.assertEqual(sale["enslaved_person_days"], "")
        self.assertEqual(hire["work_days"], "")

    def test_plantation_linked_account_books_are_catalogued_with_transcription_limits(self):
        self.assertIn("SC_HENRY_LAURENS_ACCOUNT_BOOK", self.inventory)
        self.assertIn("SC_JOHN_CORDES_ESTATE_BOOK", self.inventory)
        self.assertIn("SC_PHILIP_PORCHER_ACCOUNT_BOOK", self.inventory)
        self.assertIn("pages missing or damaged", self.inventory["SC_HENRY_LAURENS_ACCOUNT_BOOK"]["access_status"])
        self.assertIn("outside the 1650-1774 baseline", self.inventory["SC_PHILIP_PORCHER_ACCOUNT_BOOK"]["limitations"])


if __name__ == "__main__":
    unittest.main()
