#!/usr/bin/env python3
"""Transparent scenario model for colonial labor-force reconstruction, 1650-1770."""
from __future__ import annotations
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SCENARIOS = {
    "low": {"age_pp": 0.02, "enslaved_pp": -0.03, "free_lfp_pp": -0.025, "enslaved_lfp_pp": -0.03},
    "base": {"age_pp": 0.0, "enslaved_pp": 0.0, "free_lfp_pp": 0.0, "enslaved_lfp_pp": 0.0},
    "high": {"age_pp": -0.02, "enslaved_pp": 0.03, "free_lfp_pp": 0.025, "enslaved_lfp_pp": 0.03},
}

def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def write_rows(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))

def build_colonial_labor_model() -> int:
    populations = read_rows(DATA / "colonial_population_by_region.csv")
    assumptions = {r["region"]: r for r in read_rows(DATA / "colonial_labor_model_assumptions.csv")}
    race_index = {(r["year"], r["region"]): r for r in read_rows(DATA / "colonial_population_by_race_region.csv")}
    age_evidence = sorted(
        [(int(r["year"]), float(r["share_pct"])/100) for r in read_rows(DATA / "colonial_age_structure.csv")
         if r["geography"] == "colony" and r["region"] == "New York"],
        key=lambda x: x[0]
    )
    def ny_age_proxy(target_year: int) -> float:
        if target_year <= age_evidence[0][0]:
            return age_evidence[0][1]
        if target_year >= age_evidence[-1][0]:
            return age_evidence[-1][1]
        for (y0, v0), (y1, v1) in zip(age_evidence, age_evidence[1:]):
            if y0 <= target_year <= y1:
                weight = (target_year-y0)/(y1-y0)
                return v0+(v1-v0)*weight
        return age_evidence[-1][1]
    output = []
    for p in populations:
        year = int(p["year"])
        region = p["region"]
        if year > 1770:
            continue
        if not p["population_estimate_persons"].strip():
            continue
        pop = int(p["population_estimate_persons"])
        a = assumptions[region]
        t = (year - 1650) / (1774 - 1650)
        age_prior = float(a["under16_share_1650_prior"])
        age_anchor = float(a["under16_share_1774_anchor"])
        ens_prior = float(a["enslaved_share_1650_prior"])
        ens_anchor = float(a["enslaved_share_1774_anchor"])
        ag0, ag1 = float(a["agriculture_share_1650_prior"]), float(a["agriculture_share_1770_prior"])
        cr0, cr1 = float(a["craft_share_1650_prior"]), float(a["craft_share_1770_prior"])
        tr0, tr1 = float(a["trade_services_share_1650_prior"]), float(a["trade_services_share_1770_prior"])
        age_base = age_prior + (age_anchor-age_prior)*t
        age_source = "regional_prior_interpolation"
        if region == "Middle Colonies":
            # New York is a colony-level proxy, blended with the regional prior rather than mislabeled as a regional observation.
            age_base = 0.5*age_base + 0.5*ny_age_proxy(year)
            age_source = "50pct_New_York_colony_proxy_50pct_regional_prior"
        ens_base = ens_prior + (ens_anchor-ens_prior)*t
        race_row = race_index.get((str(year), region))
        black_population_proxy = ""
        ens_source = "interpolated_prior_no_race_benchmark"
        if race_row and race_row["black_population_thousands"].strip():
            black_population_proxy = round(float(race_row["black_population_thousands"])*1000)
            black_share = black_population_proxy/pop
            conversion = float(a["black_to_enslaved_conversion_1774"])
            ens_base = clamp(black_share*conversion, 0.0, 0.75)
            ens_source = "Galenson_Black_population_x_1774_region_conversion"
        ag_base, cr_base, tr_base = ag0+(ag1-ag0)*((year-1650)/120), cr0+(cr1-cr0)*((year-1650)/120), tr0+(tr1-tr0)*((year-1650)/120)
        for scenario, s in SCENARIOS.items():
            under16 = clamp(age_base+s["age_pp"], 0.35, 0.62)
            age65 = 0.04
            working_age_share = 1-under16-age65
            enslaved_share = clamp(ens_base+s["enslaved_pp"], 0.0, 0.75)
            enslaved_pop = round(pop*enslaved_share)
            free_pop = pop-enslaved_pop
            free_lfp = clamp(float(a["free_labor_participation_1774"])+s["free_lfp_pp"], 0.12, 0.55)
            slave_lfp = clamp(float(a["enslaved_labor_participation_1774"])+s["enslaved_lfp_pp"], 0.25, 0.85)
            # Participation rates are calibrated to 1774 published population/labor totals,
            # then applied to a modeled working-age population share. This is not an observed historical rate.
            anchor_working_age = max(0.01, 1-age_anchor-age65)
            age_adjustment = working_age_share/anchor_working_age
            free_workers = round(free_pop*free_lfp*age_adjustment)
            enslaved_workers = round(enslaved_pop*slave_lfp*age_adjustment)
            total_workers = free_workers+enslaved_workers
            ag = clamp(ag_base, 0.35, 0.95)
            cr = clamp(cr_base, 0.02, 0.40)
            tr = max(0.02, 1-ag-cr)
            norm = ag+cr+tr
            ag, cr, tr = ag/norm, cr/norm, tr/norm
            output.append({
                "year": year, "region": region, "scenario": scenario,
                "population_persons": pop, "under16_share": round(under16,4),
                "age_structure_input_class": "modeled_proxy" if region == "Middle Colonies" else "modeled_prior",
                "age_structure_source": age_source,
                "age65plus_share_assumed": age65, "working_age_share_modeled": round(working_age_share,4),
                "enslaved_population_share_modeled": round(enslaved_share,4),
                "black_population_proxy_persons": black_population_proxy,
                "enslaved_share_input_source": ens_source,
                "free_population_persons_modeled": free_pop, "enslaved_population_persons_modeled": enslaved_pop,
                "free_labor_force_persons_modeled": free_workers,
                "enslaved_labor_force_persons_modeled": enslaved_workers,
                "total_labor_force_persons_modeled": total_workers,
                "free_labor_participation_input": round(free_lfp,4),
                "enslaved_labor_participation_input": round(slave_lfp,4),
                "agriculture_labor_share_assumed": round(ag,4),
                "craft_manufacturing_labor_share_assumed": round(cr,4),
                "trade_services_labor_share_assumed": round(tr,4),
                "agriculture_workers_modeled": round(total_workers*ag),
                "craft_manufacturing_workers_modeled": round(total_workers*cr),
                "trade_services_workers_modeled": total_workers-round(total_workers*ag)-round(total_workers*cr),
                "data_class": "scenario_model_estimate",
                "confidence": "low",
                "method_note": "Decennial population is source estimate. Where available, Galenson regional Black population estimates are converted to an enslaved-population proxy using 1774 regional conversion factors; Black population is not identical to enslaved population. Missing race observations fall back to explicit priors. Age, 65+ share, participation, and occupational composition remain modeled. New York age observations are blended with a regional prior for Middle Colonies. 1774 South Atlantic participation rates are applied to both southern regions; this is not a measured split."
            })
    write_rows(DATA / "colonial_labor_force_reconstruction.csv", output)
    return len(output)
