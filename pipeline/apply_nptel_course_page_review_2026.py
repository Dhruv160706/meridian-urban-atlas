"""Apply provider-verified metadata for the 20 NPTEL links in the user's workbook."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
MANIFEST = BASE / "data" / "curated" / "nptel_course_pages_2026-11-12.json"
CATALOGUE = BASE / "frontend" / "assets" / "digital-learning.json"
REGISTER = BASE / "docs" / "SOURCES_REGISTER_LEARNING.md"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def review_section(review: dict) -> str:
    rows = [
        "| Official course title | Host institute | Instructor(s) listed | Workbook title | NPTEL page |",
        "|---|---|---|---|---|",
    ]
    for course in review["courses"]:
        instructors = ", ".join(course["instructors"])
        rows.append(
            f"| {course['page_heading']} | {course['host_institute']} | {instructors} | "
            f"{course['workbook_title']} | [Open course page]({course['course_url']}) |"
        )
    return "\n".join([
        "## NPTEL course-page review",
        "",
        f"Reviewed {review['reviewed_on']}. {review['review_basis']}",
        "",
        *rows,
        "",
        "These records verify the details visible on each official course page. They do not establish that a new course run is open or verify detailed syllabus, duration, language, fees or certificate terms.",
        "",
    ])


def apply() -> dict:
    review = load_json(MANIFEST)
    catalogue = load_json(CATALOGUE)
    courses = review.get("courses", [])
    by_url = {item.get("url"): item for item in catalogue.get("items", [])}
    if len(courses) != 20 or len({course.get("course_url") for course in courses}) != 20:
        raise ValueError("The review manifest must contain 20 unique NPTEL course pages.")

    verified_fields = ["official course-page title", "host institute", "listed instructor(s)"]
    not_verified = [
        "current course run or enrolment window",
        "detailed syllabus",
        "duration or workload",
        "language",
        "fees",
        "certificate terms",
    ]
    for course in courses:
        item = by_url.get(course["course_url"])
        if not item or item.get("kind") != "course":
            raise ValueError(f"No matching NPTEL course entry exists for {course['course_url']}.")
        if not item.get("workbook_title"):
            item["workbook_title"] = item["title"]
        item.update({
            "title": course["title"],
            "official_page_title": course["page_heading"],
            "host_institute": course["host_institute"],
            "instructors": course["instructors"],
            "verification_status": "Partly verified",
            "verified_fields": verified_fields,
            "not_verified_fields": not_verified,
            "current_run": "Not confirmed",
            "duration": "Not stated on the reviewed course page",
            "certification": "Not confirmed on the reviewed course page",
            "availability": "Official course-detail page is reachable; the next course run or enrolment window is not confirmed.",
            "provenance": (
                f"Partly verified. Official NPTEL course-detail page reviewed {review['reviewed_on']}; its title, host institute and "
                f"listed instructor(s) were recorded. The workbook title is retained as an alias where it differs. "
                "A current course run, detailed syllabus, duration, language, fees and certificate terms were not verified."
            ),
            "last_checked": review["reviewed_on"],
        })
    if sum(1 for item in catalogue["items"] if item["url"].startswith("https://nptel.ac.in/courses/")) != 20:
        raise ValueError("The local catalogue no longer has exactly the 20 workbook NPTEL course links.")

    REGISTER.parent.mkdir(parents=True, exist_ok=True)
    text = REGISTER.read_text(encoding="utf-8")
    text = text.replace(
        "Reviewed 12 November 2026 · 65 listed resources · URLs checked selectively from official publishers and channels.",
        "Reviewed 12 November 2026 · 65 listed resources. All 20 NPTEL course-detail pages from the shared workbook were opened; other URLs were checked selectively.",
    )
    for course in courses:
        url = course["course_url"]
        alias = course["workbook_title"]
        alias_note = f" Workbook label retained: {alias}." if alias != course["title"] else ""
        replacement = (
            f"| {course['title']} | NPTEL / SWAYAM | course | Official detail page reviewed {review['reviewed_on']}; "
            f"title, host institute and instructor verified. Current run, syllabus detail, duration, language, fee and "
            f"certificate terms not confirmed.{alias_note} | [{url}]({url}) |"
        )
        lines = text.splitlines()
        for index, line in enumerate(lines):
            if url in line and line.startswith("| "):
                lines[index] = replacement
                break
        else:
            raise ValueError(f"Source-register row is missing for {url}.")
        text = "\n".join(lines) + "\n"

    section = review_section(review)
    marker = "## NPTEL course-page review"
    if marker in text:
        start = text.index(marker)
        next_section = text.find("\n## ", start + len(marker))
        text = text[:start] + text[next_section + 1:] if next_section >= 0 else text[:start]
    insert_at = text.find("## Curation and uncertainty")
    if insert_at < 0:
        text = text.rstrip() + "\n\n" + section
    else:
        text = text[:insert_at] + section + text[insert_at:]

    CATALOGUE.write_text(json.dumps(catalogue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    REGISTER.write_text(text, encoding="utf-8")
    return {"course_pages": len(courses), "catalogue_items": len(catalogue["items"]), "register_rows": len(courses)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Update the local learning catalogue and source register")
    args = parser.parse_args()
    if args.apply:
        print(json.dumps(apply(), ensure_ascii=False, indent=2))
    else:
        review = load_json(MANIFEST)
        print(f"Validated {len(review['courses'])} NPTEL course-page records; use --apply to update the local catalogue.")


if __name__ == "__main__":
    main()
