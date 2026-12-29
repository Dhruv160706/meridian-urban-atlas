# Planning Intelligence Atlas — quick guide

## Open the main Atlas views

Start the local app as before with the desktop shortcut or `start.ps1`, then open `http://127.0.0.1:8765`. The app opens to **00 · Overview**, with the world map, current collection counts, recent evidence and shortcuts. The other **Atlas** views are Projects, Infrastructure pulse, Places & organisations, Research, What changed?, and Review queue. The A–F library tools remain under **Library**.

On laptop-width screens, Atlas and Library links sit in separate navigation rows so all sections are easier to scan. On a phone, swipe the navigation bar sideways to reach the remaining sections.

The search bar at the top searches projects, places, agencies, research outputs, and matching catalogue datasets. In Projects, you can also search a named consultancy or client, then narrow by lifecycle, sector, or evidence type. Use **Company-Reported** to focus on consultancy portfolio claims, or **Verified Official** for records classified as official; the label describes the source classification and does not mean every project detail has been independently audited. The project map counts follow those same filters, while the other map layers remain available for context. Choose **Download this view** to save the filtered project list as a CSV with its source links and evidence labels.

The Overview includes clickable evidence and sector charts that open the matching Projects view. Its Jakarta urban-growth image is from NASA Earth Observatory; it loads from NASA when an internet connection is available, while the Atlas records and map remain local. The caption credits the image team and links to the original story.

## Explore the map and globe

Choose **Map** for the labelled world map or **Globe** to rotate the world by dragging. Select **India** to focus the map, use **+** / **−** or the wheel to zoom, and choose **Reset** to return to the world view. Click a marker to open its source details directly on the map. Place popups list up to four linked project records; select a project name to open its evidence profile. Where an openly licensed photo is available, the card shows a place-specific image and its photographer, licence and original source. A corridor photo is labelled as historical context. Counts describe records linked to an approximate reference point, not exact site locations. Country boundaries and markers are vectors. The map uses a fast 1:110m world overview, then loads detailed 1:10m Natural Earth country vectors when you zoom in to level 3 or closer; the detail is clipped to the current view. India keeps the Survey of India outline generalized at 1:16 million. At close zoom, city labels appear where they fit without covering nearby markers; hover or keyboard-focus a marker to reveal its name when the label is suppressed. India has a soft land tint and a high-contrast outline.

Use the layer checkboxes to show projects, organisations, research, spatial data, or sourced project routes. Pins are approximate city references; country-centroid pins are hidden so national aggregates are not mistaken for project locations. Spatial data markers summarize catalogue bounding boxes and are discovery references, not exact data footprints. A route line appears only after a reusable GeoJSON route is imported with its source URL, evidence note, and licence/reuse terms. Open **Import project route** on the Projects page to add one. If the map says **0** routes, the current source records do not yet provide route linework.

Choose **↓ GeoJSON** to download the currently enabled map layers for QGIS or another GIS. The file includes source links, linked-record summaries and location-precision notes. Approximate city references and catalogue bounding-box centroids remain explicitly labelled; the export does not turn them into exact project sites or dataset footprints.

The India boundary follows the Survey of India outline generalized at 1:16 million, including the official extent represented by that source. The line is the Survey of India vector; the restrained fill is visual styling over that same outline, not a separate land mask or boundary source. Its source terms restrict use to non-commercial purposes; see the source register before redistributing the map. Other country boundaries use Natural Earth. No map tiles are requested when the app opens.

On **Overview**, scroll below the map to **Ideas worth seeing** for three original planning diagrams from Wikimedia Commons. Each is shown once with creator, date, source, and reuse terms. The licensed image files are cached locally. They are distinct from city photographs, which appear only when a matching city image is available.

On **Spatial data**, start with **Open data for planning** to jump into six high-value sources: OpenStreetMap India extracts, India Smart Cities city catalogues, Census 2011 population lookup, GHSL city indicators, GHSL population projections and the UN urbanization tables. **Source details** opens the local catalogue record; **Explore source** opens the publisher portal. The Smart Cities portal uses the Government Open Data License - India; reuse still requires source attribution and checking each record. Census 2011 is a historical baseline, not a current population estimate. Large source downloads are not copied into NagarLens.

On **Places & organisations**, use the directory buttons to switch between planning consultancies, public agencies, research and academic bodies, and delivery partners. The Research view links a growing sample of global planning and urban research hubs to selected official reports, guidance, tools and ongoing research projects. Profiles and output cards link to their original sources; map markers are approximate city references, not building locations. Firm case studies are labelled **Company-Reported** and open the firm's original page from the profile. They are not treated as independently checked project status.

The spatial-data library now includes two additional records from the Smart Cities Mission Data Portal: Bhubaneswar's 2019 bus inventory and Panaji's 2021 city profile (published in 2022). They are historic snapshots, not current operating statistics; open each official resource page to check the file, definitions, access and reuse conditions.

## Read evidence and status

Every project card shows its lifecycle label, source date, verification label, place precision, and source link. “Status Unclear” means the cited source does not establish a current status. The 29 MoSPI urban-transport records are a May 2026 snapshot; a target completion date is not proof that a project has since finished. Their map reference is India-wide because the dashboard table does not include city/site coordinates. “Company-Reported” is reserved for portfolio claims and must remain distinct from official records. Research cards show publisher, date, topic, geography, and access information; they are not ranked.

## Add and update project records

Choose **Add a sourced project**, provide a public source URL and a short evidence summary, and choose a place only where the source supports it. New records start as `Single-Source`. Open a profile and expand **Record a sourced update** to change supported fields. A source URL and evidence summary are required. The prior value is recorded in the field history.

## Review evidence

The **Review queue** gathers stale status, geometry, source-access, and precision questions. Open the record and linked source, write a note, then mark it reviewed or leave it open. The decision remains in the local update history.

## Update the Infrastructure Pulse each month

Open **Infrastructure pulse** and select **Open official dashboard**. On PAIMANA, set the month you want, choose **Data** for **Sector-wise Distribution**, and download its CSV. Back in the app, select the same report month and choose that CSV. Review the preview rows, then save the snapshot. Cost figures are in crore rupees; the app shows only the sectors included in the CSV. Each version remains in **Saved report versions**. The report-month label comes from the month you select, so match it to the official dashboard.

## Keep saved data

The existing **My dashboard** remains available in the Library group. Atlas projects, organisations, research records, and places can be saved to the same favourites and collections. Use the dashboard's JSON/CSV export for saved items and the full SQLite download for a full database copy.

The Atlas does not run web crawlers in the background. Use the source register to see what was checked, what was blocked, and where the current coverage ends.

