import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts"))
from colonial_integrated_model import main as build_integrated_model
from colonial_13_colony_accounts import main as build_13_colony_accounts

def read_rows(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

class ColonialLaborModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.counts = build_integrated_model()
        cls.colony_account_counts = build_13_colony_accounts()
        cls.rows = read_rows("colonial_labor_force_reconstruction.csv")
        cls.status = read_rows("colonial_population_status_reconstruction.csv")
        cls.gdp = read_rows("colonial_gdp_labor_model.csv")
        cls.colony_status = read_rows("colonial_colony_legal_status_reconstruction.csv")
        cls.colony_population = read_rows("colonial_annual_population_by_colony.csv")
        cls.evidence = read_rows("colonial_colony_legal_status_evidence.csv")
        cls.reconciliation = read_rows("colonial_legal_status_reconciliation.csv")

    def test_integrated_panel_covers_three_regions_annually(self):
        self.assertEqual(self.counts["labor"], len(self.rows))
        keys = {(r["year"], r["region"]) for r in self.rows}
        self.assertEqual({r["region"] for r in self.rows},
                         {"New England", "Middle Colonies", "South Atlantic"})
        self.assertEqual({int(r["year"]) for r in self.rows}, set(range(1650, 1775)))
        for key in keys:
            scenarios = [r["scenario"] for r in self.rows
                         if (r["year"], r["region"]) == key]
            self.assertEqual(set(scenarios), {"low", "base", "high"})

    def test_population_labor_sex_and_sector_accounting(self):
        for r in self.rows:
            pop = int(r["population_persons"])
            nonens = int(r["nonenslaved_population_persons_model"])
            enslaved = int(r["enslaved_population_persons_model"])
            free_lf = int(r["nonenslaved_labor_force_persons"])
            enslaved_lf = int(r["enslaved_labor_force_persons"])
            total_lf = int(r["total_labor_force_persons"])
            self.assertEqual(nonens + enslaved, pop)
            self.assertEqual(free_lf + enslaved_lf, total_lf)
            self.assertEqual(int(r["male_labor_force_persons_model"])
                             + int(r["female_labor_force_persons_model"]), total_lf)
            self.assertEqual(int(r["agriculture_workers_model"])
                             + int(r["craft_manufacturing_workers_model"])
                             + int(r["trade_services_workers_model"]), total_lf)
            self.assertLessEqual(total_lf, pop)

    def test_occupation_shares_sum_to_one(self):
        for r in self.rows:
            shares = (float(r["agriculture_labor_share_model"])
                      + float(r["craft_manufacturing_labor_share_model"])
                      + float(r["trade_services_labor_share_model"]))
            self.assertAlmostEqual(shares, 1.0, places=5)

    def test_age_and_sex_evidence_is_used_without_claiming_full_coverage(self):
        self.assertTrue(any("New_York" in r["age_input_class"] for r in self.rows))
        self.assertTrue(any("Rhode_Island" in r["sex_input_class"] for r in self.rows))
        self.assertTrue(any("assumed_equal_sex_ratio" in r["sex_input_class"] for r in self.rows))
        self.assertTrue(all(float(r["male_participation_relative_weight"]) == 1.25
                            and float(r["female_participation_relative_weight"]) == .75
                            for r in self.rows))

    def test_scenarios_are_explicitly_model_estimates(self):
        self.assertTrue(all(r["labor_input_class"] in
                            {"published_1774_labor_force", "modeled_from_1774_rates_and_age"}
                            for r in self.rows))
        self.assertTrue(all(r["legal_status_data_class"] in
                            {"colony_level_direct_and_proxy_estimates_aggregated", "colony_specific_black_population_proxy_backcast"}
                            for r in self.status))

    def test_scenario_order_is_monotonic_for_labor_supply(self):
        groups = {}
        for r in self.rows:
            groups.setdefault((r["year"], r["region"]), {})[r["scenario"]] = int(r["total_labor_force_persons"])
        for values in groups.values():
            self.assertLessEqual(values["low"], values["base"])
            self.assertLessEqual(values["base"], values["high"])

    def test_1774_population_and_labor_force_match_published_anchors(self):
        anchors = read_rows("colonial_labor_income_1774.csv")
        for anchor in [r for r in anchors if r["region"] in
                       {"New England", "Middle Colonies", "South Atlantic"}]:
            r = next(x for x in self.rows if x["year"] == "1774"
                     and x["region"] == anchor["region"] and x["scenario"] == "base")
            self.assertEqual(int(r["population_persons"]), int(anchor["population_total_persons"]))
            self.assertEqual(int(r["nonenslaved_population_persons_model"])
                             + int(r["enslaved_population_persons_model"]),
                             int(anchor["population_total_persons"]))
            self.assertEqual(int(r["total_labor_force_persons"]), int(anchor["total_labor_force_persons"]))
            if anchor["region"] != "New England":
                self.assertEqual(int(r["nonenslaved_population_persons_model"]), int(anchor["population_free_persons"]))
                self.assertEqual(int(r["enslaved_population_persons_model"]), int(anchor["enslaved_population_persons"]))

    def test_1774_colony_status_direct_anchors_override_conflicting_regional_benchmark(self):
        self.assertEqual(len(self.reconciliation), 3)
        ne = next(r for r in self.reconciliation if r["region"] == "New England")
        self.assertGreater(int(ne["difference_persons"]), 0)
        self.assertEqual(ne["regional_benchmark_conflict"], "true")
        self.assertAlmostEqual(float(ne["enslaved_to_black_population_ratio"]),
                               int(ne["colony_estimate_enslaved_population"])
                               / int(ne["regional_black_population_1774"]), places=6)
        self.assertIn("Connecticut's 1774 census count", ne["method_note"])
        for region in ("Middle Colonies", "South Atlantic"):
            r = next(x for x in self.reconciliation if x["region"] == region)
            self.assertEqual(int(r["difference_persons"]), 0)
            self.assertEqual(r["regional_benchmark_conflict"], "false")
        self.assertTrue(all(0 < float(r["enslaved_to_black_population_ratio"]) <= 1
                            for r in self.reconciliation))
        for r in [x for x in self.colony_status
                  if x["year"] == "1774" and x["scenario"] == "base"
                  and x["black_population_persons_weight"] != ""]:
            self.assertLessEqual(int(r["enslaved_population_persons_model"]),
                                 int(r["black_population_persons_weight"]))

    def test_connecticut_direct_1774_census_and_massachusetts_1754_adult_floor_are_used(self):
        ct = next(r for r in self.colony_status if r["colony"] == "Connecticut"
                  and r["year"] == "1774" and r["scenario"] == "base")
        self.assertEqual(int(ct["enslaved_population_persons_model"]), 5098)
        self.assertEqual(ct["status_data_class"], "colony_census_interpreted_as_enslaved")
        self.assertEqual(ct["direct_colony_status_observation"], "false")
        self.assertEqual(ct["colony_census_population_anchor"], "true")
        self.assertEqual(int(ct["black_population_persons_weight"]), 5101)
        self.assertIn("5,101", ct["method_note"])
        self.assertIn("three-person difference", ct["method_note"])
        ct_race = next(r for r in read_rows("colonial_population_by_race.csv")
                       if r["year"] == "1774" and r["colony"] == "Connecticut")
        self.assertEqual(int(ct_race["black_population_persons"]), 5101)
        ct_race_evidence = next(r for r in read_rows("colonial_colony_legal_status_evidence.csv")
                                if r["source_id"] == "HSUS_Z24_CONNECTICUT_1774_NEGRO_TOTAL")
        self.assertEqual(ct_race_evidence["count_type"], "black_population_not_legal_status")
        ct_observation = next(r for r in read_rows("colonial_legal_status_observations.csv")
                              if r["year"] == "1774" and r["geography"] == "Connecticut")
        self.assertEqual(ct_observation["race_status_cross_tab_observed"], "0")
        self.assertIn("not themselves a full legal-status cross-tab", ct_observation["source_note"])
        ma = [r for r in self.colony_status if r["colony"] == "Massachusetts"
              and r["year"] in {"1754", "1774"} and r["scenario"] in {"low", "base"}]
        self.assertTrue(ma)
        self.assertTrue(all(int(r["enslaved_population_persons_model"]) >= 2720 for r in ma))
        self.assertTrue(all(r["status_data_class"] == "direct_adult_enslaved_lower_bound_carried_forward"
                            for r in ma))
        self.assertTrue(all(int(r["observed_enslaved_adults_16_plus_lower_bound"]) == 2720
                            for r in ma))
        evidence = read_rows("colonial_colony_legal_status_evidence.csv")
        ma_1654 = next(r for r in evidence if r["source_id"] == "MASSACHUSETTS_1654_TOTAL_ESTIMATE")
        ma_1754 = next(r for r in evidence if r["source_id"] == "MASSACHUSETTS_1754_TOTAL_ESTIMATE")
        self.assertEqual(int(ma_1654["count_estimate_persons"]), 4489)
        self.assertEqual(int(ma_1754["count_estimate_persons"]), 3623)
        ma_adult = next(r for r in evidence if r["source_id"] == "MASSACHUSETTS_1754_PRESERVED_119_TOWN_RETURNS")
        ma_alt = next(r for r in evidence if r["source_id"] == "MASSACHUSETTS_1754_BOWDITCH_ALTERNATIVE")
        ma_conflict = next(r for r in evidence if r["source_id"] == "MASSACHUSETTS_1754_1890_SECONDARY_CLAIM")
        self.assertEqual(int(ma_adult["count_estimate_persons"]), 2720)
        self.assertEqual(int(ma_alt["count_estimate_persons"]), 2570)
        self.assertEqual(int(ma_conflict["count_estimate_persons"]), 4489)

    def test_colony_population_allocations_reconcile_to_regional_totals(self):
        regional = read_rows("colonial_population_by_region_annual.csv")
        sums = {}
        for r in self.colony_population:
            k = (r["year"], r["region"])
            sums[k] = sums.get(k, 0) + int(r["population_persons"])
        for r in regional:
            k = (r["year"], r["region"])
            self.assertEqual(sums[k], int(r["total_population_persons"]))
        self.assertTrue(all("LINDERT_WILLIAMSON_2014_TABLE1" in r["population_source_id"]
                            for r in self.colony_population if r["year"] == "1774"))

    def test_maryland_census_population_anchors_enter_colony_population_panel(self):
        for year, population in [("1700", 34172), ("1704", 36128),
                                 ("1710", 43683), ("1712", 45784),
                                 ("1755", 153505)]:
            r = next(x for x in self.colony_population
                     if x["colony_or_historical_unit"] == "Maryland"
                     and x["year"] == year)
            self.assertEqual(int(r["population_persons"]), population)
            self.assertEqual(r["population_data_class"],
                             "direct_colonial_census" if year == "1755"
                             else "published_census_reconstruction")

    def test_maryland_1704_archival_synthesis_anchor_is_used(self):
        r = next(x for x in self.colony_status if x["colony"] == "Maryland"
                 and x["year"] == "1704" and x["scenario"] == "base")
        self.assertEqual(int(r["enslaved_population_persons_model"]), 5659)
        self.assertEqual(int(r["population_persons"]), 36128)
        self.assertEqual(r["status_data_class"], "published_colonial_census_anchor")

    def test_1774_gdp_is_exactly_calibrated_to_stated_benchmark(self):
        for r in [x for x in self.gdp if x["year"] == "1774"]:
            self.assertEqual(float(r["real_gdp_per_capita_2003_usd_model"]), 1430.0)
            self.assertEqual(int(r["real_gdp_2003_usd_model"]),
                             int(r["population_persons"]) * 1430)


    def test_colony_level_status_panel_is_complete_and_balanced(self):
        self.assertEqual(self.counts["colony_legal_status"], len(self.colony_status))
        self.assertEqual({int(r["year"]) for r in self.colony_status}, set(range(1650, 1775)))
        self.assertEqual({r["scenario"] for r in self.colony_status}, {"low", "base", "high"})
        for r in self.colony_status:
            self.assertEqual(int(r["population_persons"]),
                             int(r["enslaved_population_persons_model"])
                             + int(r["nonenslaved_population_persons_model"]))
            self.assertLessEqual(int(r["enslaved_population_persons_model"]),
                                 int(r["population_persons"]))

    def test_direct_maryland_anchor_and_published_colony_anchors_are_distinguished(self):
        md = [r for r in self.colony_status if r["colony"] == "Maryland"
              and r["year"] == "1755" and r["scenario"] == "base"]
        self.assertEqual(len(md), 1)
        self.assertEqual(int(md[0]["enslaved_population_persons_model"]), 43495)
        self.assertEqual(md[0]["status_data_class"], "direct_colonial_census")
        anchors = {(r["year"], r["colony"]): int(r["count_estimate_persons"])
                   for r in self.evidence if r["geography"] == "colony"
                   and r["count_type"] == "enslaved_population"
                   and r["count_estimate_persons"] != ""}
        self.assertEqual(anchors[("1704", "Maryland")], 5659)
        self.assertEqual(anchors[("1755", "Maryland")], 43495)
        race = read_rows("colonial_population_by_race.csv")
        black = {(r["year"], r["colony"]): int(r["black_population_persons"]) for r in race}
        self.assertEqual(black[("1770", "Virginia")], 187600)
        self.assertEqual(black[("1770", "Maryland")], 63818)
        self.assertAlmostEqual(black[("1770", "Virginia")] + black[("1770", "Maryland")],
                               251400, delta=50)
        self.assertTrue(all(r["count_type"] == "black_population_not_legal_status"
                            for r in self.evidence if r["year"] in {"1750", "1770"}
                            and r["geography"] == "colony"))

    def test_georgia_1770_source_denominator_conflict_is_explicit(self):
        r = next(x for x in self.colony_population
                 if x["colony_or_historical_unit"] == "Georgia" and x["year"] == "1770")
        self.assertEqual(int(r["population_persons"]), 33333)
        self.assertEqual(r["population_data_class"],
                         "derived_denominator_from_published_race_share")
        race = next(x for x in read_rows("colonial_population_by_race.csv")
                    if x["colony"] == "Georgia" and x["year"] == "1770")
        self.assertAlmostEqual(float(race["black_share_pct"]), 45.0, places=2)
        raw = read_rows("colonial_population_by_colony.csv")
        hsus = next(x for x in raw if x["colony_or_historical_unit"] == "Georgia" and x["year"] == "1770")
        self.assertEqual(int(hsus["population_estimate_persons"]), 23375)
        source = read_rows("colonial_colony_population_by_colony.csv") if False else None

    def test_unanchored_historical_units_are_flagged_as_unobserved(self):
        rows = [r for r in self.colony_status
                if r["status_data_class"] == "no_colony_black_population_anchor"]
        self.assertTrue(rows)
        self.assertTrue(all("not evidence" in r["method_note"] for r in rows))

    def test_new_york_1755_kings_county_town_counts_are_preserved_without_colony_extrapolation(self):
        towns = read_rows("colonial_new_york_1755_slave_census_town_counts.csv")
        self.assertEqual(len(towns), 6)
        self.assertEqual(sum(int(r["total_enslaved_persons_reported"]) for r in towns), 312)
        self.assertTrue(all(r["year"] == "1755" and r["county"] == "Kings"
                            for r in towns))
        self.assertTrue(all(r["enslaved_persons_over_14"] == "" for r in towns))
        ny_obs = [r for r in read_rows("colonial_legal_status_observations.csv")
                  if r["source_id"] == "NY_1755_KINGS_COUNTY_TOWN_TOTALS"]
        self.assertEqual(len(ny_obs), 6)
        self.assertTrue(all(r["age_category"] == "over_14" for r in ny_obs))

    def test_new_york_1774_race_only_estimate_is_used_as_weight_not_slave_count(self):
        race = next(r for r in read_rows("colonial_population_by_race.csv")
                    if r["year"] == "1774" and r["colony"] == "New York")
        self.assertEqual(int(race["black_population_persons"]), 21149)
        self.assertIn("not a legal-status count", race["status_note"])
        model = next(r for r in self.colony_status if r["year"] == "1774"
                     and r["colony"] == "New York" and r["scenario"] == "base")
        self.assertEqual(int(model["black_population_persons_weight"]), 21149)
        self.assertNotEqual(model["status_data_class"], "direct_colonial_census")

    def test_new_archival_inventory_rows_preserve_coverage_and_definition_limits(self):
        with (DATA / "colonial_archival_record_inventory.csv").open(encoding="utf-8-sig", newline="") as f:
            raw_inventory = list(csv.reader(f))
        self.assertTrue(all(len(row) == len(raw_inventory[0]) for row in raw_inventory))
        inventory = read_rows("colonial_archival_record_inventory.csv")
        by_id = {r["record_id"]: r for r in inventory}
        self.assertIn("CT_1774_COLONIAL_CENSUS", by_id)
        self.assertIn("racialized Negro categories", by_id["CT_1774_COLONIAL_CENSUS"]["limitations"])
        self.assertIn("MA_1754_SLAVE_CENSUS", by_id)
        self.assertIn("16 and over", by_id["MA_1754_SLAVE_CENSUS"]["limitations"])
        self.assertIn("NY_1755_SLAVE_CENSUS", by_id)
        self.assertIn("Albany and New York counties are missing", by_id["NY_1755_SLAVE_CENSUS"]["limitations"])
        self.assertIn("RI_1774_CENSUS", by_id)
        self.assertIn("does not distinguish free from enslaved", by_id["RI_1774_CENSUS"]["limitations"])
        self.assertIn("NY_1755_KINGS_COUNTY_TOWN_TOTALS", by_id)
        self.assertIn("312", by_id["NY_1755_KINGS_COUNTY_TOWN_TOTALS"]["model_use"])
        self.assertIn("NY_1774_RACE_POP_ESTIMATE", by_id)
        self.assertIn("blacks and slaves are not interchangeable", by_id["NY_1774_RACE_POP_ESTIMATE"]["limitations"])
        self.assertIn("HSUS_Z24_CONNECTICUT_1774_RACE_COUNT", by_id)
        self.assertIn("Negro is a racial category, not legal status", by_id["HSUS_Z24_CONNECTICUT_1774_RACE_COUNT"]["limitations"])

    def test_virginia_county_and_estate_records_are_not_misused_as_colony_totals(self):
        local = [r for r in self.evidence if r["geography"] in {"county", "plantation"}]
        self.assertTrue(local)
        self.assertTrue(all(r["model_use"] != "colony_anchor_1750"
                            and r["model_use"] != "colony_anchor_1770" for r in local))
        washington = [r for r in local if r["source_id"].startswith("WASHINGTON_")]
        self.assertTrue(all(r["count_type"] == "tithables_total" for r in washington))

    def test_free_black_population_is_not_created_as_a_residual(self):
        self.assertTrue(all(r["free_black_population_persons_observed"] == ""
                            for r in self.status))
        maryland = read_rows("colonial_legal_status_observations.csv")
        md = [r for r in maryland if r["year"] == "1755" and r["geography"] == "Maryland"]
        free_black = sum(int(r["persons"]) for r in md
                         if r["legal_status"] == "free"
                         and r["historical_race_or_descent_category"] in {"Mulatto", "Negro/African"})
        enslaved = sum(int(r["persons"]) for r in md if r["legal_status"] == "enslaved")
        self.assertEqual(free_black, 1817)
        self.assertEqual(enslaved, 43495)

    def test_gdp_is_sum_of_sectoral_value_added_not_population_conversion(self):
        sectoral = read_rows("colonial_sectoral_gdp_model.csv")
        national = read_rows("colonial_gdp_reconstruction.csv")
        self.assertEqual(len(sectoral), 3 * 3 * 125)
        for row in sectoral:
            total = (int(row["agriculture_value_added_2003_usd"])
                     + int(row["craft_manufacturing_value_added_2003_usd"])
                     + int(row["trade_services_value_added_2003_usd"]))
            self.assertLessEqual(abs(total - int(row["total_value_added_gdp_2003_usd"])), 2)
            self.assertEqual(row["data_class"], "sectoral_model_estimate")
        for row in national:
            components = [r for r in sectoral
                          if r["year"] == row["year"] and r["scenario"] == "base"]
            self.assertEqual(sum(int(r["total_value_added_gdp_2003_usd"])
                                 for r in components), int(row["real_gdp_2003_usd"]))
            self.assertIn("population is contextual", row["method_note"])

    def test_13_colony_annual_sector_accounts_and_gdp_identity(self):
        colonies = read_rows("colonial_13_colony_sectoral_accounts.csv")
        national = read_rows("colonial_13_colony_national_gdp.csv")
        self.assertEqual(len(colonies), 13 * 125 * 3)
        self.assertEqual(len(national), 125 * 3)
        self.assertEqual({r["colony"] for r in colonies}, {
            "Connecticut", "Delaware", "Georgia", "Maryland", "Massachusetts",
            "New Hampshire", "New Jersey", "New York", "North Carolina",
            "Pennsylvania", "Rhode Island", "South Carolina", "Virginia"})
        for r in colonies:
            if r["gdp_value_added_2003_usd"] == "":
                self.assertEqual(r["data_class"], "not_separately_observed_or_not_yet_established")
                continue
            va = sum(int(r[s + "_value_added_2003_usd"])
                     for s in ("agriculture", "manufacturing", "trade", "other_services"))
            self.assertLessEqual(abs(va - int(r["gdp_value_added_2003_usd"])), 2)
            self.assertLessEqual(abs(int(r["gdp_identity_check"]) - va), 2)
        for r in national:
            self.assertLessEqual(abs(int(r["accounting_residual_2003_usd"])), 50)
            self.assertEqual(int(r["colonies_listed"]), 13)

        sc_rice = next(r for r in colonies if r["year"] == "1774" and r["colony"] == "South Carolina" and r["scenario"] == "base")
        self.assertEqual(int(sc_rice["rice_exports_regional_carolinas_georgia_lb"]), 76265700)
        self.assertEqual(sc_rice["commodity_export_use"], "validation_only_not_added_to_GDP")
        va_tobacco = next(r for r in colonies if r["year"] == "1750" and r["colony"] == "Virginia" and r["scenario"] == "base")
        self.assertEqual(int(va_tobacco["tobacco_exports_virginia_lb"]), 43710300)

    def test_thirteen_colony_1774_regional_income_benchmarks_calibrate_productivity(self):
        rows = read_rows("colonial_13_colony_sectoral_accounts.csv")
        base = [r for r in rows if r["year"] == "1774" and r["scenario"] == "base"]
        regional = {}
        for r in base:
            regional.setdefault(r["region"], []).append(r)
        per_capita = {region: float(items[0]["regional_income_benchmark_1774_usd_per_person"])
                      for region, items in regional.items()}
        self.assertLess(per_capita["New England"], per_capita["Middle Colonies"])
        self.assertLess(per_capita["Middle Colonies"], per_capita["South Atlantic"])
        self.assertGreater(len({r["regional_income_relative_to_national_benchmark"] for r in base}), 1)
        national = read_rows("colonial_13_colony_national_gdp.csv")
        n = next(r for r in national if r["year"] == "1774" and r["scenario"] == "base")
        self.assertAlmostEqual(int(n["gdp_2003_usd"]), 2376399 * 1430, delta=100)
        self.assertIn("Lindert-Williamson published regional gross-income-per-person ratios", n["method_note"])

    def test_thirteen_colony_geography_includes_maine_with_massachusetts(self):
        rows = read_rows("colonial_13_colony_sectoral_accounts.csv")
        base = [r for r in rows if r["year"] == "1774" and r["scenario"] == "base"
                and r["gdp_value_added_2003_usd"] != ""]
        mass = next(r for r in base if r["colony"] == "Massachusetts")
        self.assertEqual(int(mass["population_context_persons"]), 308823)
        self.assertEqual(sum(int(r["population_context_persons"]) for r in base), 2376399)
        national = read_rows("colonial_13_colony_national_gdp.csv")
        n = next(r for r in national if r["year"] == "1774" and r["scenario"] == "base")
        self.assertEqual(int(n["colonies_with_estimates"]), 13)

if __name__ == "__main__":
    unittest.main()
