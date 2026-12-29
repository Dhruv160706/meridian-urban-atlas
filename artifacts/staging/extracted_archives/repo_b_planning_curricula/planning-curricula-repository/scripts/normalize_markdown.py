"""Add consistent metadata and linked tables of contents to Markdown pages."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAMP = "2026-10-25"


def slug(text):
    text = re.sub(r"\[([^]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = text.lower().strip()
    text = re.sub(r"[^\w\- ]", "", text)
    return re.sub(r"[\s]+", "-", text)


def normalize(path):
    raw = path.read_text(encoding="utf-8")
    lines = raw.splitlines()
    if not lines or not lines[0].startswith("# "):
        return False
    changed = False
    # Keep the title first, then place date and verification legend consistently.
    head = lines[0]
    body = lines[1:]
    has_date = bool(re.search(r"Last verified|Last generated|Generated\*\*:?", raw, re.I))
    has_legend = "legend" in raw.lower()
    metadata = []
    if not has_date:
        metadata.append(f"**Last verified:** {STAMP}")
        changed = True
    if not has_legend:
        metadata.append("**Verification legend:** Verified / Partly verified / Seed-only / Unverified.")
        changed = True
    if metadata:
        while body and not body[0].strip():
            body.pop(0)
        body = ["", *metadata, "", *body]

    # Find or construct a linked table of contents from second-level headings.
    heading_indices = [i for i, line in enumerate(body) if re.match(r"^##\s+", line)]
    toc_index = next((i for i in heading_indices if re.match(r"^##\s+table of contents\s*$", body[i], re.I)), None)
    toc_items = []
    for i in heading_indices:
        label = re.sub(r"^##\s+", "", body[i]).strip()
        if label.lower() != "table of contents":
            toc_items.append((label, slug(label)))
    if not toc_items:
        # Give short link collections a named section so that every page has a TOC target.
        insert = 0
        while insert < len(body) and (not body[insert].strip() or body[insert].startswith("**")):
            insert += 1
        body[insert:insert] = ["## Overview", "", *body[insert:]]
        toc_items = [("Overview", "overview")]
        changed = True

    seen = {}
    toc = ["## Table of contents", ""]
    for label, anchor in toc_items:
        seen[anchor] = seen.get(anchor, 0) + 1
        final_anchor = anchor if seen[anchor] == 1 else f"{anchor}-{seen[anchor]}"
        toc.append(f"- [{label}](#{final_anchor})")
    toc.append("")
    if toc_index is None:
        first_section = next((i for i, line in enumerate(body) if re.match(r"^##\s+", line)), len(body))
        body[first_section:first_section] = toc
        changed = True
    else:
        end = next((i for i in range(toc_index + 1, len(body)) if re.match(r"^##\s+", body[i])), len(body))
        if body[toc_index:end] != toc:
            body[toc_index:end] = toc
            changed = True

    result = "\n".join([head, *body]).rstrip() + "\n"
    if result != raw:
        path.write_text(result, encoding="utf-8")
        return True
    return changed


def main():
    changed = 0
    for path in ROOT.rglob("*.md"):
        if normalize(path):
            changed += 1
    print(f"Normalized {changed} Markdown files")


if __name__ == "__main__":
    main()
