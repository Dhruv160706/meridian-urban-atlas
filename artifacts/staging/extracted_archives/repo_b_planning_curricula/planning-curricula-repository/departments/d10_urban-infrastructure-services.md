# D10: Urban infrastructure: water, sanitation, drainage, solid waste, energy, telecom

**Last verified:** 2026-10-25  
**Legend:** Verified / Partly verified / Seed-only / Unverified

## Table of contents

- [Overview](#overview)
- [Map of the field](#map-of-the-field)
- [Start here](#start-here)
- [How this is used in Indian planning practice](#how-this-is-used-in-indian-planning-practice)
- [Concept cards](#concept-cards)

## Overview

This file introduces urban infrastructure: water, sanitation, drainage, solid waste, energy, telecom.
It connects concepts with methods, policy and practice.
Every concept card states what has and has not been verified.
Use dated official sources before relying on a course or norm.
Coverage is an initial selection and remains incomplete.

## Map of the field

<pre class="mermaid">
graph TD
  integrated-urban-water-management["Integrated urban water management"]
  stormwater-runoff["Stormwater runoff"]
  integrated-urban-water-management --> stormwater-runoff
</pre>

## Start here

- Distinguish engineering guidance, mission rules and actual service quality.

## How this is used in Indian planning practice

Distinguish engineering guidance, mission rules and actual service quality.

## Concept cards

<a id="integrated-urban-water-management"></a>
### Integrated urban water management

- **ID / level / status:** integrated-urban-water-management / Intermediate / Partly verified
- **Definition:** A city-scale approach that coordinates water supply, wastewater, stormwater, ecosystems and reuse.
- **Explanation:** It links engineering with demand, equity, catchments and operations. Project boundaries should reflect hydrology and service conditions as well as municipal jurisdictions.
- **Formula / indicator:** Not applicable or not yet established.
- **Variables / worked example:** Not applicable.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** None recorded.
- **Related concepts:** stormwater-runoff
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** No exact course claim confirmed.
- **Readings:** r-amrut2, r-cpheeo
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** stormwater-runoff
- **Sources:** https://amrut.mohua.gov.in/uploads/AMRUT_2.0_Operational_Guidelines.pdf; https://cpheeo.gov.in/cms/manual-on-solid-waste-management.php
- **Tags:** method, infrastructure

<a id="stormwater-runoff"></a>
### Stormwater runoff

- **ID / level / status:** stormwater-runoff / Intermediate / Partly verified
- **Definition:** The portion of precipitation that flows over land or through drains rather than infiltrating, evaporating or being stored.
- **Explanation:** Runoff estimates depend on rainfall intensity, catchment properties and drainage design. Check local rainfall records and observed drainage behaviour.
- **Formula / indicator:** Rational method: Q = C i A, with unit conversion as required.
- **Variables / worked example:** No numeric design example until local rainfall data and units are selected.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** integrated-urban-water-management
- **Related concepts:** integrated-urban-water-management
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** No exact course claim confirmed.
- **Readings:** r-cpheeo
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** integrated-urban-water-management
- **Sources:** https://cpheeo.gov.in/cms/manual-on-solid-waste-management.php
- **Tags:** method, infrastructure, hydrology
