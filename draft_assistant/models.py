from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Literal, Set

RankName = Literal[
    "herald",
    "guardian",
    "crusader",
    "archon",
    "legend",
    "ancient",
    "divine_immortal",
]

RoleName = Literal[
    "carry",
    "mid",
    "offlane",
    "soft_support",
    "hard_support",
]

LaneName = Literal["safe", "mid", "offlane"]


@dataclass
class Hero:
    name: str
    primary_role: RoleName
    roles: Set[RoleName]
    lanes: Set[LaneName]
    tags: Set[str] = field(default_factory=set)


@dataclass
class DraftState:
    own_picks: List[str] = field(default_factory=list)
    enemy_picks: List[str] = field(default_factory=list)
    own_bans: List[str] = field(default_factory=list)
    enemy_bans: List[str] = field(default_factory=list)


@dataclass
class RuleData:
    counters: Dict[str, Dict[str, float]]
    synergies: Dict[str, Dict[str, float]]
    lane_counters: Dict[str, Dict[str, float]]

