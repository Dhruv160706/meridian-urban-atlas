# D05: Transport planning, traffic engineering, logistics, mobility, aviation, ports

**Last verified:** 2026-10-25  
**Legend:** Verified / Partly verified / Seed-only / Unverified

## Table of contents

- [Overview](#overview)
- [Map of the field](#map-of-the-field)
- [Start here](#start-here)
- [How this is used in Indian planning practice](#how-this-is-used-in-indian-planning-practice)
- [Concept cards](#concept-cards)

## Overview

This file introduces transport planning, traffic engineering, logistics, mobility, aviation, ports.
It connects concepts with methods, policy and practice.
Every concept card states what has and has not been verified.
Use dated official sources before relying on a course or norm.
Coverage is an initial selection and remains incomplete.

## Map of the field

<pre class="mermaid">
graph TD
  four-stage-travel-demand-model["Four-stage travel demand model"]
  accessibility-measure["Accessibility"]
  four-stage-travel-demand-model --> accessibility-measure
</pre>

## Start here

- Use locally grounded travel surveys and examine access to jobs and services.

## How this is used in Indian planning practice

Use locally grounded travel surveys and examine access to jobs and services.

## Concept cards

<a id="four-stage-travel-demand-model"></a>
### Four-stage travel demand model

- **ID / level / status:** four-stage-travel-demand-model / Advanced / Partly verified
- **Definition:** A model family that estimates trip generation, distribution, mode choice and traffic assignment in sequence.
- **Explanation:** The sequence structures scenario comparison, but aggregation and behavioural assumptions can hide lived travel choices. Validate outputs before treating them as forecasts.
- **Formula / indicator:** Not applicable or not yet established.
- **Variables / worked example:** Not applicable.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** None recorded.
- **Related concepts:** accessibility-measure
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** iitkgp: Transportation Planning and Traffic Engineering
- **Readings:** r-cmp
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** accessibility-measure
- **Sources:** https://mohua.gov.in/upload/uploadfiles/files/CMP%20Report%20Revised.pdf; https://www.civil.iitb.ac.in/academics; https://dusp.mit.edu/masters
- **Tags:** method, transport

<a id="accessibility-measure"></a>
### Accessibility

- **ID / level / status:** accessibility-measure / Intermediate / Partly verified
- **Definition:** The ease with which people can reach opportunities using available transport, time, cost and personal capabilities.
- **Explanation:** Accessibility concerns destinations people value, not simply vehicle speed or road length. Scores depend on opportunity weights, travel costs, modes and personal constraints.
- **Formula / indicator:** A_i = sum_j O_j f(c_ij).
- **Variables / worked example:** 100 jobs weighted 0.8 plus 50 weighted 0.4 gives score 100.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** four-stage-travel-demand-model
- **Related concepts:** four-stage-travel-demand-model
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** No exact course claim confirmed.
- **Readings:** r-cmp
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** four-stage-travel-demand-model
- **Sources:** https://mohua.gov.in/upload/uploadfiles/files/CMP%20Report%20Revised.pdf; https://ced.berkeley.edu/city/degrees-admissions/master-of-city-planning; https://www.ucl.ac.uk/prospective-students/graduate/taught-degrees/spatial-planning-msc
- **Tags:** indicator, transport
