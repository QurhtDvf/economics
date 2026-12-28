# Japan Long-Run Economic Model: Historical Extension

The existing quarterly GDP/cycle model is retained and complemented by an annual supply-side model linking population, labour, capital and productivity.

Population benchmarks reach back to 1721: selected Edo-period estimates, annual 1847–1870 estimates reproduced by IPSS from Yuzo Morita, and official historical population estimates from 1872 onward. Definitions, territory and statistical systems differ; source classes are preserved.

GDP, employment, capital and TFP are targeted from 1874 using Hitotsubashi University's Long-Term Economic Statistics and historical growth-accounting research by Fukao, Makino and Settsu. Early years do not contain every variable. Missing observations remain missing and are never treated as zero or as modern SNA-quality observations.

The production function is (Y_t=A_tK_t^{\alpha_t}L_t^{1-\alpha_t}), with growth accounting (\Delta\ln Y=\Delta\ln A+\alpha\Delta\ln K+(1-\alpha)\Delta\ln L). Capital evolves by the perpetual-inventory method (K_t=(1-\delta_t)K_{t-1}+I_t). Population is converted to labour input through age/sex-specific participation, employment and hours, not used directly as labour. Land and sectoral reallocation should be included for agricultural historical periods where data permit.

The normalized factor panel records source, units, price base, geography, vintage and evidence class. Observations, benchmark estimates, interpolations, backcasts and model estimates are distinguished. Historical fixed-price series must not be blindly spliced to modern chain-volume GDP.

Scheduled automation should archive new source files, validate schemas and ranges, update the normalized panel, re-estimate and extend forecasts. A failed download, schema change, missing-data spike or major revision must stop the workflow instead of overwriting results.

This initial extension adds historical population benchmarks, source metadata, a normalized annual factor panel and a supply-side estimation engine. Full automatic LTES/JIP workbook adapters remain gated until each workbook's sheet and column definitions are verified.
