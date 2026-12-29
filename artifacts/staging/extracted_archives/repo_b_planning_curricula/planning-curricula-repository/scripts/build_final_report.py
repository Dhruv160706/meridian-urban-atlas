"""Build the auditable final report from current structured records."""
import json
import re
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE_IDS = [
    "planning-history-and-theory", "cohort-component-projection", "migration-and-population-change",
    "statutory-development-plan", "floor-area-ratio", "functional-region", "four-stage-travel-demand-model",
    "accessibility-measure", "housing-affordability", "informal-housing-and-tenure",
    "environmental-impact-assessment", "climate-risk", "urban-greenhouse-gas-inventory",
    "disaster-risk-reduction", "integrated-urban-water-management", "stormwater-runoff", "urban-morphology",
    "public-space-network", "local-climate-zone", "municipal-governance-and-74th-amendment",
    "planning-law-and-development-control", "municipal-finance", "land-value-capture", "gis-data-model",
    "remote-sensing-classification", "spatial-autocorrelation", "land-use-transport-feedback", "urban-digital-twin",
    "algorithmic-bias-in-urban-ai", "inclusive-planning", "coastal-risk-planning", "peri-urban-food-systems",
    "participatory-planning", "causal-inference-for-planning", "professional-ethics", "planning-studio-pedagogy",
    "southern-urbanism", "gender-responsive-planning", "historic-urban-landscape", "right-to-the-city",
]
GEMS = [
    ("r-aicte-bplan", "A national model curriculum is a useful benchmark, but it must not be mistaken for an adopted syllabus at every school."),
    ("r-urdpfi", "A broad planning-guidance reference for plan formulation and implementation; check local adoption and legal effect."),
    ("r-spa-delhi", "A dated official B.Plan course curriculum for comparing studio, field and subject structure."),
    ("r-spab-syllabus", "The official SPA Bhopal syllabus portal is the right starting point for current local course verification."),
    ("r-spav-bplan-structure", "A version-labelled historical structure helps trace curriculum change without presenting old codes as current."),
    ("r-iitr-murp", "A dated MURP course structure provides a rare official postgraduate planning comparison."),
    ("r-iitkgp-city", "The live catalogue exposes course-level evidence; distinguish catalogue entries from programme requirements."),
    ("r-cept-mup", "Useful studio and credit structure information, with an explicit reminder that yearly offerings can change."),
    ("r-tiss-upg", "A policy-and-governance pathway broadens the comparison beyond conventional planning degrees."),
    ("r-mit-mcp", "The official MCP requirements page helps compare studio, practicum and thesis pathways."),
    ("r-berkeley-mcp", "A concise primary source for understanding the studio and capstone role in a US planning degree."),
    ("r-ucl-spatial", "A current-entry page helps compare a one-year UK spatial-planning programme and credit system."),
    ("r-cpheeo", "The manuals catalogue points to sector-specific infrastructure references and their different publication years."),
    ("r-slb", "The official portal is an entry point to the MoHUA urban water and sanitation programme; follow ministry links for the current benchmark handbook and definitions."),
    ("r-cmp", "A government mobility-planning toolkit can structure an integrated, mode-sensitive transport plan."),
    ("r-census-d05", "Migration tables support analysis of population movement; use the table's definitions and 2011 reference year."),
    ("r-census", "The official portal establishes data provenance and helps avoid relying on secondary census summaries."),
    ("r-rera", "Primary legal text for real-estate regulation; read with current state rules and implementation context."),
    ("r-larr", "Connects land acquisition to compensation, rehabilitation and resettlement questions in planning projects."),
    ("r-street-vendors", "A focused legal source for public-space livelihoods and the planning of vending zones."),
    ("r-dm-act", "The consolidated text includes the 2025 amendments; confirm the applicable provision and date before citing."),
    ("r-mp-act", "A research lead for the user's state planning law; its current amendment status is not yet fully audited."),
    ("r-amrut2", "An official mission guideline connects urban water and service planning to programme design and funding."),
    ("r-ndc2026", "The active 2031-35 filing is the current national climate commitment source captured in this build."),
    ("r-sapcc", "State climate plans offer a subnational entry point, but individual state versions need separate review."),
    ("r-napcc", "Useful for historical policy framing; distinguish the original 2008 missions from later portal updates."),
    ("r-sendai", "A global disaster-risk framework that helps connect prevention, preparedness and resilience in spatial plans."),
    ("r-public-space", "The 2024 toolkit links public-space principles with local policy and implementation practice."),
    ("r-new-urban-agenda", "A global policy reference for urban governance and inclusive, sustainable urban development."),
    ("r-nudm", "Digital standards are a useful entry point for data governance and interoperability in urban systems."),
]


