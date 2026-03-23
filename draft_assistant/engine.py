from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from .data_loader import normalise_hero_name
from .models import DraftState, Hero, LaneName, RankName, RoleName, RuleData


def rank_level(rank: RankName) -> int:
    order = [
        "herald",
        "guardian",
        "crusader",
        "archon",
        "legend",
        "ancient",
        "divine_immortal",
    ]
    return order.index(rank) + 1


def compute_weights(rank: RankName) -> Dict[str, float]:
    lvl = rank_level(rank)

    w_c = 1.0 + 0.2 * (lvl - 1)  # 1.0 -> 2.2
    w_s = 0.5 + 0.25 * (lvl - 1)  # 0.5 -> 2.0
    w_l = 2.5 - 0.15 * (lvl - 1)  # 2.5 -> ~1.6
    w_r = 1.0 + 0.1 * (lvl - 1)  # 1.0 -> 1.6
    w_p = 3.0

    return {
        "w_c": w_c,
        "w_s": w_s,
        "w_l": w_l,
        "w_r": w_r,
        "w_p": w_p,
    }


@dataclass
class HeroScoreBreakdown:
    hero: Hero
    total_score: float
    counter_score: float
    synergy_score: float
    lane_score: float
    role_score: float
    preferred_role_bonus: float

    def short_reason_overall(self) -> str:
        parts: List[str] = []
        if self.counter_score > 0.5:
            parts.append("good vs enemy heroes")
        if self.lane_score > 0.5:
            parts.append("strong lane matchup")
        if self.synergy_score > 0.5:
            parts.append("synergises with your team")
        if self.role_score > 0.5:
            parts.append("fits team needs")
        if self.preferred_role_bonus > 0:
            parts.append("matches requested role")
        return ", ".join(parts) if parts else "solid all-round pick"

    def short_reason_lane(self) -> str:
        if self.lane_score <= 0:
            return "average or weak lane; consider for other reasons"
        return "strong lane vs likely opponents"

    def short_reason_synergy(self) -> str:
        parts: List[str] = []
        if self.synergy_score > 0.5:
            parts.append("combos well with allies")
        if self.role_score > 0.5:
            parts.append("fills missing role/utility")
        if not parts:
            return "solid fit for your draft"
        return ", ".join(parts)


def infer_lane_for_role(role: RoleName) -> LaneName:
    if role == "mid":
        return "mid"
    if role == "offlane":
        return "offlane"
    return "safe"


def score_candidate(
    candidate: Hero,
    heroes: Dict[str, Hero],
    rules: RuleData,
    draft: DraftState,
    rank: RankName,
    preferred_role: RoleName,
) -> HeroScoreBreakdown | None:
    key = normalise_hero_name(candidate.name)

    picked_or_banned = key in map(normalise_hero_name, draft.own_picks + draft.enemy_picks + draft.own_bans + draft.enemy_bans)
    if picked_or_banned:
        return None

    enemy_keys = [normalise_hero_name(h) for h in draft.enemy_picks]
    ally_keys = [normalise_hero_name(h) for h in draft.own_picks]

    counter_score = 0.0
    hero_counters = rules.counters.get(key, {})
    for enemy in enemy_keys:
        counter_score += hero_counters.get(enemy, 0.0)

    synergy_score = 0.0
    hero_synergies = rules.synergies.get(key, {})
    for ally in ally_keys:
        synergy_score += hero_synergies.get(ally, 0.0)

    lane_score = 0.0
    hero_lane = infer_lane_for_role(preferred_role)
    if hero_lane in candidate.lanes:
        hero_lane_counters = rules.lane_counters.get(key, {})
        for enemy in enemy_keys:
            lane_score += hero_lane_counters.get(enemy, 0.0)

    role_score = 0.0
    needed_roles: Dict[RoleName, float] = {
        r: 0.0 for r in ("carry", "mid", "offlane", "soft_support", "hard_support")
    }
    for picked_name in draft.own_picks:
        ally = heroes.get(normalise_hero_name(picked_name))
        if not ally:
            continue
        for r in ally.roles:
            if r in needed_roles:
                needed_roles[r] -= 1.0
    for r in ("carry", "mid", "offlane", "soft_support", "hard_support"):
        if needed_roles[r] >= 0:
            needed_roles[r] = 1.0
    for r in candidate.roles:
        role_score += needed_roles.get(r, 0.0)

    preferred_role_bonus = 0.0
    if candidate.primary_role == preferred_role:
        preferred_role_bonus = 4.0
    elif preferred_role in candidate.roles:
        preferred_role_bonus = 2.0
    else:
        preferred_role_bonus = -1.0

    weights = compute_weights(rank)
    total_score = (
        weights["w_c"] * counter_score
        + weights["w_s"] * synergy_score
        + weights["w_l"] * lane_score
        + weights["w_r"] * role_score
        + weights["w_p"] * preferred_role_bonus
    )

    return HeroScoreBreakdown(
        hero=candidate,
        total_score=total_score,
        counter_score=counter_score,
        synergy_score=synergy_score,
        lane_score=lane_score,
        role_score=role_score,
        preferred_role_bonus=preferred_role_bonus,
    )


def suggest_heroes(
    heroes: Dict[str, Hero],
    rules: RuleData,
    draft: DraftState,
    rank: RankName,
    preferred_role: RoleName,
) -> Dict[str, List[HeroScoreBreakdown]]:
    breakdowns: List[HeroScoreBreakdown] = []
    for hero in heroes.values():
        scored = score_candidate(hero, heroes, rules, draft, rank, preferred_role)
        if scored is not None:
            breakdowns.append(scored)

    # Overall: only heroes with a positive total score, up to 5
    overall_sorted = sorted(breakdowns, key=lambda b: b.total_score, reverse=True)
    top_overall = [b for b in overall_sorted if b.total_score > 0][:5]

    overall_lane_weight = 2.0
    overall_counter_weight = 0.5
    lane_sorted = sorted(
        breakdowns,
        key=lambda b: overall_lane_weight * b.lane_score
        + overall_counter_weight * b.counter_score,
        reverse=True,
    )
    top_lane = lane_sorted[:3]

    overall_synergy_weight = 2.0
    overall_role_weight = 1.5
    synergy_sorted = sorted(
        breakdowns,
        key=lambda b: overall_synergy_weight * b.synergy_score + overall_role_weight * b.role_score + b.preferred_role_bonus,
        reverse=True,
    )
    top_synergy = synergy_sorted[:2]

    return {
        "overall": top_overall,
        "lane": top_lane,
        "synergy": top_synergy,
    }

