# Extensibility and Connectors

## Connector contract

pipeline/connectors/base_connector.py defines an abstract interface:

- discover(root) yields files in deterministic order.
- parse(path) yields SourceRecord values with exact source path, section, and row reference.
- map_record(record) maps explicit source values to canonical fields and retains every unmapped source attribute.

Every connector must keep source strings in original fields, preserve raw payloads, emit provenance references for loaded fields, and account for records as loaded, merged duplicates, or logged exclusions. Inferred mappings belong in enrichment tables and must include a stable rule name, confidence, and evidence.

## Worked example: future planning legislation repository

    from pathlib import Path
    from pipeline.connectors.base_connector import RepositoryConnector, SourceRecord

    class PlanningPolicyConnector(RepositoryConnector):
        repository_id = "Repo_C_Planning_Policy"
        entity_types = ("policy_documents",)

        def discover(self, root: Path):
            yield from sorted(root.rglob("*.md"))

        def parse(self, path: Path):
            text = path.read_text(encoding="utf-8")
            yield SourceRecord(
                repository_id=self.repository_id,
                relative_path=path.as_posix(),
                section="document",
                row_reference="1",
                payload={"document_text_original": text},
            )

        def map_record(self, record: SourceRecord):
            return {
                "document_text_original": record.payload["document_text_original"],
                "additional_verified_attributes_json": {},
            }

A production connector would also parse headings and structured tables, map explicit issuing body, jurisdiction, date, and source URL fields, and insert raw rows and field provenance through the same SQLite contract. Missing jurisdiction or legal status must not be inferred from a document title.
