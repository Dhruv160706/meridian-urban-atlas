# D18: Spatial statistics, econometrics, quantitative methods, complexity and modelling

**Last verified:** 2026-10-25  
**Legend:** Verified / Partly verified / Seed-only / Unverified

## Table of contents

- [Overview](#overview)
- [Map of the field](#map-of-the-field)
- [Start here](#start-here)
- [How this is used in Indian planning practice](#how-this-is-used-in-indian-planning-practice)
- [Concept cards](#concept-cards)

## Overview

This file introduces spatial statistics, econometrics, quantitative methods, complexity and modelling.
It connects concepts with methods, policy and practice.
Every concept card states what has and has not been verified.
Use dated official sources before relying on a course or norm.
Coverage is an initial selection and remains incomplete.

## Map of the field

<pre class="mermaid">
graph TD
  spatial-autocorrelation["Spatial autocorrelation"]
  land-use-transport-feedback["Land-use and transport feedback"]
  spatial-autocorrelation --> land-use-transport-feedback
</pre>

## Start here

- Use reproducible workflows and avoid causal claims from descriptive clustering.

## How this is used in Indian planning practice

Use reproducible workflows and avoid causal claims from descriptive clustering.

## Concept cards

<a id="spatial-autocorrelation"></a>
### Spatial autocorrelation

- **ID / level / status:** spatial-autocorrelation / Advanced / Seed-only
- **Definition:** A measure of whether nearby observations have similar or dissimilar values under a stated weights structure.
- **Explanation:** Results depend on units and neighbour definitions. Clustering is descriptive evidence, not a causal explanation.
- **Formula / indicator:** Global Moran I = (n/S0) x [sum_i sum_j w_ij z_i z_j / sum_i z_i^2].
- **Variables / worked example:** A result requires a declared weights matrix and data; clustering alone is not causal.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** gis-data-model
- **Related concepts:** land-use-transport-feedback
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** iitkgp: Statistical Technique and Computer Programming
- **Readings:** r-mit-mcp
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** land-use-transport-feedback
- **Sources:** https://erp.iitkgp.ac.in/ERPWebServices/curricula/CurriculaSubjectsList.jsp?splCode=AR&stuType=PG; https://ced.berkeley.edu/city/degrees-admissions/master-of-city-planning
- **Tags:** method, spatial-statistics

<a id="land-use-transport-feedback"></a>
### Land-use and transport feedback

- **ID / level / status:** land-use-transport-feedback / Advanced / Seed-only
- **Definition:** A two-way process where transport access shapes location and development while land use shapes travel and service viability.
- **Explanation:** Infrastructure can reshape land values and activity, which then alter travel. Consider induced and distributional effects alongside travel-time benefits.
- **Formula / indicator:** Not applicable or not yet established.
- **Variables / worked example:** Not applicable.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** None recorded.
- **Related concepts:** spatial-autocorrelation
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** No exact course claim confirmed.
- **Readings:** r-cmp
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** spatial-autocorrelation
- **Sources:** https://mohua.gov.in/upload/uploadfiles/files/CMP%20Report%20Revised.pdf; https://dusp.mit.edu/masters
- **Tags:** model, transport, land-use
