# AI Inference Market Dynamics Model — v1

An interactive, scenario-based model of the AI inference economy. It links AI adoption, token demand, inference-compute requirements, GPU capacity, infrastructure constraints, prices, investment, and value-chain revenues over time.

## Scope

This is a dynamic partial-equilibrium industry model, not a fully specified DSGE or general-equilibrium model. It is intended for scenario analysis: assumptions are explicit, and users can inspect how adoption, token intensity, compute efficiency, capacity formation, and bottlenecks interact.

The central premise is that growth in AI usage does not translate one-for-one into GPU demand. Longer prompts and contexts raise prefill work and KV-cache pressure; longer outputs raise sequential decode work. At the same time, batching, caching, quantization, model/kernel optimization, and improved hardware raise useful inference delivered per unit of installed capacity. Both sides of this relationship are represented explicitly.

## Model horizon

- Annual model, illustrative horizon 2026–2035.
- Monetary units and price basis are scenario inputs.
- Calibration observations are user-supplied and are not presented as verified market forecasts.

## 1. Enterprise demand

For enterprise segment *s* and year *t*:

```
Tasks[s,t] = EligibleOrganizations[s]
             × AdoptionRate[s,t]
             × TasksPerAdoptingOrganization[s,t]

Calls[s,t] = Tasks[s,t] × CallsPerTask[s,t]
InputTokens[s,t] = Calls[s,t] × InputTokensPerCall[s,t]
OutputTokens[s,t] = Calls[s,t] × OutputTokensPerCall[s,t]
```

Calls per task represent workflow depth, including agentic reasoning steps and tool-mediated iterations. Adoption can be modeled with a Bass-style diffusion process; task intensity and calls per task evolve by scenario.

## 2. Individual demand

```
IndividualCalls[t] = AddressableUsers[t]
                     × ActiveUserShare[t]
                     × CallsPerActiveUser[t]
IndividualInputTokens[t] = IndividualCalls[t] × InputTokensPerCall[t]
IndividualOutputTokens[t] = IndividualCalls[t] × OutputTokensPerCall[t]
```

Consumer and enterprise usage are calculated separately, then aggregated by workload class. Price and service-quality responses can be applied to active-user share and usage intensity.

## 3. Token length, prefill, and decode

Input and output tokens are not interchangeable compute units. Prefill processes the prompt/context; decode generates output sequentially.

```
PrefillWork[t] = InputTokens[t]
                 × PrefillCostPerToken(ContextLength[t], ModelClass)

DecodeWork[t] = OutputTokens[t] × DecodeCostPerToken(ModelClass)

RequiredCompute[t] = PrefillWork[t] + DecodeWork[t]
```

The simulator therefore exposes input tokens, output tokens, average context length, output/input ratio, and calls per task separately. Context length affects prefill work and KV-cache memory pressure. Output length affects decode work and generation time. A workload-mix parameter allows different model classes to have different compute intensity.

Effective capacity is adjusted for continuous batching, KV-cache reuse, quantization, optimized kernels, speculative decoding, parallelism, and communication overhead. The simulator keeps the principal efficiency assumptions visible rather than hiding them in one unexplained multiplier.

## 4. GPU capacity and investment

```
InstalledCapacity[t] = InstalledCapacity[t-1] × (1 - RetirementRate)
                       + DeployedCapacityAdditions[t]

DeployedCapacityAdditions[t] = LaggedInvestmentPipeline[t]
                               × DeploymentConversion[t]
```

Investment responds to expected demand, utilization, expected returns, and cost of capital, subject to procurement and deployment lags. Accelerator shipments are distinct from deployed, powered, networked, operational capacity.

Data-center construction, grid connections, power equipment, cooling, HBM, advanced packaging, and networking can constrain deployment. The initial simulator represents these as explicit capacity multipliers; more detailed regional bottleneck modules can be added in later versions.

## 5. Utilization, scarcity, and prices

```
CapacityTightness[t] = RequiredCompute[t] / EffectiveAvailableCapacity[t]
Utilization[t] = min(TargetUtilization, CapacityTightness[t])
```

The model calculates utilization and unmet demand against effective available capacity. Scarcity affects inference price and investment incentives. Unit cost includes capital recovery, energy, networking, memory, operations, and utilization-dependent overhead. Prices feed back into demand and provider economics.

Physical quantities (calls, tokens, compute, capacity) are reported separately from monetary quantities (price, cost, revenue), so nominal price increases are not confused with real usage growth.

## 6. Efficiency feedback

The model represents the following endogenous feedback:
1. Wider AI adoption increases tasks, calls, and token demand.
2. Higher demand raises utilization and the value of scarce GPU capacity.
3. Utilization and economic incentives encourage batching, caching, quantization, model routing, and hardware/software optimization.
4. Efficiency improvements increase useful inference delivered per unit of installed capacity and reduce compute cost per task.
5. Lower costs and improved service quality can stimulate additional adoption and usage.

Efficiency can reduce compute per task while enabling more tasks. Its net effect on total GPU demand is therefore endogenous; it is not assumed to be a fixed reduction or a fixed rebound.

## 7. Value-chain segments

The simulator reports activity across 12 segments:
1. GPUs and accelerators
2. Servers and storage
3. HBM, semiconductors, and advanced packaging
4. Networking equipment and optical communications
5. Data-center facilities, power systems, and cooling
6. Electricity and utilities
7. Software, development, and operations tools
8. Foundation-model providers
9. Hyperscalers
10. Neocloud and GPU-cloud providers
11. Telecom carriers and connectivity
12. AI applications and services

For each segment, report gross revenue, estimated intermediate inputs, value added, and capital expenditure where applicable. Gross revenues across the chain must not be summed and described as final market size: cloud charges, hardware sales, and downstream service revenues include intermediate transactions and may double count. Gross activity, estimated value added, and final-demand-equivalent measures must remain distinct.

## 8. Calibration

Market observations are calibration targets, not model outputs. Each observation should record segment, metric definition, geography, reference year, publication date, currency, nominal/real basis, revenue/shipment/investment/capacity classification, source, URL, and any reconciliation.

A weighted log-error objective can be used:

```
min_theta Σ_j w_j [ln(ModelValue_j(theta)) - ln(ObservedValue_j)]²
          + λ ||theta - theta_prior||²
```

Exogenous assumptions include initial conditions, observed calibration data, interest rates, electricity prices, physical constraints, and behavioral parameters. Adoption, token demand, utilization, investment response, effective capacity, prices, and market outcomes are endogenous.

## 9. Outputs

- Enterprise and individual adoption and usage
- Calls, agentic steps, input tokens, output tokens, and context length
- Prefill and decode workload
- Installed, deployed, and effective GPU capacity
- Utilization, capacity tightness, and unmet demand
- Efficiency contributions and compute per task
- Inference unit cost and price
- Investment pipeline and infrastructure bottlenecks
- Segment-level gross revenue, intermediate inputs, value added, and capex
- Scenario comparison, sensitivity analysis, and CSV export

## 10. Limitations

Results are conditional scenario projections, not point forecasts. Public market estimates differ in scope and accounting treatment; calibration must preserve those differences rather than force unlike measures into one total. This initial annual model is stylized. Subannual utilization, model-level serving architectures, regional power dispatch, and detailed input-output tables are potential extensions.

## Version

**v1 — Dynamic market model specification and interactive scenario simulator.**
