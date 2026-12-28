from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import unittest
from build_long_run import run, interpolate_benchmarks, read_csv, DATA

class LongRunReconstructionTests(unittest.TestCase):
    def test_annual_history_has_unique_years(self):
        result=run(horizon=5)
        years=[r["year"] for r in result["history"]]
        self.assertEqual(years,list(range(1721,years[-1]+1)))
        self.assertEqual(sum(r["data_class"]=="benchmark" for r in result["history"]),17)
        self.assertEqual(sum(r["data_class"]=="wdi_growth_linked" for r in result["history"]),result["wdi_growth_linked_rows"])
        self.assertEqual(sum(r["data_class"]=="wdi_growth_benchmark_constrained" for r in result["history"]),36)
        self.assertEqual(sum(r["data_class"]=="appendix1_annual_estimate" for r in result["history"]),51)
        annual_1885=next(r for r in result["history"] if r["year"]==1885)
        self.assertEqual(annual_1885["data_class"],"appendix1_annual_estimate")
        self.assertAlmostEqual(annual_1885["gdp_per_capita_1990_intl_usd"],1087)
        self.assertAlmostEqual(annual_1885["population_million"],38.23)
        self.assertEqual(next(r for r in result["history"] if r["year"]==1890)["data_class"],"benchmark")
        self.assertEqual(next(r for r in result["history"] if r["year"]==1970)["data_class"],"benchmark")
        self.assertEqual(next(r for r in result["history"] if r["year"]==1980)["data_class"],"benchmark")
        self.assertGreaterEqual(years[-1],2025)

    def test_benchmark_levels(self):
        result=run(horizon=5)
        first=result["history"][0]
        benchmark_2010=next(r for r in result["history"] if r["year"]==2010)
        self.assertAlmostEqual(first["gdp_per_capita_1990_intl_usd"],676)
        self.assertAlmostEqual(benchmark_2010["gdp_per_capita_1990_intl_usd"],21990)
        self.assertAlmostEqual(benchmark_2010["population_million"],128.1)
        final=result["history"][-1]
        self.assertGreaterEqual(final["year"],2025)
        self.assertEqual(final["data_class"],"wdi_growth_linked")
        self.assertGreater(final["population_million"],100)

    def test_appendix1_historical_growth_accounting_panel(self):
        result=run(horizon=5)
        self.assertEqual(result["appendix1_factor_period"][0],1885)
        self.assertEqual(result["appendix1_factor_period"][1],1940)
        self.assertGreaterEqual(result["appendix1_factor_diagnostic_rows"],50)
        self.assertEqual(result["appendix1_factor_diagnostics"][0]["year"],1886)
        self.assertEqual(result["appendix1_factor_diagnostics"][-1]["year"],1940)

    def test_jip_wdi_sna_growth_bridge_diagnostics(self):
        result=run(horizon=5)
        rows=result["growth_bridge_diagnostics"]
        self.assertEqual(result["growth_bridge_diagnostic_rows"],46)
        self.assertEqual(sum(r["comparison"]=="JIP2015_period_vs_WDI" for r in rows),8)
        self.assertEqual(sum(r["comparison"]=="JIP2026_annual_vs_WDI" for r in rows),28)
        self.assertEqual(sum(r["comparison"]=="SNA_annual_vs_WDI" for r in rows),10)
        last_period=next(r for r in rows if r["comparison"]=="JIP2015_period_vs_WDI" and r["period"]=="2005-12")
        self.assertEqual(last_period["period_end"],2012)
        for row in rows:
            self.assertAlmostEqual(row["difference_pp"],row["reference_growth_pct"]-row["wdi_growth_pct"],places=10)

    def test_jip_wdi_sna_growth_bridge_diagnostics(self):
        result=run(horizon=5)
        rows=result["growth_bridge_diagnostics"]
        self.assertEqual(result["growth_bridge_diagnostic_rows"],46)
        self.assertEqual(sum(r["comparison"]=="JIP2015_period_vs_WDI" for r in rows),8)
        self.assertEqual(sum(r["comparison"]=="JIP2026_annual_vs_WDI" for r in rows),28)
        self.assertEqual(sum(r["comparison"]=="SNA_annual_vs_WDI" for r in rows),10)
        last_period=next(r for r in rows if r["comparison"]=="JIP2015_period_vs_WDI" and r["period"]=="2005-12")
        self.assertEqual(last_period["period_end"],2012)
        for row in rows:
            self.assertAlmostEqual(row["difference_pp"],row["reference_growth_pct"]-row["wdi_growth_pct"],places=10)

    def test_quarterly_sna_bridge_is_anchored_to_2025_annual_index(self):
        result=run(horizon=5)
        rows=result["quarterly_sna_bridge"]
        self.assertEqual(len(rows),47)
        self.assertEqual(rows[0]["quarter"],"2015-Q1")
        self.assertEqual(rows[-1]["quarter"],"2026-Q3")
        annual_2025=next(r["real_gdp_million_1990_intl_usd"] for r in result["history"] if r["year"]==2025)
        q2025=[r["real_gdp_index_million_1990_intl_usd_equivalent"] for r in rows if r["year"]==2025]
        self.assertAlmostEqual(sum(q2025)/4,annual_2025,places=6)
        self.assertEqual(rows[-1]["qoq_growth_pct"],-0.2)
        self.assertEqual(rows[-1]["data_class"],"sna_quarterly_growth_linked")

    def test_growth_accounting_panel(self):
        result=run(horizon=5)
        self.assertEqual(result["factor_diagnostic_rows"],33)
        self.assertEqual(result["factor_diagnostics"][0]["year"],1938)
        self.assertEqual(result["factor_diagnostics"][-1]["year"],1970)

    def test_jip_growth_accounting_panel(self):
        result=run(horizon=5)
        self.assertEqual(result["jip_factor_diagnostic_rows"],28)
        self.assertEqual(result["jip_factor_period"][0],1994)
        self.assertGreaterEqual(result["jip_factor_period"][1],2023)
        self.assertEqual(result["jip_factor_diagnostics"][0]["year"],1995)
        self.assertGreater(result["jip_factor_diagnostics"][0]["labour_share"],0.6)
        self.assertLess(result["jip_factor_diagnostics"][0]["capital_share"],0.4)
        self.assertGreaterEqual(result["jip_factor_diagnostics"][-1]["year"],2022)
        self.assertEqual(result["jip_factor_diagnostic_rows"],result["jip_factor_diagnostics"][-1]["year"]-1994)
        self.assertLess(max(abs(r["accounting_residual_pp"]) for r in result["jip_factor_diagnostics"]),0.05)
        partial=result["jip_latest_partial"]
        self.assertEqual(partial["year"],result["jip_factor_period"][1])
        self.assertGreater(partial["real_value_added_million_yen_2015"],500000000)
        self.assertIn(partial["capital_input_available"],(True,False))

    def test_jip2015_annual_indices_and_period_growth_accounting(self):
        result=run(horizon=5)
        self.assertEqual(result["jip2015_factor_index_rows"],43)
        self.assertEqual(result["jip2015_factor_indices"][0]["year"],1970)
        self.assertEqual(result["jip2015_factor_indices"][-1]["year"],2012)
        self.assertEqual(result["jip2015_growth_accounting_period_rows"],8)
        periods=result["jip2015_growth_accounting_periods"]
        self.assertEqual(periods[0]["period"],"1970-75")
        self.assertEqual(periods[4]["period"],"1990-95")
        self.assertLess(max(abs(r["accounting_residual_pp"]) for r in periods),0.05)

    def test_population_base_is_official_age_sex_cohorts(self):
        import json
        base=json.loads((ROOT/"data/processed/population_base.json").read_text(encoding="utf-8"))
        self.assertEqual(base["reference_date"],"2026-07-01")
        self.assertEqual(len(base["age_sex"]),21)
        self.assertGreater(sum(x["male_million"]+x["female_million"] for x in base["age_sex"]),122)
        self.assertLess(sum(x["male_million"]+x["female_million"] for x in base["age_sex"]),123)

    def test_forecast_is_conditional_and_extends(self):
        result=run(horizon=5)
        self.assertEqual([r["year"] for r in result["forecast"]],list(range(result["forecast_base_year"]+1,result["forecast_base_year"]+6)))
        self.assertTrue(all(r["scenario"]=="conditional" for r in result["forecast"]))
        self.assertLess(result["forecast"][-1]["population_million"],result["forecast"][0]["population_million"])
        self.assertIn("children_million", result["forecast"][-1])
        self.assertIn("working_age_million", result["forecast"][-1])
        self.assertIn("elderly_million", result["forecast"][-1])
        self.assertGreater(result["forecast"][-1]["population_million"], 0)
        self.assertIn("working_age_million", result["forecast"][-1])
        self.assertIn("elderly_million", result["forecast"][-1])
        self.assertAlmostEqual(result["forecast"][-1]["population_million"], sum(result["forecast"][-1][k] for k in ("children_million", "working_age_million", "elderly_million")), places=8)

if __name__=="__main__":
    unittest.main()
