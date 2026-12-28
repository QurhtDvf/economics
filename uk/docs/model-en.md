# UK DSGE Model: Computational Structure

Production is \(Y_t=A_tK_t^\alpha L_t^{1-\alpha-\nu}(E_t\eta_t)^\nu\), with TFP A, capital K, effective labour L, energy E and energy efficiency η. Capital evolves as \(K_{t+1}=(1-\delta)K_t+I_t\). The goods market is closed by \(Y_t=C_t+I_t+G_t+NX_t\).

Tax revenue is \(T_t=\tau Y_t\), interest expense is \(r_tB_t\), the deficit is \(D_t=G_t+r_tB_t-T_t\), and debt evolves as \(B_{t+1}=B_t+D_t\). A smoothed Taylor-type rule responds to inflation and the output gap.

The household/labour block uses a parsimonious labour-supply elasticity with respect to the after-tax real wage. A fully solved intertemporal Euler equation, stochastic rational-expectations solution and Bayesian estimation are not implemented in this release. This is a deterministic nonlinear transition-path model, not a completed stochastic DSGE.

Sectoral value added is currently allocated with calibrated fixed weights. Endogenous structural change, regional detail, OLG/HANK and estimated policy rules are extensions. A zero accounting residual confirms internal consistency, not empirical fit.

## Calibration from observed investment and capital stocks

Annual ONS ABMI GDP, NPQT gross fixed capital formation, MLR3 net capital stock and CIHA consumption of fixed capital are used. The base year is the latest common annual observation no later than 2025, including population, and real GDP is normalized to 100. Gross investment share is GFCF/GDP, capital-output ratio is net capital stock/GDP, and depreciation is consumption of fixed capital/net capital stock. K is net productive capital and I is gross fixed capital formation.
