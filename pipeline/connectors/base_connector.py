from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

@dataclass(frozen=True)
class SourceRecord:
    repository_id: str
    relative_path: str
    section: str | None
    row_reference: str | None
    payload: dict[str, Any]
    source_record_id: str | None = None

class RepositoryConnector(ABC):
    """Extension contract for adding another planning knowledge repository."""
    repository_id: str
    entity_types: tuple[str, ...]

    @abstractmethod
    def discover(self, root: Path) -> Iterable[Path]:
        """Yield source files in deterministic relative-path order."""
        raise NotImplementedError

    @abstractmethod
    def parse(self, path: Path) -> Iterable[SourceRecord]:
        """Yield byte-faithful original values and exact row/document provenance."""
        raise NotImplementedError

    @abstractmethod
    def map_record(self, record: SourceRecord) -> dict[str, Any]:
        """Return canonical fields plus unmapped attributes without discarding source columns."""
        raise NotImplementedError
