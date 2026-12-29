# Planning Intelligence Atlas — quick guide

## Open it after turning on the computer

1. Double-click **NagarLens** on the Windows desktop.
2. Wait for Planning Intelligence Atlas to appear in Edge.
3. Use Explore for projects, places and organisations, research, monthly changes, and items needing review. Use Learn for spatial data, planning schools, curricula, and digital learning. Use Plan for Planning Studio; My work holds the dashboard and data-management tools.

If the app is already open, return to the Edge tab. If the page says it cannot connect, double-click the same desktop shortcut once; it checks that the local app is running and opens the page.

## Keep favourites and collections

Select **☆ Save** on a dataset, project, organisation, research output, or place. The saved list and collections are stored in the app’s database on this computer and are restored when the app opens again. Keep using the same desktop shortcut and address (`http://127.0.0.1:8765`) so Edge connects to that same local library.

On the Dashboard, **Download saved library · JSON** saves your favourites, collections, notes, tags, and recent activity in one portable file. **Download saved library · CSV** creates a spreadsheet-friendly list. **Download full app backup** saves the complete database, including the catalogue and source reviews. Keep a copy somewhere separate from the app folder.

To restore a saved-library JSON file, go to **My work · My dashboard** or **My work · Data management**, choose the file under **Bring saved items back**, and select **Merge saved library**. The app adds new items and skips duplicates; it does not erase your current favourites or collections. A complete `.sqlite` database backup is for safekeeping and is not the same file as a saved-library JSON export.

## Find planning sources

Open **Learn · Spatial data** and scroll below the dataset catalogue to **Planning source library**. Search or filter by theme, geography, licence, format, access notes and review status. Open **Source details** to read the source’s vintage, coverage, reuse notes, limitations and suggested planning use. **Official page** opens the publisher’s own site.

In the dataset catalogue, Category and Geography are the quick filters. Open **More filters** for time period, resolution, file format, access, licence, publisher, planning theme, data type and link type. Active filters appear above the results; select one to remove just that filter. Sort results by title, completeness, link count or recently updated. On a phone, choose **Search & filters** to open the compact filter drawer. Open a dataset or source and choose **Copy citation & attribution** to copy its publisher, title, source link and available date/licence details. The button briefly changes to **Citation copied** when it succeeds.

The Discovery search also finds matching planning sources. The school and curriculum areas link to references useful for planning capacity and studio methods.

## Open project and research evidence

In an Atlas profile, expand **Connected records**. Select **Project information** or **Research information** to open the cited publisher page; select the record title to open its NagarLens profile. Open **Why this link appears** to read the relationship note. A source link is shown only when the relationship has a recorded HTTP or HTTPS evidence URL.

## Compare planning curricula

Open **Planning schools** and choose a school. Switch between **Programmes**, **Labs & centres**, and **Student work** to explore curricula, GIS/design/research facilities, centres of excellence, and official student-work or portfolio archives. Cards open more context and link to their original university pages. City photographs are labelled as context, not as campus or student-work photos. SPA Delhi's B.Plan profile uses its department-listed 2022 curriculum revision.

Open **Digital learning** for courses, platforms, reading and video channels. Choose **YouTube & video channels** or use **Browse planning YouTube channels** to jump to City Beautiful, TerraSpatial, Esri, QGIS, IIRS–ISRO and other curated channels. The visual shelf links to source-produced diagrams and credited city photographs. Use **Dashboards & twins** to browse Indian and global planning tools, including transport, climate, energy and land-use examples. Filter the shelf to interactive tools, digital twins or project cases; open **Source and availability notes** to see whether a card links to a usable viewer, a programme description or a consultancy case. Check source dates, geographic scale and data limitations before comparing places or using a map in a report. Use **Skill area** to browse GIS and spatial analysis, field methods, mobility, climate and ecology, housing and inclusion, plan-making and urban design, governance, infrastructure delivery, digital planning, or communication. These editorial areas overlap, so one resource may appear in more than one. The directory also links to MIT’s planning leadership course page, CEEW’s events index, CRAVIS climate analytics and an Esri geospatial serious-games case; check source notes for course-run, access and method limitations. NPTEL cards show the institute and instructor listed on the provider page; check that provider for current runs, syllabus, duration, language, fees and certificate details before enrolling.

To create a personal study sequence, select **Add to my plan** on a resource. Open **My learning plan** to mark it as planned, in progress or completed; add a private note; and download a JSON backup. Progress and notes stay in the current browser on this computer. “Completed” is a self-tracking mark, not a provider credential.

In **Planning Studio**, choose an exercise type for a tailored workflow. B.Plan options include **Area Appreciation**, **Local Area Plan (LAP)** and **Site layout**, alongside other planning studios. Each has a field checklist, suggested analysis and outputs. Treat these as learning prompts: confirm statutory requirements and local studio instructions with your faculty.

## Use Planning Studio for student work

Open **Plan · Planning Studio**. **Scenario labs** let you explore land budgeting, station-area access and equity, or heat and water resilience. Change the sliders, read the assumptions and write a reflection; saved scenarios stay in this browser. **Ideas worth exploring** gives you source-linked concepts and questions that can be carried into a related lab. **Planning brief** helps you define a place, planning question, affected groups, evidence to gather, options, measures and sources. The preview updates as you write and saves on this device; choose **Export brief · Markdown** to keep or share a portable draft. You can attach an idea lens from the concept explorer. The Studio is a learning aid: it does not validate evidence, calculate forecasts or choose a planning solution.

## Review a source

Open **My work · Data management**. For each item in the source review queue, open the official page, check its current edition and reuse conditions, select **Verified**, **Partly verified**, or **Needs user review**, then choose **Save review**. A partly verified source can still have a useful official page; the status tells you which details still need checking. Atlas project and research evidence questions are in the separate Review queue.

Newly added source links enter the queue as **Needs user review**. The app stores links and descriptive metadata; it does not copy large external datasets into the catalogue.

## Use on a phone

The layout now adapts to a narrow screen. The app itself still runs privately on this computer, so `127.0.0.1` on a phone would point to the phone rather than this computer. Using the same library across devices needs a secure hosted version; this local update does not expose your computer to the network.

## Where the files are

The app and its database are under `D:\Spatial data repository\outputs\unified-planning-knowledge-infrastructure`. The desktop shortcut starts the local service and opens Edge.
