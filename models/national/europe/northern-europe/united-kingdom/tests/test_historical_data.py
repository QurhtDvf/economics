import csv, tempfile, unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.ingest_historical_data import territory_for, territory_for_series, price_basis_for, parse_ons_csv
from scripts.build_reconstructed_series import year_value, build_ons_current_price_sector_gva, build_horrell_io, build_io_coefficients

class HistoricalDataTests(unittest.TestCase):
    def test_territorial_breaks(self):
        self.assertEqual(territory_for(1086),"England (Domesday benchmark)")
        self.assertEqual(territory_for(1500),"England")
        self.assertEqual(territory_for(1706),"England")
        self.assertEqual(territory_for(1750),"Great Britain")
        self.assertEqual(territory_for(1850),"United Kingdom of Great Britain and Ireland")
        self.assertEqual(territory_for(2025),"United Kingdom (post-partition)")



    def test_series_specific_geography_and_price_basis(self):
        self.assertEqual(territory_for_series(1700,"Nominal UK GDP at market prices"),"Great Britain (historical UK label)")
        self.assertEqual(territory_for_series(1700,"Nominal GDP of England at market prices"),"England (source-defined)")
        self.assertIn("composite",territory_for_series(1800,"Composite estimate of English and geographically consistent UK real GDP").lower())
        self.assertEqual(price_basis_for("Nominal GDP","£mn"),"current prices")
        self.assertEqual(price_basis_for("Real GDP","£mn, Chained Volume measure, 2013 prices"),"2013 prices / 2013 reference")


    def test_historical_year_parser_includes_domesday_and_preindustrial_years(self):
        self.assertEqual(year_value("1086"),1086)
        self.assertEqual(year_value("1270"),1270)
        self.assertEqual(year_value("1761-1770"),1761)
        self.assertEqual(year_value("2025"),2025)



    def test_1841_input_output_technical_coefficients(self):
        io,accounts=build_horrell_io()
        coeff,coeff4=build_io_coefficients(io,accounts)
        self.assertEqual(len(io),340)
        self.assertEqual(len(coeff),289)
        self.assertEqual(len(coeff4),16)
        for destination in {r["destination_industry"] for r in coeff}:
            rows=[r for r in coeff if r["destination_industry"]==destination]
            total=sum(r["technical_coefficient"] or 0 for r in rows)+rows[0]["value_added_share"]
            self.assertAlmostEqual(total,1.0,places=6)

    def test_ons_current_price_sector_gva_panel(self):
        rows=[]
        build_ons_current_price_sector_gva(rows)
        self.assertEqual(len(rows),255)
        values={(r["variable_id"],r["year"]):float(r["value"]) for r in rows}
        self.assertEqual(values[("ons_gva_current_price_kkd5",2025)],20035.0)
        self.assertEqual(values[("ons_gva_current_price_kkj7",2025)],2250848.0)
        sector_total=sum(values[(f"ons_gva_current_price_{code}",2025)] for code in ("kkd5","kkd7","kke3","kkh7","kkh9","kki3","kkj7"))
        aggregate=values[("ons_gva_current_price_abml",2025)]
        self.assertGreater(sector_total/aggregate,0.99)
        self.assertLess(sector_total/aggregate,1.01)

    def test_union_and_partition_breaks(self):
        self.assertEqual(territory_for(1706),"England")
        self.assertEqual(territory_for(1707),"Great Britain")
        self.assertEqual(territory_for(1801),"United Kingdom of Great Britain and Ireland")
        self.assertEqual(territory_for(1921),"United Kingdom; partition transition")

    def test_ons_parser_preserves_quarter(self):
        payload = b"Title,Test series\nCDID,ABMI\nYear,Quarter,Value\n2024,1,100.5\n2024,2,101.0\n"
        series = {"cdid":"ABMI","id":"gdp","frequency":"quarterly","unit":"index","description":"GDP","url":"https://www.ons.gov.uk/test"}
        rows = parse_ons_csv(payload,series)
        self.assertEqual([r["period"] for r in rows],["2024-Q1","2024-Q2"])


    def test_ons_parser_handles_metadata_prefixed_headerless_csv(self):
        payload = b"Title,Test series\nCDID,ABMI\n1948,468350\n1949,483721\n"
        series = {"cdid":"ABMI","id":"gdp","frequency":"annual","unit":"GBP m CVM SA","description":"GDP","url":"https://www.ons.gov.uk/test"}
        rows = parse_ons_csv(payload,series)
        self.assertEqual([r["year"] for r in rows],[1948,1949])
        self.assertEqual(rows[0]["value"],468350.0)


    def test_ons_headerless_csv_separates_annual_and_quarterly_rows(self):
        payload = b"Title,Test series\nCDID,ABMI\n1948,468350\n1948 Q1,111000\n1948 Q2,112000\n"
        series = {"cdid":"ABMI","id":"gdp","frequency":"quarterly","unit":"GBP m CVM SA","description":"GDP","url":"https://www.ons.gov.uk/test"}
        rows = parse_ons_csv(payload,series)
        self.assertEqual([r["frequency"] for r in rows],["annual","quarterly","quarterly"])
        self.assertEqual([r["period"] for r in rows],["1948","1948-Q1","1948-Q2"])


    def test_ons_parser_preserves_monthly_and_rolling_periods(self):
        payload = b"Title,Test series\nCDID,YBUS\n1984 JUN,814.8\n2026 AUG-OCT,1097.5\n"
        series = {"cdid":"YBUS","id":"hours","frequency":"monthly","unit":"million hours","description":"Actual weekly hours","url":"https://www.ons.gov.uk/test"}
        rows = parse_ons_csv(payload,series)
        self.assertEqual([r["frequency"] for r in rows],["monthly","rolling_3_month"])

    def test_ons_parser_keeps_observed_units_and_status(self):
        payload = b"Title,Test series\nCDID,ABMI\nYear,Value\n2024,100.5\n2025,102.0\n"
        series = {"cdid":"ABMI","id":"gdp","frequency":"annual","unit":"index","description":"GDP","url":"https://www.ons.gov.uk/test"}
        rows = parse_ons_csv(payload,series)
        self.assertEqual([r["year"] for r in rows],[2024,2025])
        self.assertEqual(rows[0]["status"],"observed")
        self.assertEqual(rows[0]["value"],100.5)
        self.assertEqual(rows[0]["unit"],"index")

if __name__ == "__main__":
    unittest.main()
