# D17: Geoinformatics, GIS, remote sensing, photogrammetry, LiDAR, GEE, SDI

**Last verified:** 2026-10-25  
**Legend:** Verified / Partly verified / Seed-only / Unverified

## Table of contents

- [Overview](#overview)
- [Map of the field](#map-of-the-field)
- [Start here](#start-here)
- [How this is used in Indian planning practice](#how-this-is-used-in-indian-planning-practice)
- [Concept cards](#concept-cards)

## Overview

This file introduces geoinformatics, gis, remote sensing, photogrammetry, lidar, gee, sdi.
It connects concepts with methods, policy and practice.
Every concept card states what has and has not been verified.
Use dated official sources before relying on a course or norm.
Coverage is an initial selection and remains incomplete.

## Map of the field

<pre class="mermaid">
graph TD
  gis-data-model["GIS data model"]
  remote-sensing-classification["Remote-sensing land-cover classification"]
  gis-data-model --> remote-sensing-classification
</pre>

## Start here

- Validate maps with field evidence and document source and licence.

## How this is used in Indian planning practice

Validate maps with field evidence and document source and licence.

## Concept cards

<a id="gis-data-model"></a>
### GIS data model

- **ID / level / status:** gis-data-model / Foundation / Partly verified
- **Definition:** A representation of geographic features and attributes in vector, raster or network form with an explicit coordinate reference.
- **Explanation:** Choose the data model to fit the question. Record geometry, resolution, coordinate system, time, source and positional uncertainty.
- **Formula / indicator:** Not applicable or not yet established.
- **Variables / worked example:** Not applicable.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** None recorded.
- **Related concepts:** remote-sensing-classification
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** spa-delhi: Geo-Informatics for Planning I, spa-vijayawada: Advanced Geoinformatics, mit-dusp: Introduction to Spatial Analysis
- **Readings:** r-spa-delhi, r-spav-bplan-structure
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** remote-sensing-classification
- **Sources:** https://spa.ac.in/sites/default/files/2024-07/02_syllabus_pp.pdf; https://www.spav.ac.in/pdf/bplancourcestructure.pdf
- **Tags:** tool, method, spatial-data

<a id="remote-sensing-classification"></a>
### Remote-sensing land-cover classification

- **ID / level / status:** remote-sensing-classification / Intermediate / Partly verified
- **Definition:** A process assigning image pixels or objects to land-cover classes using spectral, spatial or temporal features.
- **Explanation:** Labels depend on training data, resolution, date and class definitions. Report validation design and errors; a classified image is not ground truth.
- **Formula / indicator:** NDVI = (NIR - Red) / (NIR + Red).
- **Variables / worked example:** If NIR is 0.6 and Red is 0.2, NDVI is 0.5; sensor and surface conditions matter.
- **Origin and critiques:** Seed attributions are unverified unless an original work is linked. Full intellectual genealogy and critiques remain open; no unsupported author/date attribution is asserted.
- **Prerequisites:** gis-data-model
- **Related concepts:** gis-data-model
- **Indian application:** Use a defined Indian planning boundary and record the institution, population, data year and legal context before making a local claim.
- **Global example:** Compare with programmes named in the global institute profiles; a city-specific case has not been independently audited in this first build.
- **Tools / data:** Possible tools: QGIS or ArcGIS Pro for spatial work; Python or R for analysis; Google Earth Engine for satellite processing; ENVI-met for microclimate only when calibrated observations support it.
- **Studio use:** Apply as an explicit analysis lens; show how evidence and uncertainty affect the plan or decision.
- **Institutes and courses:** No exact course claim confirmed.
- **Readings:** r-spav-bplan-syllabus
- **Common mistakes:** A map, indicator or plan is not, by itself, proof of implementation, causation or outcome.
- **Connect to:** gis-data-model
- **Sources:** https://spav.ac.in/pdf/bplansyllabus.pdf; https://spa.ac.in/sites/default/files/2024-07/02_syllabus_pp.pdf
- **Tags:** method, remote-sensing
