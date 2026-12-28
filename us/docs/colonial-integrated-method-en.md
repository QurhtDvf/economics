# Integrated Colonial Model (1650–1774): Colony-Level Legal Status, Population, Labor, and GDP

## 1. Population and geography

The population backbone is the colony-level decennial series in HSUS Series Z 1–19, aggregated to New England, Middle Colonies, and South Atlantic. Annual values between observations use log-linear interpolation. Colony populations for 1771–1774 are allocated within each region using the 1770 colony weights and the regional total-population benchmark in Lindert–Williamson Table 1. Maryland's 1755 census total of 153,505 is retained as a direct population anchor.

## 2. Legal-status estimates and evidence hierarchy

Race categories are not treated as legal status. Negro/Black totals may include free people; they are not converted into enslaved counts unless the source explicitly records legal status.

The colony-level enslaved-population anchors are:

- Maryland 1704: 5,659. The National Park Service historic-context report reproduces Menard's Maryland census research. This is a published secondary estimate based on colonial census/tax records, not a new transcription of the manuscript.
- 1750 and 1770: published colony-level historical estimates for all thirteen colonies. These are secondary estimates reproduced in historical/teaching sources, not direct enumerations from surviving tax rolls. Reliability is classified as medium. The published Georgia 1770 count and the population denominator in HSUS Z 1–19 do not reconcile; the warning is retained.
- Maryland 1755: 43,495 enslaved people in a total population of 153,505: 2,148 enslaved Mulatto and 41,347 enslaved Negro/African. The census directly distinguishes free, servant, and enslaved categories and is treated as a high-confidence legal-status anchor.
- Fairfax County, Virginia, 1749 has conflicting figures within the NPS report: the narrative states 906 enslaved people out of 2,013 total, while Table 3.10 reports 1,812 across 189 estates. Both are preserved as a source-quality conflict and neither is used for model calibration. Loudoun County, Virginia, 1760 reports 992 across 132 estates. These are county validation samples, not colony-wide totals.
- Virginia tithables, Washington estate tax lists, South Carolina estate books and plantation ledgers, and New York Naval Office shipping returns are registered in the archival inventory. Finding aids and transcriptions that have not been fully extracted are not converted into colony-wide population counts.

Annual colony-level enslaved populations are log-interpolated between anchors. Before the earliest anchor, the colony-specific growth rate is backcast; after the latest anchor, it is extrapolated. Low/base/high scenarios are ±15% around the base estimate. These are model estimates conditioned on colony-level anchors, not annual direct observations. Free Black population is never created as a residual and remains missing where not directly enumerated.

## 3. Tax lists, tithables, plantation accounts, and port records

Virginia tithables are poll-tax records covering groups such as white males aged 16+, enslaved people, and Indigenous servants; eligibility by sex, legal status, and age changed over time. They therefore measure taxable labor units, not total population. The inventory registers Library of Virginia county records for Norfolk, Westmoreland, Prince Edward, Chesterfield, Orange, Lunenburg, and other localities. The dataset also includes 13,149 Maryland statewide taxables in 1700, 1,554 Stafford County tithables in 1724, 977 Dettingen Parish tithables in 1745, 49 taxable persons in George Washington's Fairfax County list in 1760, and 67 net tithables in the 1770 Truro Parish list. Both mix enslaved and hired/free workers and are not slave-population totals.

The NPS historic-context report adds Maryland census/taxable data for 1700–1712 and estate-distribution evidence for Fairfax County (1749) and Loudoun County (1760). For South Carolina, the John Cordes estate book (1764 inventory) and Weston family papers (1764–1769 accounts) are registered as extraction targets for named enslaved people and appraised values, rice, indigo, livestock, supplies, sales, and expenses. The Philip Porcher account book begins in 1776; it is retained as an out-of-period validation source, not backdated into the model.

For ports, the New York Naval Office shipping lists (1713–1765) are registered. The records describe ship names, entry/clearance, owners, masters, tonnage, crew, and cargo including enslaved people and indentured servants. The NPS report also provides decade-level Chesapeake trade-flow observations. NCA (National Capital Area) arrivals are subregional, not totals for Maryland or Virginia, and are not added mechanically to population stocks. The aggregate 94,573 transatlantic arrivals to the Chesapeake during the eighteenth century is not annualized or added to the stock until voyage dates, ports, mortality, and re-exports can be reconciled.

## 4. 1774 benchmark reconciliation

Regional total population and labor-force totals from Lindert–Williamson Table 1 remain the 1774 macro benchmarks. The difference between its total and free population is not a direct colony-level legal-status census, so it is no longer imposed as a hard enslaved-population constraint. The colony-derived 1774 enslaved population and the Lindert–Williamson residual are shown side by side in colonial_legal_status_reconciliation.csv. The model preserves the published regional total labor force, while recalculating free/enslaved population composition and participation rates from colony-level legal-status estimates.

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

This does not mean annual legal status has been directly recovered from primary sources for all thirteen colonies. Most 1750/1770 colony-level numbers remain secondary estimates. Full person-level transcription of Virginia county tax rolls, South Carolina plantation accounts, and New York port returns remains incomplete. The current model replaces the previous uniform regional status path with colony-specific historical anchors and heterogeneous estimates; the next research stage is to transcribe the original county/plantation/port records and estimate their coverage and sampling rates.

Sources: U.S. Bureau of the Census, *Historical Statistics of the United States: Colonial Times to 1970*, Series Z 1–19 and Z 24–132; Lindert and Williamson, NBER Working Paper 19861 (2014); National Park Service, *African American Experience Before Emancipation: Historic Context Narrative* (2022); Library of Virginia archival finding aids; George Washington Papers, Financial Papers Project; College of Charleston Special Collections; Naval Office Shipping Lists catalog.
