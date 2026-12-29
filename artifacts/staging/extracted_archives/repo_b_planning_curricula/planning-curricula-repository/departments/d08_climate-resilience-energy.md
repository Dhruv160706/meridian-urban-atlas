# D08: Climate change: mitigation, adaptation, resilience, energy transition

**Last verified:** 2026-10-25  
**Legend:** Verified / Partly verified / Seed-only / Unverified

## Table of contents

- [Overview](#overview)
- [Map of the field](#map-of-the-field)
- [Start here](#start-here)
- [How this is used in Indian planning practice](#how-this-is-used-in-indian-planning-practice)
- [Concept cards](#concept-cards)

## Overview

This file introduces climate change: mitigation, adaptation, resilience, energy transition.
It connects concepts with methods, policy and practice.
Every concept card states what has and has not been verified.
Use dated official sources before relying on a course or norm.
Coverage is an initial selection and remains incomplete.

## Map of the field

<pre class="mermaid">
graph TD
  climate-risk["Climate risk"]
  urban-greenhouse-gas-inventory["Urban greenhouse-gas inventory"]
  climate-risk --> urban-greenhouse-gas-inventory
</pre>

## Start here

- Compare city action with the active India NDC and relevant state plan.

## How this is used in Indian planning practice

Compare city action with the active India NDC and relevant state plan.

## Concept cards

<a id="climate-risk"></a>
### Climate risk

- **ID / level / status:** climate-risk / Intermediate / Partly verified
- **Definition:** Potential adverse consequences arising from interactions among climate hazards, exposure and vulnerability.
- **Explanation:** Risk is place- and group-specific. Map who and what is exposed, why sensitivity differs and what response capacity exists; a hazard map alone is not a risk assessment.
- **Formula / indicator:** Not applicable or not yet established.
- **Variables / worked example:** Not applicable.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** None recorded.
- **Related concepts:** urban-greenhouse-gas-inventory
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** ucl-bartlett: Sustainable Development Goals, Climate Action and Spatial Planning
- **Readings:** r-ndc2026, r-sapcc, r-sendai
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** urban-greenhouse-gas-inventory
- **Sources:** https://unfccc.int/sites/default/files/2026-04/INDIA%20NDC%202031-35.pdf; https://moef.gov.in/state-action-plan-on-climate-change; https://www.undrr.org/publication/sendai-framework-disaster-risk-reduction-2015-2030
- **Tags:** climate, indicator, policy

<a id="urban-greenhouse-gas-inventory"></a>
### Urban greenhouse-gas inventory

- **ID / level / status:** urban-greenhouse-gas-inventory / Advanced / Partly verified
- **Definition:** An accounting of greenhouse-gas emissions for a city boundary, sector and reporting period.
- **Explanation:** An inventory organizes activity data, emission factors, gases and boundary rules. It is a mitigation baseline, not proof that a policy caused change.
- **Formula / indicator:** Emissions = activity data x emission factor, summed under a declared boundary.
- **Variables / worked example:** 10,000 kWh x 0.5 kg CO2e/kWh = 5,000 kg CO2e for a hypothetical source.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** None recorded.
- **Related concepts:** climate-risk
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** No exact course claim confirmed.
- **Readings:** r-ndc2026, r-ndc2022
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** climate-risk
- **Sources:** https://unfccc.int/sites/default/files/2026-04/INDIA%20NDC%202031-35.pdf; https://unfccc.int/sites/default/files/NDC/2022-08/India%20Updated%20First%20Nationally%20Determined%20Contrib.pdf
- **Tags:** method, climate, indicator
