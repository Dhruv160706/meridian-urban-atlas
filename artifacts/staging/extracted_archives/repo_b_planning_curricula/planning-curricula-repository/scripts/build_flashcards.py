"""Export concept records to a two-column Anki-compatible CSV."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
records = json.loads((ROOT / "data" / "concepts.json").read_text(encoding="utf-8"))
out = ROOT / "data" / "concept_flashcards_anki.csv"
with out.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
    writer.writerow(["Front", "Back", "Tags"])
    for c in records:
        details = [c.get("definition", ""), c.get("explanation", "")]
        if c.get("formula_or_norm"):
            formula = c["formula_or_norm"]
            if isinstance(formula, dict):
                details.append("Formula/indicator: " + str(formula.get("statement", "")))
                if formula.get("variables"):
                    details.append("Variables: " + "; ".join(f"{k}: {v}" for k, v in formula["variables"].items()))
                if formula.get("worked_example"):
                    details.append("Example: " + formula["worked_example"])
            else:
                details.append("Formula/indicator: " + str(formula))
        details.append("Level: " + str(c.get("level", "")))
        details.append("Status: " + str(c.get("verification_status", "")))
        if c.get("prerequisites"):
            details.append("Prerequisites: " + ", ".join(c["prerequisites"]))
        if c.get("related_concepts"):
            details.append("Related: " + ", ".join(c["related_concepts"]))
        if c.get("sources"):
            details.append("Sources: " + "; ".join(s.get("url", "") for s in c["sources"] if s.get("url")))
        tags = ["planning"] + [str(t).replace(" ", "_") for t in c.get("tags", [])] + [str(d).lower() for d in c.get("departments", [])]
        writer.writerow([c.get("name", ""), "\n\n".join(x for x in details if x), " ".join(tags)])
print(f"Wrote {len(records)} flashcards to {out.relative_to(ROOT)}")
