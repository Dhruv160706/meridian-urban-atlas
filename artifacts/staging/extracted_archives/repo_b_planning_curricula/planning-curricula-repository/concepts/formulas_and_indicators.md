# Formulas and indicators

**Verification legend:** Verified / Partly verified / Seed-only / Unverified.

**Last verified:** 2026-10-25

Formulas are illustrative until matched to the chosen data, unit convention and technical standard.

## Table of contents

- [Cohort-component projection](#cohort-component-projection)
- [Floor area ratio (FAR) / floor space index (FSI)](#floor-area-ratio-far-floor-space-index-fsi)
- [Regional input-output model](#regional-input-output-model)
- [Accessibility](#accessibility)
- [Urban greenhouse-gas inventory](#urban-greenhouse-gas-inventory)
- [Stormwater runoff](#stormwater-runoff)
- [Sky-view factor (SVF)](#sky-view-factor-svf)
- [Economic base analysis](#economic-base-analysis)
- [Remote-sensing land-cover classification](#remote-sensing-land-cover-classification)
- [Spatial autocorrelation](#spatial-autocorrelation)

## Cohort-component projection

**P(t+1) = P(t) + births - deaths + net migration, applied by cohort where data allow.**

- P: population
- births: births in interval
- deaths: deaths in interval
- net migration: in-migrants minus out-migrants

Worked example / limit: Hypothetical: 1,000 people + 20 births - 8 deaths + 15 net migration = 1,027 before cohort allocation.


## Floor area ratio (FAR) / floor space index (FSI)

**FAR = counted floor area / plot area.**

- counted floor area: floor area included by local rule
- plot area: plot denominator specified by local rule

Worked example / limit: 2,000 m2 / 1,000 m2 = FAR 2.0; local exclusions may change the numerator.


## Regional input-output model

**x = (I - A)^(-1) y.**

- x: gross output vector
- I: identity matrix
- A: input-coefficient matrix
- y: final demand vector

Worked example / limit: Do not calculate without a declared input-output table and coefficient convention.


## Accessibility

**A_i = sum_j O_j f(c_ij).**

- A_i: accessibility at origin i
- O_j: opportunities at destination j
- c_ij: generalized travel cost
- f: impedance function

Worked example / limit: 100 jobs weighted 0.8 plus 50 weighted 0.4 gives score 100.


## Urban greenhouse-gas inventory

**Emissions = activity data x emission factor, summed under a declared boundary.**

- activity data: fuel, electricity, waste or other activity
- emission factor: emissions per activity unit
- boundary: geographic, sectoral and time limits

Worked example / limit: 10,000 kWh x 0.5 kg CO2e/kWh = 5,000 kg CO2e for a hypothetical source.


## Stormwater runoff

**Rational method: Q = C i A, with unit conversion as required.**

- Q: peak runoff rate
- C: runoff coefficient
- i: rainfall intensity for selected duration and return period
- A: drainage area

Worked example / limit: No numeric design example until local rainfall data and units are selected.


## Sky-view factor (SVF)

**Sky-view factor is a fraction from 0 to 1 describing visible sky hemisphere.**

- SVF: visible sky divided by full hemisphere under a stated method

Worked example / limit: SVF 0.4 means about 40% of the sky dome is visible; it is not a temperature estimate.


## Economic base analysis

**LQ = (local sector employment / total local employment) / (reference sector employment / total reference employment).**

- local sector employment: sector employment in study area
- total local employment: all local employment counted
- reference sector employment: same sector in comparison area
- total reference employment: all comparison employment counted

Worked example / limit: A 20% local share / 10% reference share gives LQ 2.0; it does not prove exports or causation.


## Remote-sensing land-cover classification

**NDVI = (NIR - Red) / (NIR + Red).**

- NIR: near-infrared reflectance
- Red: red-band reflectance

Worked example / limit: If NIR is 0.6 and Red is 0.2, NDVI is 0.5; sensor and surface conditions matter.


## Spatial autocorrelation

**Global Moran I = (n/S0) x [sum_i sum_j w_ij z_i z_j / sum_i z_i^2].**

- n: number of units
- w_ij: spatial weight between i and j
- z_i: value at i minus the mean
- S0: sum of all weights

Worked example / limit: A result requires a declared weights matrix and data; clustering alone is not causal.
