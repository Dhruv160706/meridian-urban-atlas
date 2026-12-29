/* Place-based planning methods and deliverables for the Planning Studio.
   These are prompts to scope locally, not a universal mandatory checklist. */
window.STUDIO_TOOLKIT_CORE={
  surveys:[
    {title:"Plans, policy and source audit",detail:"Collect current statutory plans, policies, project records and maps; record status, date, scale and gaps."},
    {title:"Site reconnaissance and transect walk",detail:"Walk a safe, representative route; record date, time, weather, access, barriers, valued places and exceptions."},
    {title:"Land, building and public-space inventory",detail:"Use a declared sample or mapped boundary to record use, condition, access and visible change."},
    {title:"Service and infrastructure audit",detail:"Map facilities, networks, observed access and reported service gaps; verify capacity with the responsible agency."},
    {title:"Stakeholder interviews or focus groups",detail:"Use a short neutral guide, accessible formats, consent and an anonymised note-taking plan."},
    {title:"Participatory mapping and validation",detail:"Invite people to map routes, risks, assets and priorities; record who was represented and disagreements."},
    {title:"Household, business or user survey",detail:"Use only when the question needs it; define sampling, language, consent, privacy, non-response and analysis before collection."},
    {title:"Time-based observation / counts",detail:"Repeat at suitable periods and days; log counting rules, observer position, sample limits and unusual conditions."}
  ],
  analyses:[
    {title:"Existing conditions and change analysis",detail:"Compare uses, built form, population or service patterns across compatible dates and boundaries."},
    {title:"GIS overlay and spatial suitability",detail:"Document input dates, resolution, exclusions and weights; show uncertainty instead of hiding it in a single score."},
    {title:"Access, network and catchment analysis",detail:"Test realistic routes and travel modes; validate network assumptions and barriers on the ground."},
    {title:"Equity and distributional analysis",detail:"Disaggregate impacts where lawful and safe; ask who gains, pays, moves or remains underserved."},
    {title:"Policy, statutory and institutional review",detail:"Check plan consistency, mandates and approvals with current instruments and the responsible authority."},
    {title:"Alternatives and trade-off appraisal",detail:"Compare a do-minimum and feasible alternatives against agreed criteria, affected groups, cost and uncertainty."},
    {title:"Financial and lifecycle appraisal",detail:"State quantities, unit rates, funding assumptions, operation and maintenance; distinguish estimate from approved budget."},
    {title:"Climate, hazard and environmental screening",detail:"Separate hazard, exposure and vulnerability; screen for required specialist or statutory assessment."}
  ],
  proposals:[
    {title:"Protect, retain or restore",detail:"Safeguard valued places, ecological functions, rights, livelihoods or existing networks where evidence supports it."},
    {title:"Repair, retrofit or upgrade in place",detail:"Improve access, services, safety or public space while planning for maintenance and disruption."},
    {title:"Reallocate land, streets or public space",detail:"Test who gains and loses space, access, parking, loading, shade and street activity."},
    {title:"Add or redistribute housing and services",detail:"Link development capacity to affordability, infrastructure, tenure and service capacity."},
    {title:"Nature-based and risk-reduction measures",detail:"Pair spatial protection or green-blue measures with land, agency, maintenance and residual-risk plans."},
    {title:"Policy, regulatory or design-control change",detail:"Specify the authority, clause, transition, enforcement capacity and distributional effect."},
    {title:"Phased programme and quick actions",detail:"Sequence near-term actions with dependencies, responsible owners, funding path and review points."},
    {title:"Institutional, participation or finance mechanism",detail:"Name who decides, delivers, pays, maintains, reports and resolves grievances."}
  ],
  deliverables:[
    {title:"Context, base-map and evidence atlas",detail:"Maps, source register, survey method, limitations and validated observations."},
    {title:"Existing land-use plan and issue map",detail:"A dated, sourced baseline with a clear legend, boundary and classification method."},
    {title:"Alternatives with comparison matrix",detail:"A do-minimum and place-specific options with criteria, trade-offs and affected groups."},
    {title:"Preferred land-use / structure plan",detail:"Spatial proposal at an appropriate scale, with assumptions and links to the applicable plan."},
    {title:"Implementation mechanism and action matrix",detail:"Responsible agency, instrument, approval, partner, funding path, dependency and milestone."},
    {title:"Phasing, capital programme and monitoring framework",detail:"Sequence, triggers, indicators, data owner and review schedule."},
    {title:"Financial appraisal and funding strategy",detail:"Transparent quantities, rates, lifecycle costs and funding scenarios; label indicative estimates."},
    {title:"Project report / DPR package",detail:"Scope only to the available design and engineering evidence; technical designs and estimates need qualified review."},
    {title:"EIA / environmental assessment",detail:"First screen for legal applicability; a statutory EIA requires the prescribed process and qualified practitioners."},
    {title:"SIA, resettlement and livelihood safeguards",detail:"Assess impacts and safeguards where relevant; follow applicable law and include affected people."},
    {title:"Disaster risk mitigation and preparedness plan",detail:"Map risk pathways, protective actions, residual risk, responsible agencies and maintenance."},
    {title:"Participation, grievance and disclosure record",detail:"Summarise who participated, how feedback changed choices, unresolved concerns and response route."}
  ]
};

