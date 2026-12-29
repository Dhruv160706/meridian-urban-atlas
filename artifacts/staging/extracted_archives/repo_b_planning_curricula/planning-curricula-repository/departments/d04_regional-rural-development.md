# D04: Regional, rural and international development planning

**Last verified:** 2026-10-25  
**Legend:** Verified / Partly verified / Seed-only / Unverified

## Table of contents

- [Overview](#overview)
- [Map of the field](#map-of-the-field)
- [Start here](#start-here)
- [How this is used in Indian planning practice](#how-this-is-used-in-indian-planning-practice)
- [Concept cards](#concept-cards)

## Overview

This file introduces regional, rural and international development planning.
It connects concepts with methods, policy and practice.
Every concept card states what has and has not been verified.
Use dated official sources before relying on a course or norm.
Coverage is an initial selection and remains incomplete.

## Map of the field

<pre class="mermaid">
graph TD
  functional-region["Functional region"]
  regional-input-output-model["Regional input-output model"]
  functional-region --> regional-input-output-model
</pre>

## Start here

- Coordinate city-region flows with district and state institutions.

## How this is used in Indian planning practice

Coordinate city-region flows with district and state institutions.

## Concept cards

<a id="functional-region"></a>
### Functional region

- **ID / level / status:** functional-region / Intermediate / Partly verified
- **Definition:** A region defined by recurring flows and interactions around nodes, services or economic activity.
- **Explanation:** Commuting, freight, service use and administrative ties may imply different boundaries. Test a planning boundary against more than one flow or network.
- **Formula / indicator:** Not applicable or not yet established.
- **Variables / worked example:** Not applicable.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** None recorded.
- **Related concepts:** regional-input-output-model
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** No exact course claim confirmed.
- **Readings:** r-urdpfi, r-iitr-murp
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** regional-input-output-model
- **Sources:** https://mohua.gov.in/upload/uploadfiles/files/URDPFI%20Guidelines%20Vol%20I%283%29.pdf; https://iitr.ac.in/Departments/Architecture%20and%20Planning%20Department/Academics/Courses%20Structure.html; https://erp.iitkgp.ac.in/ERPWebServices/curricula/CurriculaSubjectsList.jsp?splCode=AR&stuType=PG
- **Tags:** method, spatial-analysis

<a id="regional-input-output-model"></a>
### Regional input-output model

- **ID / level / status:** regional-input-output-model / Advanced / Seed-only
- **Definition:** A model of inter-industry purchases and sales used to estimate production linkages.
- **Explanation:** The model uses a transactions table to represent direct and indirect requirements. Results depend on boundaries, coefficients and assumptions about prices and supply.
- **Formula / indicator:** x = (I - A)^(-1) y.
- **Variables / worked example:** Do not calculate without a declared input-output table and coefficient convention.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** None recorded.
- **Related concepts:** functional-region
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** No exact course claim confirmed.
- **Readings:** seed-fujita-krugman-venables
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** functional-region
- **Sources:** https://erp.iitkgp.ac.in/ERPWebServices/curricula/CurriculaSubjectsList.jsp?splCode=AR&stuType=PG
- **Tags:** method, economics
