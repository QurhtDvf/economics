# Integrated Colonial Model (1650–1774): Colony-Level Legal Status, Population, Labor, and GDP

## 1. Population and geography

The population backbone is the colony-level decennial series in HSUS Series Z 1–19, aggregated to New England, Middle Colonies, and South Atlantic. Annual values between observations use log-linear interpolation. Colony populations for 1771–1774 are allocated within each region using the 1770 colony weights and the regional total-population benchmark in Lindert–Williamson Table 1. Maryland's 1755 census total of 153,505 is retained as a direct population anchor.

## 2. Legal-status estimates and evidence hierarchy

Race categories are not treated as legal status. Negro/Black totals may include free people; they are not converted into enslaved counts unless the source explicitly records legal status.

The colony-level enslaved-population anchors are:

- Maryland 1704: 5,659. The National Park Service historic-context report reproduces Menard's Maryland census research. This is a published secondary estimate based on colonial census/tax records, not a new transcription of the manuscript.
- 1750 and 1770: the published colony-level figures are Black population estimates, not legal-status counts; they may include free Black people. Maryland-plus-Virginia totals closely match the NPS report's Black-population series for those years. For Georgia in 1770, the model uses the 33,333 total implied by the published 15,000 Black population and printed 45% share, while retaining the conflicting HSUS denominator of 23,375 as a quality warning. These figures are used only as race-distribution weights/upper-bound information, never as enslaved-population anchors.
- Maryland 1755: 43,495 enslaved people in a total population of 153,505: 2,148 enslaved Mulatto and 41,347 enslaved Negro/African. The census directly distinguishes free, servant, and enslaved categories and is treated as a high-confidence legal-status anchor.
- Fairfax County, Virginia, 1749 has conflicting figures within the NPS report: the narrative states 906 enslaved people out of 2,013 total, while Table 3.10 reports 1,812 across 189 estates. Both are preserved as a source-quality conflict and neither is used for model calibration. Loudoun County, Virginia, 1760 reports 992 across 132 estates. These are county validation samples, not colony-wide totals.
- Virginia tithables, Washington estate tax lists, South Carolina estate books and plantation ledgers, and New York Naval Office shipping returns are registered in the archival inventory. Finding aids and transcriptions that have not been fully extracted are not converted into colony-wide population counts.

