# Gaps and TODO

This is an intentionally honest list. A large catalog count does not mean every record is fully verified or every country, state, product and layer has been covered.

## Verification limits in this snapshot

- All Earth Engine harvest records are marked **Partly verified**. The official STAC collection metadata and catalog identity were fetched; product-level source terms, licence compatibility, original-source lineage, scientific accuracy, live asset status and suitability have not been independently reviewed record by record.
- Curated records are generally **Partly verified**. A directory or platform page does not prove that a specific layer is current, downloadable, legally reusable, complete or fit for planning decisions.
- The 2026-10-24 URL check covered 2,526 distinct URLs: 2,500 returned reachable, 23 could not be confirmed automatically, 1 returned HTTP 406, 2 returned access-controlled 403, and 0 remained 404/410 dead candidates after retrying HEAD 404s with a ranged GET. A URL check does not establish factual accuracy, rights, login success, API behavior or dataset completeness. The 26 flagged URLs require human/browser review; see `data/link_validation.csv`.
- India’s state and UT entries use the official NIC state GIS directory as a discovery route. Individual portal URLs, available layers, data access, licences and uptime have not been verified one by one.
- Government portal terms can change. Access and licences must be verified at dataset level and again at acquisition.

## Coverage gaps to close

1. **India state and local portals:** verify the state GIS/open-data portal for all 28 states and 8 UTs individually; add direct URLs and specific layers for cadastral records, master plans, zoning, property tax and transport. Prioritize Madhya Pradesh, Karnataka, Kerala, Maharashtra, Tamil Nadu and Delhi studio-relevant sources.
2. **Indian EO missions/products:** add product-specific official records for Resourcesat/LISS, Cartosat, RISAT, EOS/Oceansat, EOS-04, NISAR India calibration/validation products and national LiDAR with clear public/restricted rights and Bhoonidhi ordering paths.
3. **Social and administrative data:** verify Census PCA, HLO and Town Directory tables by census year; NFHS/GPS access; NSSO/PLFS/NSS microdata; SECC status; Economic Census; ASI; HMIS; UDISE microdata; state health and education records; public geography and disclosure restrictions.
4. **Mobility and traffic:** verify current status and availability for Uber Movement, Mapbox, TomTom products, HERE, INRIX, StreetLight, Placer.ai, FASTag/NHAI aggregates, city ITMS dashboards, Indian GTFS feeds, Strava Metro and research-access routes. Do not treat vendor pages as evidence of open data.
5. **Disaster and hazard:** add authoritative item-level access and terms for GSI NLSM/landslide products, CWC flood forecasts, INCOIS tsunami/cyclone products, FEWS NET, Dartmouth Flood Observatory, EM-DAT, GEM, ReliefWeb/HDX, Climate TRACE and regional early-warning sources. Verify current BHUKOSH versus NGDR transition.
6. **Climate, water and pollution:** complete product-level coverage and methods for ERA5/ERA5-Land, CHIRPS, TerraClimate, WorldClim, CMIP6/NEX-GDDP, CORDEX, IMERG, GLDAS, MERRA-2, GRACE, SWOT, WaPOR, CPCB, OpenAQ, SAFAR, ODIAC, EDGAR and Climate TRACE.
7. **High-resolution and special access:** check UNOSAT item-level terms and request paths; the current NASA Disasters portal vs older mapping endpoints; Planet disaster requests; Airbus/Pléiades, BlackSky, SkySat and WorldView academic or emergency access; drone initiatives and OpenAerialMap item licences; SVAMITVA product access by state.
8. **Open mapping and ground imagery:** document OSM, Overture, Mapillary, KartaView and Foursquare release/API terms in more detail; note image capture dates, derived-data rights, privacy protections and local completeness.
9. **Global portals and institutions:** expand government portal coverage beyond the initial country set; add OECD, UN agencies, FAO, WHO, UN-Habitat, IPUMS, World Bank, national statistical portals and regional data infrastructures with direct geospatial products.
10. **AI-ready data:** add SpaceNet, xView, Open Cities AI, BigEarthNet, SEN12MS, Radiant MLHub/Source Cooperative and dataset-specific model weights, benchmarks and licence/training-data documentation. Foundation model code pages are not substitutes for benchmark dataset records.

## Records needing immediate human attention

- Three rows remain explicitly `Unverified`: Uber Movement current status, Ola public mobility data, and public/aggregated FASTag/NHAI traffic data. They are discovery leads, not claims that a downloadable dataset exists.
- Any record with a changed provider domain or a source whose current product status differs from the catalog snapshot.
- Any portal-level entry being used as evidence of a specific dataset's licence, resolution or current availability.
- Any commercial/mobile-phone/trajectory source: confirm lawful basis, aggregation, minimum cell counts, disclosure risk, research approval, and contract limits before use.
- Any emergency program: confirm that the triggering event is activated, the requestor is eligible and the product's underlying imagery licence permits the intended use.
