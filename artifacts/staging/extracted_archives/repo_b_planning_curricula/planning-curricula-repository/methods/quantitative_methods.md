# Quantitative methods

**Last verified:** 2026-10-25  
**Legend:** Verified / Partly verified / Seed-only / Unverified. This guide is methodological advice; institution-specific and legal claims require dated primary sources.

## Table of contents

- [Choose a design](#choose-a-design)
- [Core workflow](#core-workflow)
- [Methods and checks](#methods-and-checks)
- [Planning applications](#planning-applications)
- [Common mistakes](#common-mistakes)

## Choose a design

Start with the decision or claim, not the software. Describe the unit of analysis (person, household, parcel, ward, trip or city), study population, geography, time period and estimand. Separate description, prediction and causal explanation: each needs different evidence.

## Core workflow

1. Write a question and a one-sentence hypothesis or descriptive objective.
2. Draw a causal or measurement diagram; list confounders, missing groups and assumptions.
3. Define the sampling frame, sample size logic, variables, units and data-quality checks before collection.
4. Inspect distributions, missingness, outliers and spatial/temporal dependence; keep a data dictionary.
5. Estimate the simplest suitable model, show uncertainty and test sensitivity to plausible alternatives.
6. Translate the result into a bounded planning implication. Preserve scripts, versions, input data references and decisions.

## Methods and checks

| Method | Planning use | Minimum check |
|---|---|---|
| Descriptive statistics and cross-tabs | Baselines, service gaps, household profiles | Denominators, weights, missing values, geography |
| Sampling and survey estimation | Household, travel or facility surveys | Coverage, nonresponse, clustering, design weights |
| Confidence intervals and tests | Compare groups or periods | Practical size, assumptions, multiple comparisons |
| Regression (linear, logistic, count) | Conditional association or prediction | Functional form, residuals, collinearity, clustered errors |
| Quasi-experimental designs | Estimate policy effects when assumptions fit | Pre-trends, treatment definition, spillovers, robustness |
| Time series and forecasting | Demand, population or climate scenarios | Structural breaks, forecast intervals, scenario assumptions |
| Spatial statistics | Clustering, autocorrelation and spatial relationships | Scale, boundary effects, dependence, multiple testing |

Formula template: **estimate = model(inputs; assumptions)**. Always state units, base year and what the estimate does not establish. A statistically significant coefficient alone does not establish causation or policy importance.

## Planning applications

For a service-access analysis, define the destination types, travel mode, network, acceptable travel time and population denominator. For housing affordability, distinguish asking price, transaction price, rent, household income and housing costs. For an intervention evaluation, record assignment, implementation date, comparison group and possible displacement.

In India, do not silently combine census, administrative and survey geographies or assume their populations have identical coverage. State data year and boundary vintage; treat informal and unenumerated residents as a measurement issue to investigate.

## Common mistakes

- Treating a correlation map as a causal explanation.
- Reporting a model without sample, denominator, uncertainty or boundary.
- Using a citywide average to describe unequal neighbourhood outcomes.
- Optimizing a metric without checking who bears the cost.
- Presenting projections as predictions without scenario assumptions.

**Practice exercise:** estimate a simple ward-level service indicator, then repeat it with a different denominator or boundary and explain which conclusions change.
