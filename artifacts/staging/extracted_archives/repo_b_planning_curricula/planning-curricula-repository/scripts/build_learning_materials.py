from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAMP = "2026-10-25"

DOCS = {
    "methods/quantitative_methods.md": ("Quantitative methods", "## Table of contents\n\n- [Choose a design](#choose-a-design)\n- [Core workflow](#core-workflow)\n- [Methods and checks](#methods-and-checks)\n- [Planning applications](#planning-applications)\n- [Common mistakes](#common-mistakes)", """
## Choose a design

Start with the decision or claim, not the software. Describe the unit of analysis (person, household, parcel, ward, trip or city), study population, geography, time period and estimand. Separate description, prediction and causal explanation: each needs different evidence.

## Core workflow

1. Write a question and a one-sentence hypothesis or descriptive objective.
2. Draw a causal or measurement diagram; list confounders, missing groups and assumptions.
3. Define the sampling frame, sample size logic, variables, units and data-quality checks before collection.
4. Inspect distributions, missingness, outliers and spatial/temporal dependence; keep a data dictionary.
5. Estimate the simplest suitable model, show uncertainty and test sensitivity to plausible alternatives.
6. Translate the result into a bounded planning implication. Preserve scripts, versions, input data references and decisions.

## Methods and checks

| Method | Planning use | Minimum check |
|---|---|---|
| Descriptive statistics and cross-tabs | Baselines, service gaps, household profiles | Denominators, weights, missing values, geography |
| Sampling and survey estimation | Household, travel or facility surveys | Coverage, nonresponse, clustering, design weights |
| Confidence intervals and tests | Compare groups or periods | Practical size, assumptions, multiple comparisons |
| Regression (linear, logistic, count) | Conditional association or prediction | Functional form, residuals, collinearity, clustered errors |
| Quasi-experimental designs | Estimate policy effects when assumptions fit | Pre-trends, treatment definition, spillovers, robustness |
| Time series and forecasting | Demand, population or climate scenarios | Structural breaks, forecast intervals, scenario assumptions |
| Spatial statistics | Clustering, autocorrelation and spatial relationships | Scale, boundary effects, dependence, multiple testing |

Formula template: **estimate = model(inputs; assumptions)**. Always state units, base year and what the estimate does not establish. A statistically significant coefficient alone does not establish causation or policy importance.

## Planning applications

For a service-access analysis, define the destination types, travel mode, network, acceptable travel time and population denominator. For housing affordability, distinguish asking price, transaction price, rent, household income and housing costs. For an intervention evaluation, record assignment, implementation date, comparison group and possible displacement.

In India, do not silently combine census, administrative and survey geographies or assume their populations have identical coverage. State data year and boundary vintage; treat informal and unenumerated residents as a measurement issue to investigate.

## Common mistakes

- Treating a correlation map as a causal explanation.
- Reporting a model without sample, denominator, uncertainty or boundary.
- Using a citywide average to describe unequal neighbourhood outcomes.
- Optimizing a metric without checking who bears the cost.
- Presenting projections as predictions without scenario assumptions.

**Practice exercise:** estimate a simple ward-level service indicator, then repeat it with a different denominator or boundary and explain which conclusions change.
"""),
    "methods/qualitative_methods.md": ("Qualitative methods", "## Table of contents\n\n- [Question and case](#question-and-case)\n- [Methods](#methods)\n- [Analysis and credibility](#analysis-and-credibility)\n- [Ethics and positionality](#ethics-and-positionality)\n- [Planning use](#planning-use)", """
## Question and case

Qualitative research explains meanings, processes, institutional practice and lived experience. Specify what you need to understand, whose account can answer it, where and when the account applies, and what evidence could challenge your interpretation. A case is selected for analytic value, not assumed to represent every place.

## Methods

| Method | Best suited to | Key record |
|---|---|---|
| Semi-structured interview | Experience, decision process, institutional roles | Topic guide, consent, interview memo |
| Focus group | Shared norms and disagreement | Group composition, facilitation notes, limits |
| Participant observation | Routine practice and spatial use | Fieldnotes, time/place, researcher role |
| Ethnography | Situated everyday systems over time | Reflexive journal, repeated observation |
| Document analysis | Formal rules, plans, budgets and their framing | Document list, provenance, coding scheme |
| Participatory mapping / walk-along | Place knowledge, access barriers and local priorities | Participant-led map, legend, consent, omissions |

Use purposive or theoretical sampling and explain when additional data stopped changing the analytic categories. Do not claim statistical representativeness from a small qualitative sample.

## Analysis and credibility

Transcribe or summarize consistently; remove identifiers; build an auditable codebook; compare cases and disconfirming accounts; retain analytic memos. Explain how themes were developed, who coded material, how disagreements were handled and how translation affected meaning. Triangulation means comparing evidence with different limits, not making all sources agree.

## Ethics and positionality

Obtain informed consent in an accessible language and format; explain recording, storage, withdrawal and quotation. Minimize collection of identifying or sensitive information. Consider uneven power among planner, resident, official and intermediary; participation may carry risk or create expectations. Follow the institution's ethics process and applicable law. Do not publish location details that can expose vulnerable people.

## Planning use

Use interviews and observation to understand why a facility is unused, how an informal service operates, or which costs a proposed redevelopment transfers. Pair testimony with spatial, administrative or engineering evidence where useful, while preserving disagreements. In Indian settings, plan for multilingual fieldwork and note how caste, gender, class, disability, tenure and citizenship shape who can safely participate.

**Common mistakes:** treating a quote as proof of prevalence; confusing a consultation event with shared decision-making; extracting stories without returning findings in an accessible form.
"""),
    "methods/spatial_analysis_and_gis.md": ("Spatial analysis and GIS", "## Table of contents\n\n- [Set up a defensible analysis](#set-up-a-defensible-analysis)\n- [Workflow](#workflow)\n- [Methods](#methods)\n- [Reproducibility and limits](#reproducibility-and-limits)", """
## Set up a defensible analysis

Geographic information systems (GIS) store, inspect and analyse spatial data. Before opening a project, define the question, geographic extent, coordinate reference system, scale, date and smallest unit that can be responsibly reported. Keep raw inputs read-only and record source, licence, access date and transformations.

## Workflow

1. Inventory layers and metadata; check geometry, coordinate reference system, dates and licence.
2. Align projections and units; inspect topology, duplicates, gaps and geocoding uncertainty.
3. Join using documented keys; validate unmatched records and many-to-many joins.
4. Choose the analysis scale and method to fit the question; test alternate boundaries or distance assumptions.
5. Map missingness and uncertainty with the result; export a legend, source note and reproducible steps.

## Methods

- **Overlay and suitability:** state each criterion, weight, exclusion and constraint; run sensitivity cases.
- **Network access:** use a routable network, mode, barriers, speed assumptions and destination definition; straight-line buffers are only a rough proxy.
- **Spatial joins and rates:** check denominators and boundary mismatch; avoid comparing unstable small-area rates without uncertainty.
- **Spatial autocorrelation:** distinguish global clustering from local hot spots; correct interpretation for multiple testing and neighbourhood definition.
- **Spatial interpolation:** use only where a defensible sampling and spatial process support it; do not treat a smooth surface as observed fact.

## Reproducibility and limits

Preserve a project file, layer manifest, coordinate system, processing history and derived-data lineage. QGIS and ArcGIS Pro are suitable GIS platforms; Python/R can automate workflows. Tool availability does not establish data quality. Follow dataset licences and protect sensitive coordinates.

The modifiable areal unit problem (MAUP) means patterns can change with the size or shape of zones. Administrative wards are not neutral analytical units. In India, urban boundaries and ward vintages may change; document the boundary source and crosswalk if comparing time periods.

**Common mistakes:** measuring distances in geographic degrees; using current boundaries for historical data without crosswalks; joining on names alone; presenting a visually precise map from uncertain inputs.
"""),
    "methods/remote_sensing_and_gee.md": ("Remote sensing and Google Earth Engine", "## Table of contents\n\n- [Frame the question](#frame-the-question)\n- [Processing workflow](#processing-workflow)\n- [Classification and validation](#classification-and-validation)\n- [Limits and responsible use](#limits-and-responsible-use)", """
## Frame the question

Remote sensing infers surface properties from sensor measurements. Google Earth Engine (GEE) provides a cloud platform for working with large Earth-observation collections. Neither a satellite index nor a classified image is ground truth. Define the phenomenon, spatial and temporal scale, sensor, expected error and independent validation source.

## Processing workflow

1. Select a sensor and product for the question; check pixel size, revisit interval, bands, processing level and licence.
2. Define the region and dates; inspect cloud, shadow, snow, haze, missing scenes and seasonal comparability.
3. Apply documented masks and compositing; retain the script, collection identifier and parameters.
4. Calculate indices or features only with named bands, units and interpretation limits.
5. For classification, separate training and validation data, use a sampling design, report class-wise metrics and inspect errors on the map.
6. Compare dates only after checking sensor and phenology differences; publish uncertainty and validation limits.

## Classification and validation

Report confusion matrix, producer's and user's accuracy (or equivalent recall/precision), sample design and class prevalence. Overall accuracy can hide poor performance in a rare class. Validation points must be independent of training and appropriate to the map's date and scale. Field observations, high-resolution imagery and administrative data each have their own positional and temporal errors.

## Limits and responsible use

Normalized Difference Vegetation Index (NDVI) is commonly written as (NIR - Red) / (NIR + Red), where NIR and Red are near-infrared and red reflectance. It indicates a spectral contrast associated with vegetation, not tree species, health or ecosystem function by itself. Built-up indices likewise require local interpretation.

Use GEE responsibly: cite datasets and scripts, respect terms, avoid exposing sensitive household locations and do not upload private data without authorization. For urban heat, land surface temperature is not pedestrian air temperature or thermal comfort. Pair it with calibrated ground observations and exposure context.

**Common mistakes:** comparing a cloudy single date with a seasonal composite; interpreting NDVI as canopy inventory; using a high-resolution basemap as label truth without date checks; confusing pixel count with population exposure.
"""),
    "methods/modelling_and_simulation.md": ("Modelling and simulation", "## Table of contents\n\n- [Model before tool](#model-before-tool)\n- [Model families](#model-families)\n- [Validation](#validation)\n- [Responsible planning use](#responsible-planning-use)", """
## Model before tool

A model is a simplified representation used to explore mechanisms, scenarios or decisions. State the system boundary, time step, spatial unit, inputs, parameters, assumptions and intended use. Distinguish calibration (choosing parameters), validation (testing on independent evidence) and scenario analysis (conditional outcomes).

## Model families

| Family | Example planning question | Minimum evidence |
|---|---|---|
| Transport assignment / demand | How might trips respond to network or land-use changes? | Counts, travel survey, network, mode and time calibration |
| Cellular automata (CA) | Where might land-cover transitions occur under rules? | Historical maps, transition rules, constraints, out-of-sample check |
| Agent-based model (ABM) | How could heterogeneous actors interact? | Behavioural evidence, transparent rules, sensitivity analysis |
| Land-use transport interaction | How could accessibility and development co-evolve? | Linked models, consistent geography, calibration and uncertainty |
| Microclimate / computational fluid dynamics | How may design change local heat or wind? | Boundary conditions, material data, field observations, validation |
| Hydrology / drainage | How may rainfall translate to runoff or inundation? | Rainfall series, catchment, soil, drainage and calibration |

## Validation

Use a baseline and independent observations when possible. Test sensitivity to uncertain inputs, alternative structures and spatial/temporal resolution. Report errors in interpretable units; compare predictions with a naïve baseline. For scenario models, state that outputs answer “if these assumptions hold,” not “this will happen.” Record who set objectives and who bears harms.

## Responsible planning use

Models should help compare options and reveal assumptions, not replace deliberation. For ENVI-met or other microclimate tools, local weather, geometry, materials and sensor placement affect results; compare simulated and observed conditions. Avoid presenting a visually detailed simulation as validated merely because it looks realistic.

**Common mistakes:** calibrating and testing on the same data; tuning to one event; omitting displacement or behavioural response; treating model precision as predictive certainty.
"""),
    "methods/programming_and_data_science.md": ("Programming and data science", "## Table of contents\n\n- [Tool choices](#tool-choices)\n- [Reproducible workflow](#reproducible-workflow)\n- [Spatial data stack](#spatial-data-stack)\n- [Machine learning safeguards](#machine-learning-safeguards)", """
## Tool choices

| Tool | Typical planning role | Start with |
|---|---|---|
| Python | Data cleaning, automation, modelling, notebooks | pandas, GeoPandas, rasterio, scikit-learn where suitable |
| R | Statistics, survey analysis, visualization | tidy data, explicit scripts, package/session record |
| SQL | Query structured records | SELECT/JOIN/GROUP BY, constraints, explain plans |
| PostGIS | Store and query spatial data in PostgreSQL | geometry types, spatial indexes, SRID and validity checks |
| PySAL | Spatial analysis in Python | weights definition and spatial assumptions |
| Git | Track code and analysis changes | small commits, README, data access instructions |

Packages and interfaces change; verify the version and official documentation for the task. Keep personal data, credentials and restricted datasets out of public repositories.

## Reproducible workflow

Create a project with separate raw, interim and derived data; write a README and data dictionary; script each transformation; pin or record package versions; set random seeds where relevant; add assertions for row counts, ranges, coordinate systems and missing values. A notebook should tell a complete story and run from a clean state. Store large or restricted data separately and document how to obtain it legally.

## Spatial data stack

Use GeoPandas for vector workflows, raster libraries for imagery, PostGIS for shared spatial storage and PySAL for selected spatial statistics. Confirm geometry validity, coordinate reference systems, units and join keys. A working pipeline can still produce invalid results if the inputs or unit of analysis are wrong.

## Machine learning safeguards

Define a prediction target and decision use before fitting. Split data by time or geography when random splits would leak neighbouring or future information. Compare against simple baselines, inspect subgroup error, calibration and class imbalance, and explain the cost of false positives and negatives. Feature importance is not causal explanation. Avoid facial recognition or sensitive profiling for planning decisions; assess privacy, bias, contestability and human oversight.

**Practice exercise:** build an auditable pipeline for a small public dataset and include a source note, validation checks, limitations and one reproducible chart or map.
"""),
    "methods/field_survey_methods.md": ("Field survey methods", "## Table of contents\n\n- [Design](#design)\n- [Prepare and collect](#prepare-and-collect)\n- [Quality control](#quality-control)\n- [Safety, consent and return](#safety-consent-and-return)", """
## Design

Translate a planning question into observations: who or what will be sampled, where, when, by whom and using which instrument. Define the target population and sampling frame; decide whether the work is a census, probability sample, purposive sample, intercept survey, route audit or repeated observation. Pretest questions and location protocols with people similar to participants.

## Prepare and collect

Prepare a field manual with plain-language consent, survey flow, response options, skip logic, units, location rules and escalation contacts. Train enumerators to avoid leading questions and to record refusals without pressure. Capture time and position only when needed; GPS can be inaccurate and can create privacy risks. Plan for language, accessibility, weather, transport and safe working hours.

## Quality control

Use unique non-identifying IDs, daily completeness checks, range and skip-logic checks, duplicate review and a field debrief. Keep original responses separate from cleaning decisions. For observational audits, agree definitions and check inter-rater consistency. Report response rates and nonresponse limits. Do not replace missing observations silently.

## Safety, consent and return

Participation must be voluntary and informed. Explain purpose, data use, retention, who can access records and how to withdraw. Avoid recording names unless essential; protect contact lists separately. Follow institutional ethics requirements. In field visits involving vulnerable groups, plan safeguarding and referral pathways rather than promising services. Share accessible findings back with participants or local partners where appropriate.

For Indian planning practice, fieldwork may cross formal/informal tenure, language and jurisdiction boundaries. Do not presume that a local leader represents every resident. Consider separate safe opportunities for women, children, older adults and disabled people, and compensate or acknowledge community expertise appropriately.

**Common mistakes:** treating a convenient sample as representative; collecting precise household coordinates without need; confusing a public meeting attendance list with consent to quote; failing to document enumerator effects.
"""),
    "methods/research_writing_and_publishing.md": ("Research writing and publishing", "## Table of contents\n\n- [Build a research argument](#build-a-research-argument)\n- [Write clearly](#write-clearly)\n- [Publication practice](#publication-practice)\n- [Integrity checklist](#integrity-checklist)", """
## Build a research argument

Turn a broad topic into a bounded question, explain why the answer matters, review relevant scholarship and identify the gap as a claim to test. Specify cases, data, methods, ethics, limitations and analytic steps before results. A gap is not simply “few studies”; explain which population, process, scale, method or decision remains poorly understood and how the proposed work can address it.

## Write clearly

Use a descriptive title, short abstract, transparent methods and results that map to the question. Put the main claim and evidence together. Define local terms and acronyms; explain map units and denominators. Separate observed results from interpretation and recommendation. Use tables and maps only when they improve understanding; cite data sources and boundary years in captions.

## Publication practice

Choose a journal by scope, readership, editorial process, access model and fees. Read its current author instructions and check indexing claims directly. Do not submit the same manuscript to multiple journals at once. Report funding and conflicts. Use a reference manager but verify each citation against a publisher, DOI or library record. Consider a lawful repository or preprint option and follow copyright terms.

## Integrity checklist

- Keep a versioned research log and preserve raw evidence securely.
- Distinguish authorship contribution from acknowledgement; agree roles early.
- Obtain ethics approval before relevant data collection.
- Report null, contradictory and subgroup results, not only favorable findings.
- Do not fabricate, manipulate, plagiarize or selectively omit data.
- Share code and data when lawful, safe and consistent with participant consent.

For a planning article, make the link between spatial evidence and institutional action explicit. Recommendations should identify responsible actors, resources, legal authority and uncertainty rather than ending at a map or model.
"""),
    "studios/studio_pedagogy_by_institute.md": ("Studio pedagogy by institute", "## Table of contents\n\n- [What can be compared](#what-can-be-compared)\n- [Verified examples](#verified-examples)\n- [A studio learning cycle](#a-studio-learning-cycle)\n- [Use the evidence carefully](#use-the-evidence-carefully)", """
## What can be compared

Planning studios integrate analysis, design, policy and communication around a defined place or problem. Compare studios only when the official source identifies a studio, field exercise, capstone or project; course titles and credit systems vary. The repository has not audited studio share or accreditation consistently across all candidates.

## Verified examples

| Institute | Evidence currently recorded | Limit |
|---|---|---|
| SPA Delhi | Official B.Plan programme page describes eight studios, field exercise and two internships across the four-year programme | Verify current syllabus year before mapping individual course codes |
| SPA Bhopal | Official syllabus/programme pages support an eight-semester B.Plan with a core studio each semester | Credit total and detailed historical course-code reconciliation remain open |
| CEPT | MUP page describes a two-year programme and studio-based learning | Offerings may change by year; use current course catalogue |
| UC Berkeley MCP | Official degree page documents studio and capstone requirements | Unit system is not directly comparable with Indian credits |
| MIT MCP | Official degree page documents a structured planning programme and thesis option | Do not infer that every listed subject is required for every student |

## A studio learning cycle

Frame the brief and stakeholders; define evidence needs; conduct field and desk research; diagnose systems and distributional effects; create alternatives; test spatial, financial and implementation feasibility; receive critique; revise; communicate decisions and limitations; reflect on learning. Keep a decision log so the final proposal can be traced to evidence.

## Use the evidence carefully

One syllabus can document a course offering but does not show what was taught in a particular classroom. Distinguish programme requirement, elective, past offering and aspirational description. For teaching comparisons, record source year, studio duration, deliverables, field components, assessment and credit/unit basis. No accreditation claim is included unless its official basis and date are recorded.

See the [studio playbooks](studio_playbooks/) for reusable workflows. These are learning guides, not substitutes for statutory terms of reference, professional standards or local approval procedures.
"""),
    "learning_paths/b_plan_roadmap.md": ("B.Plan roadmap", "## Table of contents\n\n- [How to use this roadmap](#how-to-use-this-roadmap)\n- [Eight-semester progression](#eight-semester-progression)\n- [If you are entering third year](#if-you-are-entering-third-year)\n- [Portfolio checkpoints](#portfolio-checkpoints)", """
## How to use this roadmap

This is a typical progression, not an official SPA Bhopal curriculum map. Align it with your current approved syllabus and faculty guidance. The SPA Bhopal profile confirms an eight-semester structure and recurring core studio; this roadmap groups learning outcomes rather than claiming exact course names or credits.

## Eight-semester progression

| Semester | Learning emphasis | Evidence of mastery |
|---|---|---|
| 1 | Drawing, settlement observation, basic statistics, planning purpose | Measured place study with clear maps and notes |
| 2 | Society, demography, land use, basic GIS, communication | Settlement profile with source and scale notes |
| 3 | Urban systems, housing, transport, infrastructure, survey methods | Diagnostic atlas plus a documented field method |
| 4 | Master planning, regulations, environment, quantitative analysis | Alternative plans with assumptions and trade-offs |
| 5 | Regional development, finance, climate, research design | A bounded research question and evidence plan |
| 6 | Advanced studio, spatial analysis, modelling, policy implementation | Tested options, feasibility and distributional analysis |
| 7 | Internship/practicum, specialization and thesis proposal | Field-based portfolio and defensible thesis protocol |
| 8 | Thesis, synthesis, professional communication | Reproducible study, clear limitations and actionable findings |

## If you are entering third year

Consolidate statistics, GIS and field notes before taking on advanced modelling. Pick one local issue and build a small evidence portfolio: baseline, interview or observation, spatial analysis, policy context and a tested recommendation. Use the concepts index to identify prerequisites and choose a specialization only after trying its methods.

## Portfolio checkpoints

Keep one versioned folder per studio. For each project save: brief, boundary and date, data inventory, field protocol, analysis steps, alternatives, feedback, revisions and final presentation. Annotate what you personally produced. Revisit an earlier map or analysis and improve its reproducibility rather than collecting disconnected software certificates.
"""),
    "learning_paths/beginner_to_advanced_by_topic.md": ("Beginner to advanced by topic", "## Table of contents\n\n- [Progression pattern](#progression-pattern)\n- [Topic ladders](#topic-ladders)\n- [How to progress](#how-to-progress)", """
## Progression pattern

Move from vocabulary and observation to method, then application, critique and original research. The levels below are learning milestones, not formal prerequisites or course equivalencies. Use the concept cards to identify verified readings and unresolved claims.

## Topic ladders

| Topic | Beginner | Intermediate | Advanced / research |
|---|---|---|---|
| GIS and spatial analysis | Layers, coordinate systems, joins | Network access, overlay, spatial rates | Spatial dependence, uncertainty, reproducible pipelines |
| Remote sensing | Bands, resolution, cloud masking | Indices, classification, accuracy assessment | Multi-sensor time series, uncertainty, field validation |
| Climate and microclimate | Hazard, exposure, vulnerability | Heat mapping and adaptation options | Coupled systems, calibrated simulation, equity evaluation |
| Transport | Modes, networks, observed counts | Accessibility, demand and service measures | Model validation, induced demand, distributional effects |
| Housing and informality | Typologies, tenure and affordability | Market, policy and settlement diagnosis | Land institutions, displacement, longitudinal evaluation |
| Governance and finance | Institutions and legal instruments | Budget, revenue, land and implementation analysis | Political economy, intergovernmental systems, causal evaluation |
| Urban design and morphology | Street/block/building observation | Typomorphology, public-realm audit | Performance, microclimate and inclusive design evaluation |
| Research methods | Question, sources, descriptive evidence | Sampling, mixed methods, model checks | Design-based inference, advanced qualitative analysis, publication |

## How to progress

For each ladder, produce one small artifact at each level: a concept note, a reproducible analysis, and a critique or research proposal. Record failed assumptions and ask whether the finding changes under another scale, population or method. Do not equate advanced software use with advanced inference.
"""),
    "learning_paths/specialization_tracks.md": ("Specialization tracks", "## Table of contents\n\n- [Choose a track](#choose-a-track)\n- [Track map](#track-map)\n- [Shared foundation](#shared-foundation)", """
## Choose a track

Select one main track and one supporting method. Each track needs planning foundations, a portfolio artifact and a question that can be studied with available data. Named tools are examples, not endorsements or course requirements.

## Track map

| Track | Core concepts | Methods / tools | Portfolio project |
|---|---|---|---|
| Climate and microclimate | Climate risk, heat, resilience, energy | GIS, GEE, field sensors, calibrated microclimate simulation | Heat-risk and shade intervention study |
| GeoAI and spatial data | GIS, spatial statistics, data governance | Python, SQL/PostGIS, GeoPandas, PySAL, ML | Validated neighborhood-scale service model |
| Transport modelling | Accessibility, demand, land-use transport | Network analysis, surveys, scenario models | Compare transit/access alternatives with uncertainty |
| Housing and informality | Tenure, affordability, displacement, upgrading | Household survey, cadastral and spatial analysis, interviews | Settlement upgrading brief with safeguards |
| Urban design and morphology | Street network, public realm, form and comfort | Field audit, spatial metrics, design testing | Before/after public-space proposal and evaluation |
| Governance and finance | Institutions, budgets, land value, implementation | Document review, fiscal analysis, interviews | Implementation and financing plan with actor map |
| Regional and rural planning | Flows, livelihoods, service networks, ecology | Census/admin data, participatory mapping, regional indicators | Small-region strategy with interdependence analysis |

## Shared foundation

Every track should include research ethics, quantitative literacy, qualitative listening, spatial data quality, legal/policy context, climate and equity, writing and public communication. Build a reproducible portfolio and state what evidence is missing before claiming that an intervention works.
"""),
    "learning_paths/self_study_plan_12_months.md": ("Self-study plan: 12 months", "## Table of contents\n\n- [Monthly sequence](#monthly-sequence)\n- [Weekly rhythm](#weekly-rhythm)\n- [Final portfolio](#final-portfolio)", """
## Monthly sequence

| Month | Focus | Output |
|---|---|---|
| 1 | Planning theory, ethics and a local question | Two-page question and concept map |
| 2 | Demography, surveys and descriptive statistics | Reproducible baseline table |
| 3 | GIS foundations and spatial data quality | Annotated local atlas |
| 4 | Remote sensing and validation | One validated land-cover or heat-related analysis |
| 5 | Housing, land and informality | Policy/institution map and field protocol |
| 6 | Transport and accessibility | Network-based access comparison |
| 7 | Climate, ecology and disaster risk | Exposure/vulnerability assessment with limits |
| 8 | Qualitative and participatory methods | Ethical interview/observation protocol and pilot |
| 9 | Finance, governance and law | Actor, authority and budget map |
| 10 | Modelling or specialization | Small, sensitivity-tested scenario model |
| 11 | Thesis/article writing and peer review | Full draft with references checked |
| 12 | Revision, presentation and next study | Public portfolio, code/data notes, next-question memo |

## Weekly rhythm

Reserve one session for reading and notes, one for methods practice, one for the local project, and a short review to log uncertainties and next steps. Adapt the workload to semester demands. A complete small project is more useful than a dozen unfinished tutorials.

## Final portfolio

Submit a concise report, maps or figures, reproducible workflow, sources and data dictionary, ethics statement, limitations, and a short oral presentation. Include a change log showing how feedback altered the analysis. Do not publish sensitive field information or copyrighted material.
"""),
    "frontier/emerging_topics.md": ("Emerging topics for planning study", "## Table of contents\n\n- [Topics to monitor](#topics-to-monitor)\n- [How to evaluate a new topic](#how-to-evaluate-a-new-topic)\n- [Evidence boundary](#evidence-boundary)", """
## Topics to monitor

These are active or developing practice/research areas, not a claim that every school lacks them. Their local relevance and curricular presence vary and require further syllabus review.

| Topic | Planning question | Critical checks |
|---|---|---|
| Urban digital twins | Which operational decisions improve with a live city model? | Data rights, interoperability, maintenance, public accountability |
| GeoAI and foundation models | Can remote sensing or text data support local planning? | Label quality, bias, leakage, transferability, explainability |
| Climate services and compound risk | How should cities plan for simultaneous heat, flood and outage? | Scenario uncertainty, vulnerable groups, institutional capacity |
| Urban heat and health | How do heat exposure and adaptive capacity vary? | Air vs surface temperature, health data privacy, field validation |
| Care, mobility and time poverty | How do care responsibilities shape access? | Gendered sampling, trip chaining, safety and unpaid work |
| Informality and incremental upgrading | How can services and tenure security improve without displacement? | Resident consent, legal status, political economy, monitoring |
| Nature-based solutions | Which ecological interventions deliver co-benefits locally? | Land, water, maintenance, distribution, biodiversity evidence |
| Just transition and urban energy | Who benefits and pays as systems decarbonize? | Energy poverty, jobs, affordability, municipal capacity |
| Participatory data and civic technology | Who controls data and defines a problem? | Consent, accessibility, inclusion, capture and security |
| Postcolonial and Southern urbanism | How do theories travel across contexts? | Genealogy, translation, power, local intellectual traditions |

## How to evaluate a new topic

Identify a planning decision, affected groups, institutional authority, data requirements, public benefit and plausible harm. Search current primary evidence, compare independent methods and ask what a low-tech alternative can achieve. Distinguish a vendor demonstration from an evaluated outcome.

## Evidence boundary

The repository has not yet completed a systematic scan of current global curricula for emerging subjects. Topic presence, course codes and learning outcomes are therefore not asserted here. Add those only after a dated official syllabus or programme source is reviewed.
"""),
    "frontier/research_gaps_india.md": ("Research gaps and study questions in India", "## Table of contents\n\n- [Potential questions](#potential-questions)\n- [Turn a question into a study](#turn-a-question-into-a-study)\n- [Novelty and data checks](#novelty-and-data-checks)", """
## Potential questions

The questions below are starting points, not verified claims that no prior research exists. Search literature and local repositories before asserting novelty.

| Theme | Example research question | Evidence path |
|---|---|---|
| Urban heat | Which combinations of shade, surface and housing conditions predict pedestrian heat exposure? | Transects, calibrated sensors, remote sensing, household vulnerability |
| Service access | How do network access measures change when informal routes and time-of-day constraints are included? | Route audits, travel diaries, network model, participatory mapping |
| Housing | How do upgrading interventions affect rent, tenure security and displacement over time? | Baseline/follow-up, tenancy evidence, interviews, comparison cases |
| Climate finance | Which municipal revenue and grant arrangements sustain adaptation after project completion? | Budgets, project records, interviews, service maintenance outcomes |
| Planning implementation | Where and why do statutory plans diverge from capital investment and development permissions? | Plan, budget, permit and implementation timelines |
| Informal mobility | How do women's safety concerns and care trips reshape public transport access? | Safe, multilingual travel diaries, interviews, route and service data |
| Peri-urban change | How do land conversion and service extension affect livelihoods and ecological flows? | Multi-date imagery, land records where lawful, field interviews |
| Disability and public realm | Which barriers most affect end-to-end access, beyond facility-level checklists? | Participatory audits, journey observation, service-provider records |
| Heat-health inequality | How do housing materials, work schedules and access to cooling interact with heat health? | Ethical health data, household study, weather and built-form measures |
| Regional resilience | How do small-city and rural service networks depend on nearby secondary cities? | Flow mapping, transport/service data, institutional interviews |

## Turn a question into a study

Bound geography and period; review prior evidence; define an outcome and comparison; establish ethics and data access; choose a method that can answer the question; pre-specify limitations; pilot; then analyze. Prefer questions where a municipal, state or community partner can use the findings without compromising participant safety.

## Novelty and data checks

Check peer-reviewed literature, theses, government evaluations and local-language sources. Verify data coverage, update cycle, definitions, access conditions and disaggregation. Census material is valuable but must be paired with other sources when its year or geography does not answer the question. Do not infer absence of a service or group from absence in a dataset.
"""),
    "concepts/acronyms.md": ("Acronyms and short forms", "## Table of contents\n\n- [Planning and data](#planning-and-data)\n- [Climate and environment](#climate-and-environment)\n- [Indian programmes and institutions](#indian-programmes-and-institutions)", """
## Planning and data

| Short form | Meaning |
|---|---|
| ABM | Agent-based model |
| CA | Cellular automata |
| CMP | Comprehensive Mobility Plan |
| GIS | Geographic information system |
| GEE | Google Earth Engine |
| LiDAR | Light detection and ranging |
| MAUP | Modifiable areal unit problem |
| NDVI | Normalized Difference Vegetation Index |
| SDI | Spatial data infrastructure |
| SQL | Structured Query Language |

## Climate and environment

| Short form | Meaning |
|---|---|
| EIA | Environmental impact assessment |
| GHG | Greenhouse gas |
| NDC | Nationally determined contribution |
| NIR | Near-infrared reflectance |
| SEA | Strategic environmental assessment |
| SIA | Social impact assessment |

## Indian programmes and institutions

| Short form | Meaning |
|---|---|
| AICTE | All India Council for Technical Education |
| AMRUT | Atal Mission for Rejuvenation and Urban Transformation |
| CPHEEO | Central Public Health and Environmental Engineering Organisation |
| MoHUA | Ministry of Housing and Urban Affairs |
| NAPCC | National Action Plan on Climate Change |
| NBC | National Building Code of India |
| RERA | Real Estate (Regulation and Development) Act |
| URDPFI | Urban and Regional Development Plans Formulation and Implementation Guidelines |

Expand acronyms on first use in each standalone document. This list is a working set, not exhaustive; verify legal and programme names against current official sources.
"""),
}