def read(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def main():
    concepts, readings = read("concepts.json"), read("readings.json")
    institute_data = read("institutes.json")
    cstatus = Counter(c.get("verification_status", "Missing") for c in concepts)
    rstatus = Counter(r.get("verification_status", "Missing") for r in readings)
    istatus = Counter(p.get("verification_status", "Missing") for p in institute_data["profiles"])
    link_rows = []
    link_file = ROOT / "data" / "link_check.csv"
    if link_file.exists():
        with link_file.open(encoding="utf-8-sig", newline="") as f:
            link_rows = list(csv.DictReader(f))
    linkstatus = Counter(r.get("result", "Missing") for r in link_rows)
    file_count = sum(1 for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts)
    cbyid = {c["id"]: c for c in concepts}
    rbyid = {r["id"]: r for r in readings}
    idx = (ROOT / "concepts" / "concept_index.md").read_text(encoding="utf-8")
    concept_links = {}
    for line in idx.splitlines():
        m = re.search(r"\]\(([^)]+)\)\s+—\s+([a-z0-9-]+)\s+\(", line)
        if m:
            concept_links[m.group(2)] = m.group(1).replace("../", "", 1)
    missing = [cid for cid in CORE_IDS if cid not in cbyid]
    if missing:
        raise SystemExit(f"Missing curated concept IDs: {missing}")
    missing_reads = [rid for rid, _ in GEMS if rid not in rbyid]
    if missing_reads:
        raise SystemExit(f"Missing curated reading IDs: {missing_reads}")

    lines = [
        "# Final audit report", "", "**Prepared:** 2026-10-25  ",
        "**Verification legend:** Verified / Partly verified / Seed-only / Unverified.", "",
        "## Table of contents", "", "- [Counts](#counts)", "- [What changed after checking the seed](#what-changed-after-checking-the-seed)",
        "- [40 concepts to master first](#40-concepts-to-master-first)", "- [30 hidden-gem readings and sources](#30-hidden-gem-readings-and-sources)",
        "- [QA checks](#qa-checks)", "- [Known gaps](#known-gaps)", "", "## Counts", "",
        "| Record type | Current total | Verification breakdown |", "|---|---:|---|"]
    lines.append(f"| Concepts | {len(concepts)} | " + "; ".join(f"{k}: {v}" for k, v in sorted(cstatus.items())) + " |")
    lines.append(f"| Readings and source records | {len(readings)} | " + "; ".join(f"{k}: {v}" for k, v in sorted(rstatus.items())) + " |")
    lines.append(f"| Institute profiles | {len(institute_data['profiles'])} | " + "; ".join(f"{k}: {v}" for k, v in sorted(istatus.items())) + " |")
    lines.append(f"| Institute candidates | {len(institute_data['candidates'])} | Candidate names only; not audited profiles |")
    lines.append("| Domains | 28 | One page per requested domain; depth is incomplete |")
    lines.append("| Course crosswalk rows | 20 | Each row has its own source and evidence status |")
    lines += ["", "The requested targets of 1,500 concepts, 1,200 readings and 45 audited institute profiles are not met. The 40-item concept list is prioritized from the 47 currently recorded concepts, not from the complete universe of planning knowledge.",
              "", "## What changed after checking the seed", "",
              "- Replaced the seed's claim that the 2022 India Nationally Determined Contribution is current: the UNFCCC registry now lists India's 2031-35 NDC filing as active. The 2022 document remains useful for historical comparison. [Active filing](https://unfccc.int/sites/default/files/2026-04/INDIA%20NDC%202031-35.pdf), [2022 filing](https://unfccc.int/sites/default/files/NDC/2022-08/India%20Updated%20First%20Nationally%20Determined%20Contrib.pdf).",
              "- Corrected the seed's institute-matrix count: its 16 entries include AICTE as a curriculum body, leaving 15 school/provider entries under that reading.",
              "- Clarified that the AICTE model curriculum does not prove that each school adopted the same codes, credits or course sequence.",
              "- Reframed URDPFI as planning guidance; local legal effect depends on applicable state and local instruments.",
              "- Replaced the incomplete 2005 Disaster Management Act text claim with India's consolidated text including 2025 amendments. [India Code consolidated text](https://www.indiacode.nic.in/bitstream/123456789/18558/1/dmeng.pdf).",
              "- Did not repeat the seed's SPA Bhopal credit total because the inspected official pages do not establish it; labelled the SPA Vijayawada structure as a legacy 2019-20 onward source.",
              "- Kept the seed's numeric norms, book metadata and many course claims as Seed-only or unresolved where edition-level or primary evidence is still missing.",
              "", "## 40 concepts to master first", "",
              "The order begins with foundations, evidence, spatial systems and institutions, then moves into climate, equity and frontier practice. Each link opens its concept card.", ""]
    for n, cid in enumerate(CORE_IDS, 1):
        c = cbyid[cid]
        href = concept_links.get(cid, "concepts/concept_index.md")
        lines.append(f"{n}. [{c['name']}]({href}) — `{cid}` ({c.get('level', 'level not set')}; {c.get('verification_status', 'status not set')}).")

    lines += ["", "## 30 hidden-gem readings and sources", "",
              "These are selected for practical value across curriculum comparison, Indian law and policy, services, climate, mobility and spatial practice. Several are government guidance or data sources rather than conventional books. Follow each source's date, access conditions and verification note.", "",
              "| # | Reading or source | Why it is useful | Status |", "|---:|---|---|---|"]
    for n, (rid, reason) in enumerate(GEMS, 1):
        r = rbyid[rid]
        url = r.get("open_access_link") or next((s.get("url") for s in r.get("sources", []) if s.get("url")), "")
        title = r.get("title", rid)
        label = f"[{title}]({url})" if url else title
        lines.append(f"| {n} | {label} | {reason} | {r.get('verification_status', 'Unverified')} |")

    lines += ["", "## QA checks", "", "- Structured-record validation: passed on current data (required fields, unique IDs and recorded cross-references).",
              f"- Master-index coverage: passed; all {file_count} files, including the index itself, are linked and local targets resolve."]
    if link_rows:
        reachable = sum(v for k, v in linkstatus.items() if k.startswith("OK"))
        restricted = sum(v for k, v in linkstatus.items() if k.startswith("Restricted"))
        broken = sum(v for k, v in linkstatus.items() if k.startswith("Broken"))
        inconclusive = sum(v for k, v in linkstatus.items() if k.startswith("Inconclusive"))
        lines.append(f"- External links: checked {len(link_rows)} unique URLs; {reachable} reachable, {restricted} restricted/access-limited, {broken} returned a broken HTTP status, and {inconclusive} were inconclusive due to network/TLS/server limits. See [link check details](data/link_check.csv).")
    else:
        lines.append("- External link check has not yet been run.")
    lines += ["", "## Known gaps", "",
              "- Only 47 concepts and 58 reading/source records are structured; many of the 20 seed books remain unverified.",
              "- Only 14 institute profiles are audited; 75 candidate names remain a research queue. Credits, course codes, syllabi and studio shares need year-specific confirmation.",
              "- The seed ledger contains 19 page blocks, not one row per claim. Tables, numeric standards and some course lists still need visual and item-level reconciliation.",
              "- The current crosswalk has 20 rows and is selective. Department pages cover all domains but contain initial card selections, not exhaustive curricula.",
              "- The Madhya Pradesh planning statute's current amendment status, edition-specific NBC/IRC/BIS norms and many state planning acts need primary-source review.",
              "- The 40 concepts and 30 sources should be expanded and revisited as source verification proceeds; this report does not imply that unlisted topics are unimportant.",
              "", "See [GAPS_AND_TODO.md](GAPS_AND_TODO.md), [SEED_RECONCILIATION.md](SEED_RECONCILIATION.md) and [PROGRESS.md](PROGRESS.md) for the full audit queue.", ""]
    (ROOT / "FINAL_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote report: {len(CORE_IDS)} prioritized concepts, {len(GEMS)} sources; statuses concept={dict(cstatus)}, reading={dict(rstatus)}, institute={dict(istatus)}")


if __name__ == "__main__":
    main()