window.STUDIO_TOOLKITS={
  "urban-area":{
    surveys:[
      {title:"Plot-by-plot land use and built-form survey",detail:"Record use, vacancy, access, height or condition using a consistent sample and map."},
      {title:"Housing, tenure and livelihood scan",detail:"Include renters, informal workers and displacement concerns without collecting unnecessary identifiers."},
      {title:"Street activity and public-realm observation",detail:"Observe frontage, crossings, shade, barriers and use at more than one time window."}
    ],
    analyses:[
      {title:"Land-use mix, density and development capacity",detail:"State what is measured and check infrastructure, tenure and ecological constraints."},
      {title:"Facility catchments and service gaps",detail:"Use network routes and facility capacity where available; do not equate straight-line distance with access."},
      {title:"Plan / DCR consistency and land constraints",detail:"Map applicable controls, ownership evidence and approvals; flag items needing legal verification."}
    ],
    proposals:[
      {title:"Neighbourhood structure and land-use alternatives",detail:"Show intensification, conservation, public-space and service trade-offs by location."},
      {title:"Affordable housing, mixed use and local-service package",detail:"Tie development permissions to locally relevant affordability and infrastructure measures."},
      {title:"Public-realm and street-network improvements",detail:"Prioritise continuous, accessible routes and the spaces residents identify as important."}
    ],
    deliverables:[
      {title:"Existing land-use and built-form plan",detail:"Dated and field-checked base condition with classification notes."},
      {title:"Proposed land-use / neighbourhood structure plan",detail:"Spatial proposal with an alternatives matrix, key controls and phasing."},
      {title:"Area plan implementation and monitoring schedule",detail:"Actions, responsible bodies, development-control links and indicators."}
    ]
  },
  regional:{
    surveys:[
      {title:"Settlement, service and facility inventory",detail:"Record settlement roles, service levels, capacity and data date across the region."},
      {title:"Commuting, freight and market-flow evidence",detail:"Use official flow data or a transparent sample; label proxy or inferred flows."},
      {title:"Watershed, livelihood and peri-urban transects",detail:"Visit contrasting rural, peri-urban and urban locations with local consent."}
    ],
    analyses:[
      {title:"Settlement hierarchy and functional catchments",detail:"Compare service and economic relationships, not just population rank."},
      {title:"Cross-boundary infrastructure and flow analysis",detail:"Trace transport, water, waste, energy and commuting dependencies."},
      {title:"Ecological thresholds and growth pressure",detail:"Overlay protected assets, agricultural land, floodplains and infrastructure proposals."}
    ],
    proposals:[
      {title:"Polycentric settlement and service strategy",detail:"Strengthen appropriate centres while protecting the rural systems they depend on."},
      {title:"Regional corridor and public-transport coordination",detail:"Align transport, land use and inter-agency responsibilities."},
      {title:"Watershed, farmland and ecological protection framework",detail:"Connect protection rules, livelihoods, local institutions and maintenance."}
    ],
    deliverables:[
      {title:"Regional settlement and functional-area plan",detail:"Show hierarchy, linkages, administrative fit and boundary limitations."},
      {title:"Regional transport, infrastructure and ecological framework",detail:"Identify cross-boundary priorities, dependencies and no-go constraints."},
      {title:"Inter-agency implementation and financing matrix",detail:"Assign each action to a competent body, funding route and review cycle."}
    ]
  },
  transport:{
    surveys:[
      {title:"Classified traffic, turning and pedestrian counts",detail:"Set safe locations, intervals, days and movement definitions before counting."},
      {title:"Public-transport service and interchange audit",detail:"Record frequency, reliability, crowding, walk access and transfer conditions."},
      {title:"Walking, cycling and universal-access audit",detail:"Check continuous paths, crossings, gradients, obstructions, shade and desire lines."},
      {title:"Origin-destination or intercept survey",detail:"Use a sampling and consent plan; anonymise and minimise personal data."},
      {title:"Parking, loading, kerb-use and road-safety review",detail:"Combine timed observation with verified crash records and agency data."}
    ],
    analyses:[
      {title:"Multimodal access to jobs and essential services",detail:"Compare groups and modes using realistic routes, fares and service availability."},
      {title:"Network continuity, bottlenecks and interchange",detail:"Map missing links and conflicts; do not infer capacity from a diagram alone."},
      {title:"Safety, affordability, emissions and distribution",detail:"Use observed or official measures and state coverage gaps."},
      {title:"Demand or capacity modelling (only if calibrated data exist)",detail:"Document inputs and validation; an uncalibrated model is exploratory, not predictive."}
    ],
    proposals:[
      {title:"Walking, cycling and safe-crossing package",detail:"Prioritise continuous networks, accessibility and conflict reduction."},
      {title:"Transit service, interchange and priority package",detail:"Coordinate stops, frequency, transfers, operations and street design."},
      {title:"Parking, kerb and freight management",detail:"Allocate scarce kerb space with clear access and delivery rules."},
      {title:"Junction / corridor concept options",detail:"Show right-of-way, safety, access and implementation trade-offs."}
    ],
    deliverables:[
      {title:"Transport and mobility plan",detail:"Mode hierarchy, network priorities, services, policy and phasing."},
      {title:"Street / junction / station-area concept sheets",detail:"Concept-level drawings with scope and design-review caveats."},
      {title:"Transport project appraisal and delivery plan",detail:"Compare access, safety, cost and equity with agency and funding responsibilities."}
    ]
  },
  "dcr-urban-design":{
    surveys:[
      {title:"Street-section, frontage and block survey",detail:"Record width, edge conditions, access, shade, activity and public-private interface."},
      {title:"Building-height, setback and plot sample",detail:"State the sample and measurement method; distinguish observed form from approved records."},
      {title:"Pedestrian, universal-design and public-life observation",detail:"Audit movement and use across times and user groups."}
    ],
    analyses:[
      {title:"Written DCR versus built-outcome review",detail:"Identify apparent gaps without making unsupported legal compliance findings."},
      {title:"Public-realm comfort, access and frontage analysis",detail:"Compare shade, crossings, enclosure, active edges and service access."},
      {title:"Rule alternatives and feasibility test",detail:"Test clarity, enforcement, fire access, servicing, affordability and transition."}
    ],
    proposals:[
      {title:"Street and block design alternatives",detail:"Illustrate access, frontage, public space and built-form relationships."},
      {title:"DCR / zoning amendments or design guidelines",detail:"Use clear definitions, authority, exceptions, transition and enforcement steps."},
      {title:"Heritage, climate and public-access safeguards",detail:"Embed context-specific safeguards in design and approval processes."}
    ],
    deliverables:[
      {title:"Street, block and frontage survey atlas",detail:"Photos or drawings with date, location precision and access permissions."},
      {title:"Urban-design framework and street-section set",detail:"Design options, public-realm priorities and implementation scope."},
      {title:"Annotated DCR / design-control schedule",detail:"Recommended clauses clearly separated from current law and rules."}
    ]
  },
  "housing-community":{
    surveys:[
      {title:"Household and housing-condition sample",detail:"Consent first; avoid recording names or entering homes unless explicitly agreed."},
      {title:"Tenure, rent and livelihood assessment",detail:"Record evidence limits and include tenants, migrants and informal workers."},
      {title:"Basic services, access and hazard mapping",detail:"Combine settlement walk, participatory mapping and agency service records."},
      {title:"Community priorities and safeguards workshop",detail:"Use accessible formats and record differences, concerns and non-participation."}
    ],
    analyses:[
      {title:"Housing adequacy and service-gap analysis",detail:"Show coverage and reliability separately; validate facility capacity."},
      {title:"Tenure, displacement and affordability risk",detail:"Do not infer legal title; identify issues for competent review."},
      {title:"Upgrade, redevelopment and relocation alternatives",detail:"Compare rights, livelihood, affordability, services, risk and return conditions."}
    ],
    proposals:[
      {title:"In-situ settlement upgrading",detail:"Prioritise services, access and housing improvements residents identify."},
      {title:"Incremental housing and serviced-plot options",detail:"Tie growth to safety, basic services, tenure pathways and affordability."},
      {title:"Redevelopment / relocation with rights safeguards",detail:"Use only where justified; specify consent, return, compensation and grievance tests."},
      {title:"Livelihood, public-space and service protection",detail:"Prevent physical works from severing income and care networks."}
    ],
    deliverables:[
      {title:"Community-informed settlement upgrading plan",detail:"Show priorities, service standards, phasing and resident validation."},
      {title:"SIA / resettlement and livelihood safeguard framework",detail:"Scope to actual impacts and applicable rules; include affected people."},
      {title:"Grievance, return / relocation and monitoring protocol",detail:"Name a responsible agency, accessible route and public review dates."}
    ]
  },
  "climate-ecology":{
    surveys:[
      {title:"Heat, shade and outdoor-comfort transect",detail:"Repeat at relevant times and record weather, shade and vulnerable users."},
      {title:"Drainage, waterbody and flood-mark survey",detail:"Check safe access and verify mapped drainage with the responsible agency."},
      {title:"Tree, habitat and ecological-asset inventory",detail:"Use appropriate expertise; avoid disturbance and sensitive-species disclosure."},
      {title:"Climate-risk and lived-experience interviews",detail:"Separate observed events, participant accounts and modelled projections."}
    ],
    analyses:[
      {title:"Hazard, exposure and vulnerability pathways",detail:"Keep components visible; explain data year, resolution and uncertainty."},
      {title:"Watershed, drainage and blue-green network analysis",detail:"Check upstream-downstream effects and maintenance responsibilities."},
      {title:"Heat exposure and shade-access analysis",detail:"Compare routes and affected groups, not only average canopy or temperature."},
      {title:"Environmental assessment scoping",detail:"Screen applicable requirements; specialist statutory assessment may be needed."}
    ],
    proposals:[
      {title:"Protect floodplains, wetlands and ecological corridors",detail:"Pair mapped protection with authority, land-management and community measures."},
      {title:"Blue-green and nature-based infrastructure",detail:"Specify space, design ownership, maintenance and residual risk."},
      {title:"Heat-health and shaded-route programme",detail:"Prioritise exposed places and groups with health and public-space partners."},
      {title:"Disaster preparedness and resilient service continuity",detail:"Link spatial measures to warning, evacuation, emergency access and recovery."}
    ],
    deliverables:[
      {title:"Climate-risk / ecological structure plan",detail:"Show hazards, assets, protections, actions and uncertainty."},
      {title:"Disaster risk mitigation and preparedness plan",detail:"Assign agencies, timelines, warning / response roles and maintenance."},
      {title:"EIA / environmental management package where required",detail:"Use the prescribed process and qualified practitioners where statutory triggers apply."}
    ]
  },
  "infrastructure-dpr":{
    surveys:[
      {title:"Asset inventory and condition survey",detail:"Record asset type, location, condition, owner and evidence date."},
      {title:"Service reliability and coverage assessment",detail:"Combine user reports with verified service records and capacity data."},
      {title:"Utility, right-of-way and land-availability check",detail:"Identify conflicts and permissions; verify with custodial agencies."},
      {title:"Capital projects, contracts and O&M record review",detail:"Distinguish proposed, sanctioned, tendered, active and completed works."}
    ],
    analyses:[
      {title:"Demand, capacity and network-gap analysis",detail:"State population, service and engineering assumptions; validate with providers."},
      {title:"Lifecycle, O&M and fiscal affordability",detail:"Include operation, staffing, renewal and funding source, not just capital cost."},
      {title:"Climate, hazard and interdependency analysis",detail:"Check cascading service risks and alternatives for resilience."},
      {title:"Project options, readiness and cost-benefit comparison",detail:"Use transparent quantities and uncertainty; separate screening from full appraisal."}
    ],
    proposals:[
      {title:"Repair and optimise existing assets",detail:"Test demand management and operational fixes before new build."},
      {title:"Network extension or capacity improvement",detail:"Sequence to service gaps, land readiness and receiving-system capacity."},
      {title:"Nature-based / decentralised service options",detail:"Compare performance, land needs, ownership and long-term care."},
      {title:"Resilient, redundant or emergency-service upgrades",detail:"Prioritise critical facilities and continuity requirements."}
    ],
    deliverables:[
      {title:"Infrastructure investment and sequencing plan",detail:"Prioritised projects, service outcomes, dependencies and delivery owners."},
      {title:"Indicative financial / economic appraisal",detail:"Document quantities, cost year, rates, benefits and sensitivity assumptions."},
      {title:"DPR / feasibility package",detail:"Detailed engineering, safeguards, estimates and approvals require qualified specialists."},
      {title:"EIA, SIA and disaster-risk studies where triggered",detail:"Scope each under applicable law; avoid presenting screening as statutory clearance."}
    ]
  },
  "governance-implementation":{
    surveys:[
      {title:"Agency and mandate interviews",detail:"Ask about decision rights, approvals, data and delivery responsibilities."},
      {title:"Plan-to-budget and project-status trace",detail:"Follow selected actions through plans, budget, procurement, delivery and maintenance."},
      {title:"Participation, grievance and disclosure review",detail:"Check who participates, how feedback is recorded and how complaints are resolved."},
      {title:"Staffing, finance and implementation-capacity scan",detail:"Use public documents and authorised interviews; distinguish planned from available resources."}
    ],
    analyses:[
      {title:"Institutional and decision-rights map",detail:"Separate formal authority, coordination role and actual delivery responsibility."},
      {title:"Fiscal, funding and implementation-gap analysis",detail:"Identify recurring costs, conditional grants and unfunded mandates."},
      {title:"Stakeholder influence and distributional analysis",detail:"Show who can shape decisions and whose costs or risks may be overlooked."},
      {title:"Plan, budget and outcome monitoring review",detail:"Compare stated targets with traceable outputs and data quality."}
    ],
    proposals:[
      {title:"Inter-agency coordination or special-purpose mechanism",detail:"Give it a mandate, convenor, decision path, data access and sunset / review test."},
      {title:"Budget, funding and value-capture pathway",detail:"Name the legal route, eligible use, accountable fund holder and equity safeguards."},
      {title:"Public disclosure, participation and grievance improvements",detail:"Set accessible information, response timelines and evidence of feedback uptake."},
      {title:"Phased implementation and accountability compact",detail:"Assign owner, budget, milestone, dependency and public progress indicator."}
    ],
    deliverables:[
      {title:"Institutional implementation mechanism",detail:"Mandates, approvals, delivery partners, coordination and accountability."},
      {title:"Financial appraisal and funding strategy",detail:"Costs, funding sources, recurring obligations and affordability assumptions."},
      {title:"Implementation action matrix and DPR readiness list",detail:"Near-term steps, owners and technical studies required before detailed project design."},
      {title:"Monitoring, reporting and grievance framework",detail:"Indicators, data custodians, public reporting and review schedule."}
    ]
  }
};
