# UK DSGE Model: Computational Structure

This release is a deterministic nonlinear annual RBC/DSGE-style transition model. It starts from observed UK base-year anchors and projects interactions among demographics, labour, capital, productivity, energy, fiscal policy, monetary policy and trade. It is not yet a fully solved stochastic rational-expectations DSGE.

## Production and capital accumulation

\[
Y_t=A_tK_t^{\alpha}L_t^{1-\alpha-\nu}(E_t\eta_t)^{\nu}
\]

A is total factor productivity, K net productive capital, L effective labour, E energy input, η energy efficiency, and α and ν are capital and energy elasticities. The production scale is normalized to match base-year observed real GDP given the calibrated net capital stock and labour/energy inputs.

Capital evolves as

\[
K_{t+1}=(1-\delta_t)K_t+I_t
\]

where I is gross fixed capital formation (GFCF) and δ is consumption of fixed capital relative to the net capital stock. Historical calibration aligns ONS real GDP (ABMI), GFCF (NPQT), net capital stock (MLR3) and consumption of fixed capital (CIHA) by year. It estimates GFCF/GDP, net capital/GDP and CFC/net capital. The initial model investment reproduces the observed GFCF/GDP ratio.

After the base year, investment is no longer a fixed share of contemporaneous output. It combines replacement investment and adjustment towards the calibrated capital-output target:

\[
I_t=\delta K_t+\lambda(\bar{k}Y_t-K_t)+\epsilon^I_tY_t
\]

Here k-bar is the historically calibrated capital-output ratio, λ is an explicit investment-adjustment-speed assumption, and εᴵ is the scenario investment shock. Replacement of depreciated capital is separated from net capacity expansion. Investment is constrained by available resources. The adjustment speed is a transparent model assumption, not an empirically estimated parameter.

## Goods market, households, fiscal and monetary blocks

The goods market is closed by \(Y_t=C_t+I_t+G_t+NX_t\). The parsimonious household/labour block adjusts effective labour using a labour-supply elasticity with respect to the after-tax real wage. Tax revenue is \(T_t=\tau Y_t\), interest expense is \(r_tB_t\), the deficit is \(D_t=G_t+r_tB_t-T_t\), and debt evolves as \(B_{t+1}=B_t+D_t\). A smoothed Taylor-type rule responds to inflation and the output gap.

## Scope and limitations

A fully solved intertemporal household Euler equation, stochastic rational-expectations solution, and Bayesian estimation are not implemented. Sectoral value added is currently allocated with calibrated fixed weights. Endogenous structural change, regional detail, OLG/HANK and estimated policy rules remain extensions. A zero accounting residual confirms internal consistency, not empirical fit.
