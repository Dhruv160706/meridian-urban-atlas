"""Regenerate the human-readable source register from the local learning catalogue."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = ROOT / "frontend" / "assets" / "digital-learning.json"
OUTPUT = ROOT / "docs" / "SOURCES_REGISTER_LEARNING.md"


def source_status(item):
    text = str(item.get("provenance", ""))
    lowered = text.lower()
    if "http 503" in lowered:
        return "HTTP 503 on 2026-11-12; retry. " + text
    if "did not respond" in lowered:
        return "Did not respond on 2026-11-12; retry. " + text
    if "http 403" in lowered:
        return "HTTP 403 on 2026-11-12; retry in a regular browser. " + text
    if "returned http 200" in lowered:
        return "HTTP 200 on 2026-11-12. " + text
    if "reviewed 2026-11-12" in lowered:
        return "Official page content reviewed 2026-11-12. " + text
    if "checked 2026-11-12" in lowered:
        return "Official page checked 2026-11-12. " + text
    return "Publisher/source lead; details not independently reviewed. " + text


def cell(value):
    return str(value or "").replace("|", r"\|").replace("\n", " ")


def main():
    catalogue = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    items = catalogue["items"]
    lines = [
        "# Digital learning source register", "",
        f"Reviewed 12 November 2026 · {len(items)} listed resources · URLs checked selectively from official publishers and channels. A successful response confirms only that a URL answered; it does not certify course quality, ongoing availability, credentials, or legal fitness.",
        "", "## Catalogue entries", "",
        "| Resource | Provider | Type | Link status / provenance | URL |",
        "|---|---|---|---|---|",
    ]
    for item in items:
        url = item["url"]
        lines.append(
            f"| {cell(item['title'])} | {cell(item.get('provider'))} | {cell(item.get('kind'))} | "
            f"{cell(source_status(item))} | [{cell(url)}]({url}) |"
        )
    item_by_id = {item["id"]: item for item in items}
    lines += [
        "", "## Planning Studio reading routes", "",
        "These eight reading sequences are editorially curated routes for the matching NagarLens studio templates. They are not official school syllabi or endorsements. Ordering is a suggested progression; applicability, legal currency, and local standards must be checked by the student and instructor.", "",
        "| Studio route | Suggested sequence |",
        "|---|---|",
    ]
    for guide in catalogue.get("reading_guides", []):
        refs = []
        for resource_id in guide["items"]:
            item = item_by_id[resource_id]
            refs.append(f"[{cell(item['title'])}]({item['url']})")
        lines.append(f"| {cell(guide['title'])} | " + " → ".join(refs) + " |")
    lines += [
        "", "## Planning Studio curriculum references", "",
        "Studio templates cite these primary-source pages as curriculum examples. A linked curriculum informs an exercise; it does not establish that a school requires every method or deliverable in the template. The UCL page returned HTTP 403 during the automated check and should be opened in a normal browser before use.", "",
        "| Reference used by templates | Official source | Check |",
        "|---|---|---|",
        "| SPA Delhi · Urban Planning M.Plan curriculum | [Course curriculum PDF](https://spa.ac.in/sites/default/files/2024-05/COURSE-CURRICULUM.pdf) | HTTP 200 on 2026-11-12 |",
        "| SPA Delhi · Integrated B.Plan–M.Plan curriculum | [Integrated curriculum PDF](https://spa.ac.in/sites/default/files/2024-05/Integrated-B.plan-and-M.Plan-Course-Curriculum.PDF) | HTTP 200 on 2026-11-12 |",
        "| SPA Delhi · M.Plan Transport Planning syllabus | [Transport planning syllabus PDF](https://spa.ac.in/sites/default/files/2024-07/11_syllabus_tp.pdf) | HTTP 200 on 2026-11-12 |",
        "| IIT Roorkee · Transportation Planning and Management Studio | [PG notification / curriculum PDF](https://iitr.ac.in/Academics/static/Notifications/PG%20Notifications/153.2.2_5_CTRANS.pdf) | HTTP 200 on 2026-11-12 |",
        "| CEPT · Master’s in Urban Planning | [Programme page](https://cept.ac.in/programs/masters-in-urban-planning) | HTTP 200 on 2026-11-12 |",
        "| CEPT · Master’s in Urban Transport Systems | [Programme page](https://cept.ac.in/programs/masters-in-urban-transport-systems) | HTTP 200 on 2026-11-12 |",
        "| UCL Bartlett · Urban Planning specialist modules | [Specialising your degree](https://www.ucl.ac.uk/bartlett/planning/study/postgraduate-urban-planning-degrees/specialising-your-urban-planning-masters-degree) | HTTP 403 on 2026-11-12; retry |",
        "", "## Source-use rules", "",
        "- NPTEL course-title and URL rows came from the user-provided workbook. The 20 supplied course URLs returned HTTP 200 on the review date; live offerings, schedules, syllabus details, language, fees and certificate terms were not independently confirmed.",
        "- NULP course descriptions and selected public-space course durations/terms are short curator summaries from official catalog pages. The individual UN-Habitat public-space course start links redirect to sign-in; an account may be needed to begin.",
        "- Editorial topic and skill tags help students find resources; they do not imply that the curator reviewed or endorsed the full course.",
        "- Do not copy or host course material, provider images, videos or readings without checking reuse terms. NagarLens stores links and short editorial descriptions only.",
        "- Link status is point-in-time on 2026-11-12 and may change. A client-rendered shell or a 200 response is not proof that a course can currently be enrolled in.",
    ]
    OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Updated source register with {len(items)} catalogue entries.")


if __name__ == "__main__":
    main()
