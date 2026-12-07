from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CATALOG_PATH = ROOT / "data" / "patterns.json"


class CatalogError(RuntimeError):
    pass


class PatternCatalog:
    def __init__(self) -> None:
        try:
            raw = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise CatalogError(f"Could not load microservice catalog: {exc}") from exc
        self.groups = raw.get("groups", [])
        self.patterns = [
            {**item, "group": group["name"]}
            for group in self.groups
            for item in group.get("items", [])
        ]
        self.by_id = {item["id"]: item for item in self.patterns}
        if len(self.by_id) != len(self.patterns):
            raise CatalogError("Pattern IDs must be unique.")

    def validate_keys(self, keys: set[str]) -> None:
        missing, extra = set(self.by_id) - keys, keys - set(self.by_id)
        if missing or extra:
            raise CatalogError(
                f"Snippet catalog mismatch: missing={sorted(missing)}, extra={sorted(extra)}"
            )
