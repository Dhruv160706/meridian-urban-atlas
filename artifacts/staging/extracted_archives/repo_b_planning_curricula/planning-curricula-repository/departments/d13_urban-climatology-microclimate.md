# D13: Urban climatology, microclimate, thermal comfort, building-urban physics

**Last verified:** 2026-10-25  
**Legend:** Verified / Partly verified / Seed-only / Unverified

## Table of contents

- [Overview](#overview)
- [Map of the field](#map-of-the-field)
- [Start here](#start-here)
- [How this is used in Indian planning practice](#how-this-is-used-in-indian-planning-practice)
- [Concept cards](#concept-cards)

## Overview

This file introduces urban climatology, microclimate, thermal comfort, building-urban physics.
It connects concepts with methods, policy and practice.
Every concept card states what has and has not been verified.
Use dated official sources before relying on a course or norm.
Coverage is an initial selection and remains incomplete.

## Map of the field

<pre class="mermaid">
graph TD
  local-climate-zone["Local Climate Zone (LCZ)"]
  sky-view-factor["Sky-view factor (SVF)"]
  local-climate-zone --> sky-view-factor
</pre>

## Start here

- Measure shade, wind and heat exposure at relevant times and locations.

## How this is used in Indian planning practice

Measure shade, wind and heat exposure at relevant times and locations.

## Concept cards

<a id="local-climate-zone"></a>
### Local Climate Zone (LCZ)

- **ID / level / status:** local-climate-zone / Advanced / Seed-only
- **Definition:** A classification grouping built and land-cover types by morphology and surface characteristics for urban climate analysis.
- **Explanation:** Quality depends on local data, scale and field validation. An LCZ map does not replace measured microclimate or heat exposure.
- **Formula / indicator:** Not applicable or not yet established.
- **Variables / worked example:** Not applicable.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** None recorded.
- **Related concepts:** sky-view-factor
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** No exact course claim confirmed.
- **Readings:** r-delft-urbanism
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** sky-view-factor
- **Sources:** https://spa.ac.in/sites/default/files/2024-07/02_syllabus_pp.pdf; https://www.tudelft.nl/onderwijs/opleidingen/masters/aubs/msc-architecture-urbanism-and-building-sciences/master-tracks/urbanism/
- **Tags:** method, climate, urban-form

<a id="sky-view-factor"></a>
### Sky-view factor (SVF)

- **ID / level / status:** sky-view-factor / Advanced / Seed-only
- **Definition:** The fraction of the visible sky hemisphere seen from a point, used to characterize urban enclosure.
- **Explanation:** SVF influences radiative exchange and is one factor in local thermal conditions. Interpret it with shade, wind, materials, humidity and human activity.
- **Formula / indicator:** Sky-view factor is a fraction from 0 to 1 describing visible sky hemisphere.
- **Variables / worked example:** SVF 0.4 means about 40% of the sky dome is visible; it is not a temperature estimate.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** local-climate-zone
- **Related concepts:** local-climate-zone
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** No exact course claim confirmed.
- **Readings:** r-delft-urbanism
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** local-climate-zone
- **Sources:** https://spa.ac.in/sites/default/files/2024-07/02_syllabus_pp.pdf; https://www.tudelft.nl/onderwijs/opleidingen/masters/aubs/msc-architecture-urbanism-and-building-sciences/master-tracks/urbanism/
- **Tags:** indicator, microclimate
