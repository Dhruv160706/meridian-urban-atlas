# D03: Physical, urban and metropolitan planning, development control, urban renewal

**Last verified:** 2026-10-25  
**Legend:** Verified / Partly verified / Seed-only / Unverified

## Table of contents

- [Overview](#overview)
- [Map of the field](#map-of-the-field)
- [Start here](#start-here)
- [How this is used in Indian planning practice](#how-this-is-used-in-indian-planning-practice)
- [Concept cards](#concept-cards)

## Overview

This file introduces physical, urban and metropolitan planning, development control, urban renewal.
It connects concepts with methods, policy and practice.
Every concept card states what has and has not been verified.
Use dated official sources before relying on a course or norm.
Coverage is an initial selection and remains incomplete.

## Map of the field

<pre class="mermaid">
graph TD
  statutory-development-plan["Statutory development plan"]
  floor-area-ratio["Floor area ratio (FAR) / floor space index (FSI)"]
  statutory-development-plan --> floor-area-ratio
</pre>

## Start here

- Check the applicable state statute and local regulations before interpreting FAR or plan status.

## How this is used in Indian planning practice

Check the applicable state statute and local regulations before interpreting FAR or plan status.

## Concept cards

<a id="statutory-development-plan"></a>
### Statutory development plan

- **ID / level / status:** statutory-development-plan / Foundation / Partly verified
- **Definition:** A spatial plan prepared and approved under an applicable planning statute.
- **Explanation:** Plan names, adoption steps and legal effect vary by state. Distinguish adopted plans from strategies, visions and project reports.
- **Formula / indicator:** Not applicable or not yet established.
- **Variables / worked example:** Not applicable.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** None recorded.
- **Related concepts:** floor-area-ratio
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** ucl-bartlett: Spatial Planning: Concepts and Contexts
- **Readings:** r-urdpfi
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** floor-area-ratio
- **Sources:** https://mohua.gov.in/upload/uploadfiles/files/URDPFI%20Guidelines%20Vol%20I%283%29.pdf; https://ehcr.bhc.gov.in/items/90c3c2d2-05ae-4e0e-8735-ecbec3907f88
- **Tags:** policy, law, plan

<a id="floor-area-ratio"></a>
### Floor area ratio (FAR) / floor space index (FSI)

- **ID / level / status:** floor-area-ratio / Foundation / Partly verified
- **Definition:** The ratio of counted building floor area to the plot area defined by the applicable regulation.
- **Explanation:** Counted floor area, exemptions and plot denominator are jurisdiction-specific. Check local development control rules before comparing FAR/FSI.
- **Formula / indicator:** FAR = counted floor area / plot area.
- **Variables / worked example:** 2,000 m2 / 1,000 m2 = FAR 2.0; local exclusions may change the numerator.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** statutory-development-plan
- **Related concepts:** statutory-development-plan
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** No exact course claim confirmed.
- **Readings:** r-urdpfi
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** statutory-development-plan
- **Sources:** https://mohua.gov.in/upload/uploadfiles/files/URDPFI%20Guidelines%20Vol%20I%283%29.pdf; https://spa.ac.in/sites/default/files/2024-07/02_syllabus_pp.pdf
- **Tags:** norm, policy
