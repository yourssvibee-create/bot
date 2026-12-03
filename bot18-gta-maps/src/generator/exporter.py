"""Emit a Rockstar Content Creator-importable .json file.

Schema is the community-reversed shape documented on gta5-mods.com and in the
Guadmaz Map Editor repo. We validate against a jsonschema bundled under
`schemas/rsc_content_creator.schema.json`.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

try:
    import jsonschema  # type: ignore[import-untyped]
except ImportError:  # pragma: no cover
    jsonschema = None  # type: ignore[assignment]


EXPORT_DIR = Path("artifacts/maps")
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

_SCHEMA_PATH = Path(__file__).resolve().parent.parent.parent / "schemas" / "rsc_content_creator.schema.json"


def build_rsc_json(
    *,
    track_id: str,
    title: str,
    description: str,
    race_type: str,
    region: str,
    vehicle_class: str,
    env: dict[str, Any],
    checkpoints: list[dict[str, Any]],
    props: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "trackID": track_id,
        "schemaVersion": 1,
        "title": title,
        "description": description,
        "rules": {
            "raceType": race_type,
            "vehicleClass": vehicle_class,
            "lapCount": env["lap_count"],
            "timeOfDay": env["time_of_day"],
            "weather": env["weather"],
            "region": region,
            "weapons": race_type in {"gta_race", "arena"},
            "destructibleProps": race_type == "arena",
        },
        "checkpoints": checkpoints,
        "props": props,
    }


def validate(doc: dict[str, Any]) -> tuple[bool, str]:
    if not _SCHEMA_PATH.exists() or jsonschema is None:
        return True, "schema-less check (jsonschema or file missing)"
    try:
        schema = json.loads(_SCHEMA_PATH.read_text())
        jsonschema.validate(instance=doc, schema=schema)
        return True, "ok"
    except jsonschema.ValidationError as e:
        return False, f"schema validation failed: {e.message}"
    except Exception as e:  # noqa: BLE001
        return False, f"validate error: {e}"


def write_json(doc: dict[str, Any]) -> Path:
    path = EXPORT_DIR / f"{doc['trackID']}.json"
    path.write_text(json.dumps(doc, indent=2, sort_keys=True))
    return path
