# Modelling and simulation

**Last verified:** 2026-10-25  
**Legend:** Verified / Partly verified / Seed-only / Unverified. This guide is methodological advice; institution-specific and legal claims require dated primary sources.

## Table of contents

- [Model before tool](#model-before-tool)
- [Model families](#model-families)
- [Validation](#validation)
- [Responsible planning use](#responsible-planning-use)

## Model before tool

A model is a simplified representation used to explore mechanisms, scenarios or decisions. State the system boundary, time step, spatial unit, inputs, parameters, assumptions and intended use. Distinguish calibration (choosing parameters), validation (testing on independent evidence) and scenario analysis (conditional outcomes).

## Model families

| Family | Example planning question | Minimum evidence |
|---|---|---|
| Transport assignment / demand | How might trips respond to network or land-use changes? | Counts, travel survey, network, mode and time calibration |
| Cellular automata (CA) | Where might land-cover transitions occur under rules? | Historical maps, transition rules, constraints, out-of-sample check |
| Agent-based model (ABM) | How could heterogeneous actors interact? | Behavioural evidence, transparent rules, sensitivity analysis |
| Land-use transport interaction | How could accessibility and development co-evolve? | Linked models, consistent geography, calibration and uncertainty |
| Microclimate / computational fluid dynamics | How may design change local heat or wind? | Boundary conditions, material data, field observations, validation |
| Hydrology / drainage | How may rainfall translate to runoff or inundation? | Rainfall series, catchment, soil, drainage and calibration |

## Validation

Use a baseline and independent observations when possible. Test sensitivity to uncertain inputs, alternative structures and spatial/temporal resolution. Report errors in interpretable units; compare predictions with a naïve baseline. For scenario models, state that outputs answer “if these assumptions hold,” not “this will happen.” Record who set objectives and who bears harms.

## Responsible planning use

Models should help compare options and reveal assumptions, not replace deliberation. For ENVI-met or other microclimate tools, local weather, geometry, materials and sensor placement affect results; compare simulated and observed conditions. Avoid presenting a visually detailed simulation as validated merely because it looks realistic.

**Common mistakes:** calibrating and testing on the same data; tuning to one event; omitting displacement or behavioural response; treating model precision as predictive certainty.
