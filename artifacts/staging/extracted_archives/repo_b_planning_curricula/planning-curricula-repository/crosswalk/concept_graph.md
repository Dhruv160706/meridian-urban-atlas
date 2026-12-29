# Concept graph

**Last generated:** 2026-10-25  
Edges show recorded prerequisite or related-concept links; they do not imply causation.

## Table of contents

- [Graph](#graph)
- [Legend](#legend)

## Graph

<pre class="mermaid">
flowchart LR
  planning-history-and-theory["Planning history and theory"]
  cohort-component-projection["Cohort-component projection"]
  migration-and-population-change["Migration and population change"]
  statutory-development-plan["Statutory development plan"]
  floor-area-ratio["Floor area ratio (FAR) / floor space index (FSI)"]
  functional-region["Functional region"]
  regional-input-output-model["Regional input-output model"]
  four-stage-travel-demand-model["Four-stage travel demand model"]
  accessibility-measure["Accessibility"]
  housing-affordability["Housing affordability"]
  informal-housing-and-tenure["Informal housing and tenure security"]
  environmental-impact-assessment["Environmental impact assessment (EIA)"]
  ecological-suitability-analysis["Ecological suitability analysis"]
  climate-risk["Climate risk"]
  urban-greenhouse-gas-inventory["Urban greenhouse-gas inventory"]
  disaster-risk-reduction["Disaster risk reduction (DRR)"]
  integrated-urban-water-management["Integrated urban water management"]
  stormwater-runoff["Stormwater runoff"]
  urban-morphology["Urban morphology"]
  public-space-network["Public-space network"]
  historic-urban-landscape["Historic urban landscape"]
  adaptive-reuse["Adaptive reuse"]
  local-climate-zone["Local Climate Zone (LCZ)"]
  sky-view-factor["Sky-view factor (SVF)"]
  municipal-governance-and-74th-amendment["Municipal governance and the 74th Constitutional Amendment"]
  planning-law-and-development-control["Planning law and development control"]
  municipal-finance["Municipal finance"]
  land-value-capture["Land value capture (LVC)"]
  economic-base-analysis["Economic base analysis"]
  agglomeration-economies["Agglomeration economies"]
  gis-data-model["GIS data model"]
  remote-sensing-classification["Remote-sensing land-cover classification"]
  spatial-autocorrelation["Spatial autocorrelation"]
  land-use-transport-feedback["Land-use and transport feedback"]
  urban-digital-twin["Urban digital twin"]
  algorithmic-bias-in-urban-ai["Algorithmic bias in urban AI"]
  inclusive-planning["Inclusive planning"]
  coastal-risk-planning["Coastal risk planning"]
  cantonment-and-security-planning["Cantonment and security-linked planning"]
  peri-urban-food-systems["Peri-urban food systems"]
  participatory-planning["Participatory planning"]
  causal-inference-for-planning["Causal inference for planning"]
  professional-ethics["Professional ethics in planning"]
  planning-studio-pedagogy["Planning studio pedagogy"]
  southern-urbanism["Southern urbanism"]
  gender-responsive-planning["Gender-responsive planning"]
  right-to-the-city["Right to the city"]
  cohort-component-projection -->|related| migration-and-population-change
  floor-area-ratio -->|related| statutory-development-plan
  statutory-development-plan -->|prerequisite| floor-area-ratio
  functional-region -->|related| regional-input-output-model
  accessibility-measure -->|related| four-stage-travel-demand-model
  four-stage-travel-demand-model -->|prerequisite| accessibility-measure
  housing-affordability -->|related| informal-housing-and-tenure
  ecological-suitability-analysis -->|related| environmental-impact-assessment
  climate-risk -->|related| urban-greenhouse-gas-inventory
  integrated-urban-water-management -->|related| stormwater-runoff
  integrated-urban-water-management -->|prerequisite| stormwater-runoff
  public-space-network -->|related| urban-morphology
  adaptive-reuse -->|related| historic-urban-landscape
  local-climate-zone -->|related| sky-view-factor
  local-climate-zone -->|prerequisite| sky-view-factor
  municipal-governance-and-74th-amendment -->|related| planning-law-and-development-control
  land-value-capture -->|related| municipal-finance
  agglomeration-economies -->|related| economic-base-analysis
  gis-data-model -->|related| remote-sensing-classification
  gis-data-model -->|prerequisite| remote-sensing-classification
  gis-data-model -->|prerequisite| spatial-autocorrelation
  land-use-transport-feedback -->|related| spatial-autocorrelation
  gis-data-model -->|prerequisite| urban-digital-twin
  algorithmic-bias-in-urban-ai -->|related| urban-digital-twin
  gender-responsive-planning -->|related| inclusive-planning
  cohort-component-projection -->|prerequisite| causal-inference-for-planning
  right-to-the-city -->|related| southern-urbanism
</pre>

## Legend

- `prerequisite`: a recorded learning dependency.
- `related`: a recorded conceptual connection.
- Missing links are not inferred.
