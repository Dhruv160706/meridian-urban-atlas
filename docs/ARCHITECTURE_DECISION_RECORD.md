# Architecture Decision Record

## Decision

Use an offline-first local browser app served by a Python standard-library HTTP server, backed by SQLite and a deterministic ingestion pipeline.

## Environment evidence

- Windows desktop with Node.js and ArcGIS Pro Python 3.11 available. The generic python and py launchers are not registered.
- Source data is CSV, JSON, Markdown, and one PDF. The local app requires no downloaded dependencies.
- SQLite supports parameterised local queries; the browser uses local assets and localStorage for personal state.

## Result

Search and browsing work without external fonts, map tiles, cloud services, APIs, analytics, or tracking scripts. Captured URL statuses remain dated source observations, not a live availability guarantee.

## Search fallback

The bundled ArcGIS Pro SQLite 3.46.1 runtime does not expose FTS5. The implementation stores searchable records and token vocabulary in ordinary SQLite tables, performs case-folded substring matching, and applies deterministic typo correction. It does not claim FTS/BM25, Boolean, phrase, or semantic search. Regression results and limitations are recorded in `TEST_AND_VERIFICATION_REPORT.md` and `KNOWN_LIMITATIONS.md`.
