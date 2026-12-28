# United States (USA) — Independent Historical Data Archive

An exact Git-blob copy of every file in the existing national model's `data/` directory.

- Source directory: `models/national/north-america/united-states/data/`
- Archive directory: `historical/countries/USA/data/`
- Copied files: **55**
- File-by-file source mapping and original Git blob SHA: [manifest.json](manifest.json)

The copied files retain their original values, source IDs, classifications, territorial definitions, units, price bases and method notes. No observation is silently reclassified. The national-model originals remain in place until model scripts and automated refresh workflows are migrated and tested.


## Linked real-GDP atlas inputs

The Historical GDP Atlas uses a linked US real-GDP index from 1650 to 2025. It combines the colonial sectoral value-added reconstruction (1650–1774), a source-constrained Revolutionary-era bridge (1775–1790), the Johnston–Williamson / MeasuringWorth real-GDP series (1790–1928), and BEA NIPA real GDP (1929–2025). The 1790–1929 MeasuringWorth series is archived at [measuringworth_real_gdp_1790_1929_secondary.csv](data/historical/measuringworth_real_gdp_1790_1929_secondary.csv). This is a secondary transcription used for growth-rate linking; its 1929 value was cross-checked against the BEA 2017-dollar series (0.002% difference). The 1775–1790 bridge is not observed annual GDP: it uses the Historical Statistics of the United States 1774–1781 aggregate-GDP benchmark and Lindert–Williamson conditional real-income-per-capita scenarios combined with population endpoints. Low/high scenario bounds are retained in the atlas data.
