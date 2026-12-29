# D02: Human settlements, demography, urban and rural sociology, anthropology

**Last verified:** 2026-10-25  
**Legend:** Verified / Partly verified / Seed-only / Unverified

## Table of contents

- [Overview](#overview)
- [Map of the field](#map-of-the-field)
- [Start here](#start-here)
- [How this is used in Indian planning practice](#how-this-is-used-in-indian-planning-practice)
- [Concept cards](#concept-cards)

## Overview

This file introduces human settlements, demography, urban and rural sociology, anthropology.
It connects concepts with methods, policy and practice.
Every concept card states what has and has not been verified.
Use dated official sources before relying on a course or norm.
Coverage is an initial selection and remains incomplete.

## Map of the field

<pre class="mermaid">
graph TD
  cohort-component-projection["Cohort-component projection"]
  migration-and-population-change["Migration and population change"]
  cohort-component-projection --> migration-and-population-change
</pre>

## Start here

- State boundary and population year, and protect identities in field data.

## How this is used in Indian planning practice

State boundary and population year, and protect identities in field data.

## Concept cards

<a id="cohort-component-projection"></a>
### Cohort-component projection

- **ID / level / status:** cohort-component-projection / Intermediate / Partly verified
- **Definition:** A population projection that advances age-sex cohorts using fertility, mortality and migration assumptions.
- **Explanation:** It exposes assumptions rather than applying one growth rate to everyone. Scenarios are conditional estimates, not certainties.
- **Formula / indicator:** P(t+1) = P(t) + births - deaths + net migration, applied by cohort where data allow.
- **Variables / worked example:** Hypothetical: 1,000 people + 20 births - 8 deaths + 15 net migration = 1,027 before cohort allocation.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** None recorded.
- **Related concepts:** migration-and-population-change
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** spa-vijayawada: Planning Techniques
- **Readings:** r-census, r-census-d05
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** migration-and-population-change
- **Sources:** https://censusindia.gov.in/census.website/en/data; https://censusindia.gov.in/nada/index.php/catalog/10840
- **Tags:** method, demography

<a id="migration-and-population-change"></a>
### Migration and population change

- **ID / level / status:** migration-and-population-change / Foundation / Partly verified
- **Definition:** Migration is a change in usual residence across a defined boundary and reference period.
- **Explanation:** Measures depend on residence, duration, reason and boundary definitions. Tables support description but do not explain why people move or include everyone missed by enumeration.
- **Formula / indicator:** Not applicable or not yet established.
- **Variables / worked example:** Not applicable.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** None recorded.
- **Related concepts:** cohort-component-projection
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** spa-delhi: Introduction to Social Science
- **Readings:** r-census-d05
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** cohort-component-projection
- **Sources:** https://censusindia.gov.in/census.website/en/data; https://censusindia.gov.in/nada/index.php/catalog/10840
- **Tags:** method, data