PLAYBOOKS = {
    "village_plan.md": ("Village plan", "1. Agree the planning boundary and the village/cluster's planning authority; record villages included.\n2. Compile settlement, population, tenure, livelihoods, ecology, hazard, service and connectivity evidence with data years.\n3. Walk and map services, paths, water, drainage, public spaces and risk areas with residents; record whose voices are absent.\n4. Diagnose seasonal needs and village-to-town flows, not only built form.\n5. Prepare options for service location, conservation, housing, access and livelihood support; test land and maintenance implications.\n6. Translate preferred actions into responsible agency, sequence, cost range, land requirement and monitoring indicator.\n7. Validate maps and priorities publicly; document dissent and unresolved tenure or data issues.\n\n**Deliverables:** evidence atlas, settlement/service map, options, action matrix, consultation record and monitoring plan. **Common mistake:** treating a village as isolated from regional labor, education, health and market networks."),
    "master_plan.md": ("Master plan", "1. Confirm statutory basis, competent authority, notification status, horizon year and boundary.\n2. Build a dated baseline for population, land, housing, mobility, environment, infrastructure, economy and risk.\n3. Audit current plan implementation, permissions, capital budgets, land ownership and inter-agency responsibilities.\n4. Forecast scenarios and disclose assumptions; do not disguise a single projection as certainty.\n5. Set goals and evaluate alternative spatial structures against access, affordability, ecology, hazard, finance and equity.\n6. Map proposed land use and development controls with definitions, exceptions and implementation logic.\n7. Prepare infrastructure phasing, financing, institutional arrangements and monitoring.\n8. Follow the applicable statutory consultation and approval process; publish response to objections where required.\n\n**Deliverables:** baseline, scenario book, draft plan, implementation and finance strategy, indicators and consultation trail. Confirm current state law and rules locally; URDPFI is guidance and does not replace statutory procedure."),
    "cmp.md": ("Comprehensive Mobility Plan", "1. Define the urban region, modes, planning horizon and relationship to statutory plans.\n2. Assemble household/travel surveys, traffic counts, transit operations, freight, safety, accessibility and land-use data.\n3. Diagnose person movement, not only vehicle throughput; disaggregate by gender, age, disability, income and time where feasible.\n4. Measure access to jobs and essential services and identify unsafe or unreliable journeys.\n5. Build a mode hierarchy and compare demand management, walking, cycling, transit, paratransit and freight options.\n6. Test packages and scenarios with documented model assumptions; include induced demand and implementation capacity.\n7. Link proposals to institutions, costs, funding, street design standards and a sequenced investment pipeline.\n8. Set outcome indicators and a monitoring plan.\n\n**Deliverables:** mobility baseline, accessibility analysis, alternative packages, investment plan, implementation matrix. **Common mistake:** treating road expansion or modeled speed as the sole measure of mobility improvement."),
    "housing_plan.md": ("Housing and settlement plan", "1. Define the housing problem with households, tenure types, rent/ownership and unit adequacy measures.\n2. Map existing settlements, vacancies, land, services, hazard, transport and redevelopment pressure.\n3. Use a mixed-method baseline: administrative and market data, household survey, interviews and resident-led mapping.\n4. Compare in-situ upgrading, rental support, serviced land, redevelopment and new supply options.\n5. Estimate affordability across income groups, including transport, utilities and recurring fees.\n6. Assess tenure security, eligibility, women's rights, accessibility, livelihoods, relocation distance and displacement risk.\n7. Identify legal authority, land assembly, finance, delivery actors and grievance mechanisms.\n8. Set post-occupancy measures for affordability, habitability, access and displacement.\n\n**Deliverables:** housing needs assessment, option appraisal, safeguards, phasing and monitoring. **Common mistake:** counting units built without measuring who can access or retain them."),
    "regional_plan.md": ("Regional plan", "1. Define the functional region using flows, institutions, ecology and service relationships; state alternative boundaries.\n2. Assemble comparable data across settlements and identify gaps in rural and small-town coverage.\n3. Map labor, goods, education, health, water, food, energy and ecological flows.\n4. Diagnose uneven development, service gaps, hazard and cross-boundary externalities.\n5. Develop scenarios for settlement hierarchy, connectivity, economic clusters, ecological protection and shared services.\n6. Assess distribution of benefits and costs between core and peripheral areas.\n7. Specify intergovernmental coordination, financing, land and data arrangements.\n8. Create a phased action portfolio with indicators and review triggers.\n\n**Deliverables:** regional evidence atlas, flow maps, scenarios, coordination framework, investment sequence. **Common mistake:** using administrative boundaries as if they fully describe a functional region."),
    "dpr.md": ("Detailed project report", "1. Confirm the project owner, decision sought, applicable scheme or procurement conditions, and current technical standards.\n2. Document need, beneficiaries, alternatives, site, land, dependencies and no-project baseline.\n3. Complete demand, technical, environmental, social, climate and risk studies appropriate to the project.\n4. Develop design options and check operations, maintenance, accessibility, safety and resilience.\n5. Estimate capital and lifecycle costs with assumptions, quantities, escalation and contingencies.\n6. Identify funding, procurement route, approvals, implementation schedule and responsible agencies.\n7. Assess distributional impacts, safeguards, resettlement or livelihood effects, and grievance systems.\n8. Define outputs, outcomes, baseline, monitoring and independent quality checks.\n\n**Deliverables:** feasibility, drawings, estimates, implementation and O&M plan, safeguards and monitoring framework. Verify sector-specific manuals and scheme conditions at the date of DPR; do not copy obsolete norms."),
    "thesis.md": ("Planning thesis", "1. Start with a bounded planning problem and explain why it matters to a decision or body of knowledge.\n2. Review theory and prior studies; formulate a question and contribution that can be tested.\n3. Define case, period, population, concepts and ethical risks.\n4. Select methods and data; document access, sampling, instrument, variables and analysis plan.\n5. Pilot the protocol and revise before full data collection.\n6. Analyze transparently; examine alternative explanations, uncertainty and disconfirming evidence.\n7. Connect findings to literature, planning institutions and practical limits.\n8. Deliver a concise report, reproducible appendix, maps/figures, data dictionary and oral defense.\n\n**Deliverables:** proposal, ethics records, literature matrix, data/method log, draft chapters, final thesis and presentation. **Common mistake:** beginning with a software output and searching afterward for a question to justify it."),
}

for rel, (title, toc, body) in DOCS.items():
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"# {title}\n\n**Last verified:** {STAMP}  \n**Legend:** Verified / Partly verified / Seed-only / Unverified. This guide is methodological advice; institution-specific and legal claims require dated primary sources.\n\n{toc}\n\n{body.strip()}\n", encoding="utf-8")

for rel, (title, body) in PLAYBOOKS.items():
    path = ROOT / "studios" / "studio_playbooks" / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    toc = "## Table of contents\n\n- [Workflow](#workflow)\n- [Deliverables and cautions](#workflow)"
    path.write_text(f"# {title}\n\n**Last verified:** {STAMP}  \n**Legend:** Workflow guide; check current law, official terms of reference and local requirements.\n\n{toc}\n\n## Workflow\n\n{body}\n", encoding="utf-8")

print(f"Wrote {len(DOCS)} guides and {len(PLAYBOOKS)} studio playbooks")
