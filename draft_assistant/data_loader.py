from __future__ import annotations

import json
from importlib import resources
from typing import Dict, Tuple

from .models import Hero, LaneName, RankName, RoleName, RuleData


def _load_json(package: str, filename: str) -> dict:
    with resources.files(package).joinpath(filename).open("r", encoding="utf-8") as f:
        return json.load(f)


def load_heroes() -> Dict[str, Hero]:
    data = _load_json("draft_assistant.data", "heroes.json")
    heroes: Dict[str, Hero] = {}
    for raw in data:
        name = raw["name"]
        primary_role: RoleName = raw["primary_role"]
        roles = set(raw.get("roles", []))
        lanes = set(raw.get("lanes", []))
        tags = set(raw.get("tags", []))
        key = normalise_hero_name(name)
        heroes[key] = Hero(
            name=name,
            primary_role=primary_role,
            roles=roles,
            lanes=lanes,
            tags=tags,
        )
    return heroes


def load_rules() -> RuleData:
    data = _load_json("draft_assistant.data", "rules.json")
    counters = data.get("counters", {})
    synergies = data.get("synergies", {})
    lane_counters = data.get("lane_counters", {})
    return RuleData(
        counters=counters,
        synergies=synergies,
        lane_counters=lane_counters,
    )


def normalise_hero_name(name: str) -> str:
    return name.strip().lower().replace(" ", "_")


def parse_rank(raw: str) -> RankName:
    value = raw.strip().lower().replace(" ", "_")
    mapping = {
        "herald": "herald",
        "guardian": "guardian",
        "crusader": "crusader",
        "archon": "archon",
        "legend": "legend",
        "ancient": "ancient",
        "divine": "divine_immortal",
        "immortal": "divine_immortal",
        "divine_immortal": "divine_immortal",
    }
    if value not in mapping:
        return "archon"
    return mapping[value]  # type: ignore[return-value]


def parse_role(raw: str) -> RoleName:
    value = raw.strip().lower().replace(" ", "_")
    aliases = {
        "pos1": "carry",
        "position1": "carry",
        "pos2": "mid",
        "position2": "mid",
        "pos3": "offlane",
        "position3": "offlane",
        "pos4": "soft_support",
        "position4": "soft_support",
        "pos5": "hard_support",
        "position5": "hard_support",
    }
    if value in aliases:
        return aliases[value]  # type: ignore[return-value]
    allowed: Tuple[RoleName, ...] = (
        "carry",
        "mid",
        "offlane",
        "soft_support",
        "hard_support",
    )
    for role in allowed:
        if value == role:
            return role
    return "carry"

