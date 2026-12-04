"""Vehicle class / lap count / time-of-day / weather + Groq title & description."""
from __future__ import annotations

from typing import Any

from src import llm


VEHICLE_CLASSES = (
    "Super", "Sports", "Sports Classics", "Muscle", "Motorcycle", "Offroad", "SUVs",
)


def random_vehicle(race_type: str, rng, pool: tuple[str, ...] | None = None) -> str:
    if pool:
        return rng.choice(pool)
    if race_type == "rally":
        return rng.choice(("Offroad", "SUVs", "Muscle"))
    if race_type == "stunt":
        return rng.choice(("Super", "Sports", "Motorcycle"))
    if race_type == "arena":
        return rng.choice(("Muscle", "SUVs", "Offroad"))
    return rng.choice(VEHICLE_CLASSES)


def random_env(rng) -> dict[str, Any]:
    return {
        "time_of_day": rng.choice(("DAY", "SUNRISE", "SUNSET", "NIGHT")),
        "weather": rng.choice(("CLEAR", "CLOUDS", "RAIN", "FOG", "THUNDER")),
        "lap_count": rng.choice((1, 2, 3, 4, 5, 6, 8, 10)),
    }


def generate_title_and_description(region: str, race_type: str, vehicle_class: str, env: dict) -> tuple[str, str]:
    prompt = (
        "You're naming a GTA 5 Content Creator race.\n"
        f"Region: {region}. Type: {race_type}. Vehicle class: {vehicle_class}. "
        f"TOD: {env['time_of_day']}. Weather: {env['weather']}. Laps: {env['lap_count']}.\n"
        "Return TWO lines. Line 1: a catchy title, 32 characters MAX, references the region.\n"
        "Line 2: a 300-character description with a hook, difficulty, and style tag."
    )
    text = llm.draft(prompt).text
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    title = (lines[0] if lines else f"{region} {race_type}")[:32]
    desc = (lines[1] if len(lines) > 1 else f"A {race_type} race through {region}.")[:300]
    return title, desc