Maryland uses 5,659 enslaved people in 1704 (a published reconstruction reproduced by the NPS from Menard's census research) and 43,495 in the direct 1755 legal-status cross-tab as colony-level legal-status anchors. For other colonies, Black population is not equated with enslaved status. The 1774 Lindert–Williamson regional enslaved-population benchmark is allocated across colonies using their estimated 1774 Black-population shares. The resulting region-specific enslaved/Black ratio is applied to each colony's annual Black-population series. Maryland is connected through its 1704 and 1755 legal-status anchors to its 1774 allocation. Low/base/high scenarios are ±15% before 1774 and converge at the 1774 regional benchmark. These are model allocations, not annual direct legal-status observations. Free Black population is never created as a residual and remains missing where not directly enumerated.

## 3. Tax lists, tithables, plantation accounts, and port records

Virginia tithables are poll-tax records covering groups such as white males aged 16+, enslaved people, and Indigenous servants; eligibility by sex, legal status, and age changed over time. They therefore measure taxable labor units, not total population. The inventory registers Library of Virginia county records for Norfolk, Westmoreland, Prince Edward, Chesterfield, Orange, Lunenburg, and other localities. The dataset also includes 13,149 Maryland statewide taxables in 1700, 1,554 Stafford County tithables in 1724, 977 Dettingen Parish tithables in 1745, 49 taxable persons in George Washington's Fairfax County list in 1760, and 67 net tithables in the 1770 Truro Parish list. Both mix enslaved and hired/free workers and are not slave-population totals.

The NPS historic-context report adds Maryland census/taxable data for 1700–1712 and estate-distribution evidence for Fairfax County (1749) and Loudoun County (1760). For South Carolina, the John Cordes estate book (1764 inventory) and Weston family papers (1764–1769 accounts) are registered as extraction targets for named enslaved people and appraised values, rice, indigo, livestock, supplies, sales, and expenses. The Philip Porcher account book begins in 1776; it is retained as an out-of-period validation source, not backdated into the model.

For ports, the New York Naval Office shipping lists (1713–1765) are registered. The records describe ship names, entry/clearance, owners, masters, tonnage, crew, and cargo including enslaved people and indentured servants. The NPS report also provides decade-level Chesapeake trade-flow observations. NCA (National Capital Area) arrivals are subregional, not totals for Maryland or Virginia, and are not added mechanically to population stocks. The aggregate 94,573 transatlantic arrivals to the Chesapeake during the eighteenth century is not annualized or added to the stock until voyage dates, ports, mortality, and re-exports can be reconciled.

## 4. 1774 benchmark reconciliation

Regional total population, free population, enslaved population, and labor-force totals from Lindert–Williamson Table 1 are the 1774 regional benchmarks. The regional enslaved-population figure is not a direct colony-level census; colony allocations are therefore model estimates weighted by 1774 Black population. colonial_legal_status_reconciliation.csv records the regional benchmark, estimated Black population, enslaved-to-Black ratio, and allocated colony totals. Regional enslaved totals match the benchmark by construction, but colony-level allocations are not direct observations.

## 5. Labor and GDP

Labor force is calculated separately for non-enslaved and enslaved populations, then adjusted for age structure. The age-65+ share of 4% and male/female relative participation weights of 1.25/0.75 remain assumptions. The 1774 total labor force and enslaved labor force connect to the published Lindert–Williamson values.

The 1774 occupational table describes free household heads, not the total labor force. Farm operators plus half of the menial/no-wealth group are mapped to agriculture; professions/commerce/crafts are split equally between crafts/manufacturing and trade/services. This is an explicit proxy mapping.

Real GDP uses a regional Cobb–Douglas production function:
[
Y_{r,t}=A_{r,t}K_{r,t}^{0.30}(L^{eff}_{r,t})^{0.70}.
]
Effective labor weights agriculture, crafts/manufacturing, and trade/services by 1.00, 1.20, and 1.35. Capital/land capacity is proxied by the population ratio to the 0.85 power. TFP growth scenarios are 0.1%, 0.25%, and 0.4%. GDP is a conditional model estimate based on colony-level population/labor and explicit production-function assumptions, not a directly observed historical series.

## 6. Data interpretation and remaining extraction

colonial_colony_legal_status_evidence.csv records numeric anchors and evidence classes; colonial_colony_legal_status_reconstruction.csv contains annual colony-level low/base/high estimates; colonial_archival_record_inventory.csv records holdings and access status for tax, plantation, and port records; colonial_chesapeake_slave_trade_flows.csv records arrival flows; and colonial_legal_status_reconciliation.csv compares the 1774 benchmarks.

Annual legal status has not been directly recovered from primary sources for all thirteen colonies. The direct colony-level legal-status anchors are concentrated in Maryland; other colony allocations rely on Black-population weights and the 1774 regional benchmark. The 1750/1770 Black-population figures are not enslaved-population counts. Full person-level transcription of Virginia county tax rolls, South Carolina plantation accounts, and New York port returns remains incomplete. The current model replaces the previous uniform regional status path with colony-weighted allocations and Maryland census anchors, not a complete archival reconstruction. The next research stage is to transcribe original county/plantation/port records and estimate their coverage and sampling rates.

Sources: U.S. Bureau of the Census, *Historical Statistics of the United States: Colonial Times to 1970*, Series Z 1–19 and Z 24–132; Lindert and Williamson, NBER Working Paper 19861 (2014); National Park Service, *African American Experience Before Emancipation: Historic Context Narrative* (2022); Library of Virginia archival finding aids; George Washington Papers, Financial Papers Project; College of Charleston Special Collections; Naval Office Shipping Lists catalog.

## Virginia county-tithable primary-source transcriptions

Published transcriptions of primary records are separated into countable observations in `data/virginia_tithable_observations.csv`. The file records George Washington's 1760 Fairfax County list; the 1769 and 1770 Truro Parish and Fairfax Parish lists; and selected 1761, 1762, 1764, 1765, 1766, 1767, and 1772 River Farm lists reproduced in an NPS publication. The 1770 Truro Parish list is preserved as two rows: 69 before the stated deduction and 67 after it.

These are estate, hired-workforce, plantation, or parish samples—not complete county tax rolls. Counts such as 49, 74, and 67 must not be interpreted as Fairfax County totals or enslaved-population counts. The lists mix hired/free and enslaved workers, and they do not provide complete person-level cross-tabulations of legal status, age, and sex. Every row is therefore marked `validation_only`; none is used to scale a county or colony population.

`scripts/build_virginia_tithables.py` validates unique observation IDs, numeric counts, source URLs, and the restriction against promoting sample records to population calibration. It generates `data/virginia_tithable_observation_summary.csv`. The script intentionally does not extrapolate estate or parish samples to county totals. Library of Virginia holdings for Norfolk, Westmoreland, Prince Edward, and other counties remain untranscribed archival records. A 1724 King George County report is catalogued as containing total tithables, tobacco workers, and tobacco-plant counts, but its digital viewer currently returns a delivery error; no numeric value has been inferred from its catalog abstract.

This update does not claim that Virginia's colony-wide enslaved population or labor force has been recalibrated from county tax rolls. It adds verifiable primary-source samples to a validation layer. County-level recalibration still requires complete court tax lists, surviving-year coverage, the applicable tax rules, legal-status/age/sex distinctions, and an estimate of each list's coverage.

## 7. Virginia, South Carolina, and New York archival pipeline and GDP bridge

For Virginia, the Library of Virginia states that it holds full or partial pre-1782 tithable lists for about three dozen counties, while its tax records have not been digitized. The surviving coverage for Norfolk (1732-1781), Westmoreland (1729), Prince Edward (1750-1787), Chesterfield (1747-1821), Orange (1736-1755), and Lunenburg (1748-1752) is catalogued in `virginia_county_tithable_register.csv`. This file is a holdings/coverage register, not a new transcription of county totals. Existing values such as Stafford County 1724 (1,554) and Dettingen Parish 1745 (977) remain identified as values reproduced in the NPS report, not as newly transcribed original rolls.

For South Carolina, the target records are the 1764 inventory and accounts in the John Cordes Estate Book (Mss 0034-017) and the 1764-1769 business ledger in the Weston Family Papers (Mss 0055). The College of Charleston finding aid confirms that Cordes includes named enslaved people and appraisals, rice, indigo, livestock, overseer wages, medical expenses, taxes, and plantation income. The Weston collection includes two business ledgers and a plantation journal. Finding aids do not expose the underlying item-level counts, crop quantities, or transaction amounts. Accordingly, `south_carolina_plantation_ledger_entries.csv` is an empty transcription template, not a fabricated dataset. Appraised enslaved-person values and estate transfers are asset-stock valuations, not GDP. The GDP bridge uses crop/service output less intermediate inputs.

For New York, the Naval Office Shipping Lists (1713-1765) are documented with their coverage and fields. Returns survive comparatively well for 1713-1743, while 1743-1765 is represented by shorter and incomplete runs. The added `new_york_naval_office_entries.csv` schema captures vessel tonnage, crew, cargo, enslaved people, and indentured servants. Imports and re-exports are not added directly to domestic production GDP. Domestic transport, handling, storage, and brokerage services may be counted only where their own value added can be observed.

The GDP connection is implemented in `scripts/build_archival_microdata.py`. It calculates gross value added from transcribed plantation output and services less intermediate inputs, while excluding asset appraisals, valuations/transfers of enslaved people, land sales, imported cargo, and re-exports. Labor days and enslaved labor days are kept as separate fields. The resulting `colonial_archival_gdp_value_added_bridge.csv` is an estate-level validation sample; it must not be extrapolated to colony GDP until representativeness, price year, currency conversion, completeness of intermediate inputs, and geographic coverage are assessed.

The normal `build_data.py` workflow now invokes the validation pipeline. The online finding aids currently available do not provide complete folio-level transcriptions for Cordes and Weston, Virginia county rolls, or individual New York shipping returns. The completed work is therefore the county holdings register, transcription schemas, GDP accounting bridge, and validation pipeline—not a claim that all original quantities have been transcribed or that colony GDP has already been recalibrated from these records.

## 8. New York slave-trade flows added to the annual colony panel

Annual New York port-import totals, regional origins, and reported exports were transcribed for the years actually listed in the table reproduced by Alan Singer from *Historical Statistics of the United States*, Series Z 150–154 (1975 ed., p. 1173). The observations are stored in `colonial_new_york_slave_trade_flows.csv`. The table reports 517 arrivals in 1718, 334 in 1717, 205 in 1721, and 309 in 1731, among other years. Unlisted years are missing, not zero and not interpolated. Blank origin components are treated as unreported, not zero.

This is a secondary transcription of a published aggregate series, not a vessel-by-vessel transcription of original Naval Office manifests. It is classified as `published_aggregate_series_not_original_naval_office_manifest`. `colonial_integrated_model.py` joins the annual flows as separate fields in New York rows of `colonial_annual_population_by_colony.csv`. Port arrivals are flows, not the resident enslaved-population stock. Because intercolonial redistribution, exports, deaths, births, and internal migration are not fully reconciled, arrivals are not added to the enslaved stock and do not mechanically increase legal-status population or GDP.

For Virginia, a specific 1766 Norfolk list by Joseph Hutchings (East Division, Box 1, Folder 24) has been identified, but ARVAS exposes no manuscript images for the collection. For South Carolina, the Cordes WPA typescript (1935–1937) and Weston 1764–1769 ledgers/microfilm are confirmed by the finding aids, but the public pages do not expose folio text or numeric entries. The New York Naval Office originals are identified as PRO CO 5/1222–1229 microfilm, while the consulted public guide contains no page images. These access blockers and next acquisition steps are recorded in `colonial_archival_page_access_status.csv`.

Thus, the New York published annual flow series is the only new numeric series that can currently be defensibly joined to the annual model panel. No numbers have been guessed from inaccessible Virginia, Cordes/Weston, or vessel-manifest pages. Folio-level primary-source integration into colony population, labor input, and GDP still requires copies or accessible images from the holding repositories.

## 9. GDP reconstruction from sectoral value added

The former regional Cobb–Douglas path relied heavily on population as a proxy for capital and land capacity and extrapolated annual GDP from a 1774 per-capita GDP anchor. It therefore behaved too much like a population-to-GDP conversion. It has been removed from the main GDP series. Existing population, age, legal-status and labor estimates are retained as inputs to labor supply and sectoral employment, not as a direct GDP multiplier.

The new primary output, `colonial_sectoral_gdp_model.csv`, sums value added in agriculture, crafts/manufacturing, and trade services:

`GDP(r,t) = VA_agriculture(r,t) + VA_crafts(r,t) + VA_trade_services(r,t)`

Sector value added is sectoral labor input multiplied by sectoral labor productivity. Regional 1774 totals are level-calibrated to the Lindert–Williamson benchmark (approximately $1,430 in 2003 dollars per person). This is an endpoint calibration only: annual GDP for 1650–1773 is not calculated by multiplying population by per-capita GDP. Annual movements are generated from sectoral labor inputs and sector-specific productivity assumptions.

`colonial_sectoral_gdp_assumptions.csv` exposes the assumed 1774 value-added shares and sectoral productivity growth rates. These are calibration assumptions, not direct archival observations. Current outputs must therefore be read as sectoral model estimates, not measured GDP. Low/base/high scenarios vary sectoral productivity growth.

Trade services represent domestic transport, handling, storage and merchant services, estimated from trade-sector labor. Imports, exports and re-exports are not added directly to GDP. New York slave-trade flows remain a supporting port-activity series and are not added to population stocks or GDP. Rice and indigo export quantities will enter agricultural value added only after production, prices, re-exports, inventory changes and intermediate inputs can be reconciled.

The next calibration stage is to use Virginia tithables to validate agricultural and craft labor; South Carolina rice/indigo exports and plantation accounts to estimate agricultural output and intermediate inputs; and New York cargo, freight and handling records to reconstruct trade-service output. Observed archival values will replace assumptions sector by sector and year by year.

## 10. Annual sectoral accounts for each of the 13 colonies

`colonial_13_colony_sectoral_accounts.csv` provides annual accounts for Connecticut, Delaware, Georgia, Maryland, Massachusetts, New Hampshire, New Jersey, New York, North Carolina, Pennsylvania, Rhode Island, South Carolina, and Virginia from 1650 to 1774. For each colony-year-scenario it records labor input, gross output, intermediate consumption, and value added in agriculture, manufacturing, trade, and other services. `colonial_13_colony_national_gdp.csv` aggregates the colony accounts.

Gross output equals value added plus intermediate consumption; GDP is the sum of value added across the four sectors. Export values are not added directly to GDP. Sectoral labor allocation, productivity, and input coefficients are currently explicit colony-level calibration assumptions, not fully transcribed historical production and price observations. The resulting series is a structural model estimate, not measured historical GDP.

Years before a colony existed as a separate unit, or years without a separately supported colony population/labor allocation, are left blank rather than set to zero. Early combined Carolina and other boundary transitions are not mechanically split between later colonies. National totals for early years therefore carry an explicit coverage count and exclude unallocated historical units. A fully consistent 13-colony geography across the entire period requires further reconciliation of predecessor-colony boundaries and production records.

The next archival calibration stage uses Virginia tithables and Washington estate accounts, South Carolina rice/indigo export statistics and Cordes/Weston plantation accounts, and New York Naval Office and HSUS port-flow series as sector validation evidence. Empty plantation-ledger transcription templates and slave-trade port counts are not treated as complete production or trade-service observations.

### Additional commodity export evidence
Selected-year rice exports from HSUS Series Z 481–485 (1698–1774), South Carolina and Georgia indigo exports (1747–1767), and selected-year Virginia tobacco exports are recorded in `colonial_commodity_export_observations.csv`. These are external validation series for agricultural production, not direct measures of production or value added. Rice is a Carolinas/Georgia port aggregate and may include North Carolina output shipped through South Carolina. Variable year-end dates, unit conversions, and re-exports require further adjustment before allocating exports to colony-level production.

For trade-services validation, `colonial_regional_trade_benchmarks.csv` records regional exports, imports, shipping earnings, and other invisible earnings for 1768–1772 from HSUS Series Z 286–290. Values are nominal thousands of pounds sterling and include coastwise and interregional flows, so they are not net trade. Shipping and other service earnings are validation evidence only; they are not added to 2003-dollar GDP without consistent currency and price conversion. The source is regional, so values are not arbitrarily allocated to individual colonies.