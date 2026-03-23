from __future__ import annotations

from typing import Dict, List

from .data_loader import load_heroes, load_rules, normalise_hero_name, parse_rank, parse_role
from .engine import suggest_heroes
from .models import DraftState, Hero, RankName, RoleName


def _prompt(text: str) -> str:
    return input(text).strip()


def _print_header(title: str) -> None:
    print()
    print("=" * len(title))
    print(title)
    print("=" * len(title))


def _parse_hero_list(raw: str, heroes: Dict[str, Hero]) -> List[str]:
    if not raw.strip():
        return []
    result: List[str] = []
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    for p in parts:
        key = normalise_hero_name(p)
        if key in heroes:
            result.append(heroes[key].name)
        else:
            print(f"  ! Unknown hero '{p}', ignoring.")
    return result


def _prompt_rank() -> RankName:
    print("Enter your rank (e.g. Herald, Guardian, Crusader, Archon, Legend, Ancient, Divine/Immortal).")
    raw = _prompt("Rank: ")
    rank = parse_rank(raw)
    print(f"Using rank: {rank.replace('_', ' ').title()}")
    return rank


def _prompt_role() -> RoleName:
    print("Enter the role you are drafting for (carry, mid, offlane, soft_support, hard_support or pos1..pos5).")
    raw = _prompt("Role: ")
    role = parse_role(raw)
    print(f"Drafting for role: {role.replace('_', ' ').title()}")
    return role


def interactive_session() -> None:
    heroes = load_heroes()
    rules = load_rules()

    _print_header("Dota 2 Draft Assistant")

    rank = _prompt_rank()
    role = _prompt_role()

    print()
    print("Enter your team's current picks (comma-separated hero names).")
    own_raw = _prompt("Your picks: ")
    own_picks = _parse_hero_list(own_raw, heroes)

    print()
    print("Enter the enemy team's current picks (comma-separated hero names).")
    enemy_raw = _prompt("Enemy picks: ")
    enemy_picks = _parse_hero_list(enemy_raw, heroes)

    draft = DraftState(
        own_picks=own_picks,
        enemy_picks=enemy_picks,
        own_bans=[],
        enemy_bans=[],
    )

    suggestions = suggest_heroes(heroes, rules, draft, rank, role)

    _print_header("Top Overall Picks (up to 5)")
    overall = suggestions["overall"]
    if not overall:
        print("No positive overall recommendations for this draft (all heroes scored <= 0).")
    else:
        for idx, b in enumerate(overall, start=1):
            print(f"{idx}. {b.hero.name}  [score: {b.total_score:.2f}]")
            reason = b.short_reason_overall()
            if reason:
                print(f"   -> {reason}")

    _print_header("Best Lane Matchup Picks (3)")
    for idx, b in enumerate(suggestions["lane"], start=1):
        print(f"{idx}. {b.hero.name}  [lane score: {b.lane_score:.2f}]")
        reason = b.short_reason_lane()
        if reason:
            print(f"   -> {reason}")
        hero_key = normalise_hero_name(b.hero.name)
        hero_lane_counters = rules.lane_counters.get(hero_key, {})
        if enemy_picks:
            matchup_parts = []
            for enemy_name in enemy_picks:
                enemy_key = normalise_hero_name(enemy_name)
                value = hero_lane_counters.get(enemy_key, 0.0)
                matchup_parts.append(f"vs {enemy_name} ({value:+.2f})")
            print(f"   -> Lane matchups: " + ", ".join(matchup_parts))

    _print_header("Team Synergy & Composition Picks (2)")
    for idx, b in enumerate(suggestions["synergy"], start=1):
        print(f"{idx}. {b.hero.name}  [synergy score: {b.synergy_score:.2f}, role score: {b.role_score:.2f}]")
        reason = b.short_reason_synergy()
        if reason:
            print(f"   -> {reason}")


def main() -> None:
    try:
        interactive_session()
    except KeyboardInterrupt:
        print("\nExiting.")

