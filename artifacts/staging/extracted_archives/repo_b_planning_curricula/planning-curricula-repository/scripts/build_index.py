"""Regenerate the concept graph and the master repository index."""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_json(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def mdlink(path):
    rel = path.relative_to(ROOT).as_posix()
    return f"[{rel}]({rel})"


def main():
    concepts = load_json("concepts.json")
    readings = load_json("readings.json")
    inst_data = load_json("institutes.json")
    profiles = inst_data.get("profiles", [])
    candidates = inst_data.get("candidates", [])
    with (ROOT / "crosswalk" / "course_crosswalk.csv").open(encoding="utf-8-sig", newline="") as f:
        courses = list(csv.DictReader(f))
    cstatus = Counter(c.get("verification_status", "Missing") for c in concepts)
    rstatus = Counter(r.get("verification_status", "Missing") for r in readings)
    istatus = Counter(p.get("verification_status", "Missing") for p in profiles if isinstance(p, dict))

    # Render the whole concept set and its recorded links; graph edges are not causal claims.
    lines = ["# Concept graph", "", "**Last generated:** 2026-10-25  ",
             "Edges show recorded prerequisite or related-concept links; they do not imply causation.",
             "", "## Table of contents", "", "- [Graph](#graph)", "- [Legend](#legend)", "", "## Graph", "",
             "<pre class=\"mermaid\">", "flowchart LR"]
    ids = {c.get("id") for c in concepts if c.get("id")}
    for c in concepts:
        cid = c["id"]
        label = c.get("name", cid).replace('"', "'").replace("[", "(").replace("]", ")")
        lines.append(f'  {cid}["{label}"]')
    edges = set()
    for c in concepts:
        for field, edge_type in (("prerequisites", "prerequisite"), ("related_concepts", "related")):
            for other in c.get(field, []) or []:
                if other in ids and other != c.get("id"):
                    a, b = (other, c["id"]) if edge_type == "prerequisite" else sorted((other, c["id"]))
                    edge = (a, b, edge_type)
                    if edge not in edges:
                        edges.add(edge)
                        lines.append(f"  {a} -->|{edge_type}| {b}")
    lines += ["</pre>", "", "## Legend", "", "- `prerequisite`: a recorded learning dependency.",
              "- `related`: a recorded conceptual connection.", "- Missing links are not inferred.", ""]
    (ROOT / "crosswalk" / "concept_graph.md").write_text("\n".join(lines), encoding="utf-8")

    sections = [
        ("Start here", ["00_MASTER_INDEX.md", "README.md", "FINAL_REPORT.md", "SCOPE.md", "PROGRESS.md", "GAPS_AND_TODO.md", "SEED_RECONCILIATION.md", "CHANGELOG.md", "concepts/acronyms.md"]),
        ("Institutes", sorted((ROOT / "institutes").rglob("*.md")) + sorted((ROOT / "institutes").rglob("*.csv"))),
        ("Departments", sorted((ROOT / "departments").glob("*.md"))),
        ("Concepts and crosswalks", sorted((ROOT / "concepts").rglob("*.md")) + sorted((ROOT / "crosswalk").rglob("*.md")) + sorted((ROOT / "crosswalk").rglob("*.csv"))),
        ("Readings", sorted((ROOT / "readings").rglob("*.md")) + sorted((ROOT / "readings").rglob("*.csv"))),
        ("Methods", sorted((ROOT / "methods").rglob("*.md"))),
        ("Studios", sorted((ROOT / "studios").rglob("*.md"))),
        ("Learning paths", sorted((ROOT / "learning_paths").rglob("*.md"))),
        ("Frontier", sorted((ROOT / "frontier").rglob("*.md"))),
        ("Structured data and source record", sorted((ROOT / "data").rglob("*"))),
        ("Scripts", sorted((ROOT / "scripts").glob("*.py"))),
    ]
    sections = [(title, [ROOT / p if isinstance(p, str) else p for p in paths]) for title, paths in sections]
    inventory = set()
    for _, paths in sections:
        for p in paths:
            if p.is_file():
                inventory.add(p)

    out = ["# Master index", "", "**Last generated:** 2026-10-25  ",
           "**Verification legend:** Verified / Partly verified / Seed-only / Unverified.", "",
           "Counts are records currently present, not completion of the larger targets. Seed-only and partly verified records remain explicitly labeled.",
           "", "## Table of contents", "", "- [Repository counts](#repository-counts)", "- [Navigate by collection](#navigate-by-collection)", "- [File coverage](#file-coverage)", "", "## Repository counts", "",
           "| Record type | Total | Status detail |", "|---|---:|---|"]
    out.append(f"| Concepts | {len(concepts)} | " + "; ".join(f"{k}: {v}" for k, v in sorted(cstatus.items())) + " |")
    out.append(f"| Readings and source records | {len(readings)} | " + "; ".join(f"{k}: {v}" for k, v in sorted(rstatus.items())) + " |")
    out.append(f"| Audited institute profiles | {len(profiles)} | " + "; ".join(f"{k}: {v}" for k, v in sorted(istatus.items())) + " |")
    out.append(f"| Institute candidate queue | {len(candidates)} | Names queued; not equivalent to verified profiles |")
    out.append(f"| Course crosswalk rows | {len(courses)} | Individual rows retain their own evidence labels |")
    out.append("| Planning domains | 28 | One page for each requested domain |")
    out += ["", "## Navigate by collection", ""]
    for title, paths in sections:
        out += [f"### {title}", ""]
        if title == "Start here":
            for name in paths:
                p = ROOT / name
                if p.exists():
                    out.append(f"- {mdlink(p)}")
        else:
            for p in paths:
                if p.is_file():
                    out.append(f"- {mdlink(p)}")
        out.append("")
    out += ["## File coverage", "", f"The index links {len(inventory)} repository files in the collections above. The supplied seed PDF is retained at `data/seed_source.pdf`; extraction and source records are linked above.", ""]
    (ROOT / "00_MASTER_INDEX.md").write_text("\n".join(out), encoding="utf-8")
    print(f"Indexed {len(inventory)} files; concepts={len(concepts)}, readings={len(readings)}, institutes={len(profiles)}, candidates={len(candidates)}, course_rows={len(courses)}")


if __name__ == "__main__":
    main()
