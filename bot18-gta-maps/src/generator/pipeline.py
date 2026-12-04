"""End-to-end generator orchestration — writes rows to bot18_maps."""
from __future__ import annotations

import random
import uuid
from dataclasses import asdict
from typing import Any

from shared.db import execute
from shared.logging import get_logger

from src import config as _cfg
from src.generator import checkpoints as cp
from src.generator import exporter, metadata, props, regions
from src.generator.drivable_mask import load_mask
from src.generator.pick_personality import pick as pick_personality

log = get_logger("bot18.generator.pipeline")


RACE_TYPES = ("standard", "stunt", "gta_race", "rally", "arena")


def generate_batch(n: int | None = None) -> list[str]:
    cap = n or _cfg.maps_per_night()
    ids: list[str] = []
    for _ in range(cap):
        try:
            mid = generate_one()
            if mid:
                ids.append(mid)
        except Exception as e:  # noqa: BLE001
            log.warning("generate_one failed: %s", e)
    return ids


def generate_one(*, seed: int | None = None) -> str | None:
    rng = random.Random(seed)
    personality = pick_personality(rng=rng)
    race_type = rng.choice(RACE_TYPES)
    region = regions.pick_region(race_type, rng=rng)
    mask = load_mask()
    path = cp.generate_path(
        region,
        race_type=race_type,
        rng=rng,
        mask=mask,
        count_range=personality.checkpoint_count_range,
        min_turn_deg=personality.min_turn_deg_override,
    )
    if len(path) < 6:
        log.info("path too short (%d checkpoints) — skipping", len(path))
        return None
    props_out = props.place_props(path, race_type=race_type, rng=rng)
    env = metadata.random_env(rng)
    vehicle_class = metadata.random_vehicle(race_type, rng, pool=personality.vehicle_pool)
    log.info("generating %s / %s / %s", personality.name, race_type, region.name)
    try:
        title, description = metadata.generate_title_and_description(region.name, race_type, vehicle_class, env)
    except Exception as e:  # noqa: BLE001
        log.warning("LLM title/desc failed: %s", e)
        title = f"{region.name} {race_type}"[:32]
        description = f"A {race_type} race through {region.name}."

    track_id = str(uuid.uuid4())
    doc = exporter.build_rsc_json(
        track_id=track_id,
        title=title,
        description=description,
        race_type=race_type,
        region=region.name,
        vehicle_class=vehicle_class,
        env=env,
        checkpoints=[asdict(c) for c in path],
        props=[asdict(p) for p in props_out],
    )
    ok, notes = exporter.validate(doc)
    if not ok:
        log.warning("validator rejected map: %s", notes)
        return None
    path_file = exporter.write_json(doc)

    pred = {
        "checkpoint_count": len(path),
        "prop_count": len(props_out),
        "difficulty": "easy" if len(path) < 10 else "medium" if len(path) < 16 else "hard",
    }
    execute(
        """
        INSERT INTO bot18_maps (id, title, description, race_type, region, vehicle_class,
                                lap_count, time_of_day, weather, checkpoint_count, json_path,
                                personality, playtest_pred, validator_notes)
        VALUES (%s::uuid, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s)
        """,
        (
            track_id, title, description, race_type, region.name, vehicle_class,
            env["lap_count"], env["time_of_day"], env["weather"], len(path), str(path_file),
            personality.name, _json(pred), notes,
        ),
    )
    return track_id


def _json(d: dict[str, Any]) -> str:
    import json
    return json.dumps(d)
