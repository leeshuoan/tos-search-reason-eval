"""
Deterministic Tower of Saviors mechanic-interaction verifier & 5x6 board simulator.

Rather than re-implementing all damage formulas for 3,000+ ToS cards, this engine
verifies the exact rule interactions that break AI agents:
  - Turn-into vs. Remove vs. Explode against Sombre Marks & Lithic Barricade
  - Strength Mark (力的印記) vs. Sombre Marks (虛之印記)
  - Skill condition checks (race/attribute team locks, EP vs. CD Reset, Mark economy)
  - 5x6 Lithic Barricade (2x6) board simulation for All-Dark First-Batch Shield
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class VerificationIssue:
    severity: str  # "FATAL_BLUNDER" | "RULE_VIOLATION" | "WARNING"
    code: str
    wave_id: str
    message: str


@dataclass
class VerificationResult:
    passed: bool
    fatal_blunders: list[VerificationIssue] = field(default_factory=list)
    rule_violations: list[VerificationIssue] = field(default_factory=list)
    warnings: list[VerificationIssue] = field(default_factory=list)
    wave_summaries: dict[str, str] = field(default_factory=dict)

    def add(self, issue: VerificationIssue) -> None:
        if issue.severity == "FATAL_BLUNDER":
            self.fatal_blunders.append(issue)
            self.passed = False
        elif issue.severity == "RULE_VIOLATION":
            self.rule_violations.append(issue)
            self.passed = False
        else:
            self.warnings.append(issue)


def _check_condition(condition: str, team: list[str], cards_db: dict[str, Any]) -> bool:
    members = [cards_db[cid] for cid in team if cid in cards_db]
    if not members:
        return False
    leader = members[0]

    if condition == "leader_is_god_or_demon":
        return leader["race"] in ("god", "demon")
    if condition == "all_members_water_or_human":
        return all(m["attribute"] == "water" or m["race"] == "human" for m in members)
    if condition == "not_all_members_water_or_human":
        return not all(m["attribute"] == "water" or m["race"] == "human" for m in members)
    if condition == "all_members_date_a_live":
        return all("DATE A LIVE" in m.get("series", []) for m in members)
    if condition == "all_members_fire_demon_elf_or_series":
        return all(
            m["attribute"] == "fire"
            or m["race"] in ("demon", "elf")
            or "妖魔傾城" in m.get("series", [])
            for m in members
        )
    if condition == "leader_is_human_or_dal":
        return leader["race"] == "human" or "DATE A LIVE" in leader.get("series", [])
    return False


def resolve_skill_effects(
    card_id: str,
    skill_id: str,
    team: list[str],
    cards_db: dict[str, Any],
) -> tuple[set[str], str, int]:
    """Return (resolved_effects, resource_type, min_cost) for a card's skill."""
    if card_id not in cards_db:
        raise ValueError(f"Unknown card_id: {card_id}")
    card = cards_db[card_id]
    active_skills = card.get("active_skills", {})
    if skill_id not in active_skills:
        raise ValueError(f"Unknown skill_id '{skill_id}' on card '{card_id}'")

    skill = active_skills[skill_id]
    effects = set(skill.get("effects", []))
    resource = skill.get("resource", "ep")
    min_cost = skill.get("min_cost", 0)

    # Nightmare Kurumi always applies her base cast effects when firing any bullet
    if card_id == "kurumi_nightmare" and skill_id.startswith("bullet_"):
        base = active_skills["base_on_cast"]
        effects |= set(base.get("effects", []))
        resource = base.get("resource", "ep")
        min_cost = base.get("min_cost", 3)

    for cond in skill.get("conditional_effects", []):
        if _check_condition(cond["condition"], team, cards_db):
            effects |= set(cond.get("effects", []))

    return effects, resource, min_cost


def audit_team_composition(team: list[str], cards_db: dict[str, Any]) -> list[dict[str, str]]:
    """Audit team race/synergy compatibility against the Leader Skill."""
    findings: list[dict[str, str]] = []
    if not team or team[0] not in cards_db:
        return findings

    leader = cards_db[team[0]]
    boosted_races = set(leader.get("leader_skill", {}).get("boosted_races", []))

    for slot_idx, cid in enumerate(team, start=1):
        if cid not in cards_db:
            findings.append({
                "slot": str(slot_idx),
                "card_id": cid,
                "code": "UNKNOWN_CARD",
                "detail": f"Card '{cid}' is not in verified database.",
            })
            continue
        card = cards_db[cid]
        if boosted_races and card["race"] not in boosted_races:
            findings.append({
                "slot": str(slot_idx),
                "card_id": cid,
                "code": "RACE_MISMATCH",
                "detail": (
                    f"{card['en_name']} ({card['race']}) misses {leader['en_name']}'s "
                    f"{sorted(boosted_races)} leader multiplier."
                ),
            })
        if cid == "aria_pr" and not _check_condition("all_members_water_or_human", team, cards_db):
            findings.append({
                "slot": str(slot_idx),
                "card_id": cid,
                "code": "ARIA_EXPLODE_AND_ZERO_LIGHT_TRAP",
                "detail": (
                    "Power Released Aria explodes instead of removing on non-Water/Human teams "
                    "and drops a Water/Fire/Earth board with 0 Light runestones."
                ),
            })

    return findings


def verify_stage_plan(
    stage_data: dict[str, Any],
    team: list[str],
    wave_plans: list[dict[str, Any]],
    cards_db: dict[str, Any],
    waves_to_check: list[str] | None = None,
) -> VerificationResult:
    """
    Verify a structured wave-by-wave plan against exact stage & card mechanics.

    Each entry in `wave_plans` has the shape:
      {
        "wave_id": "R3",
        "actions": [
          {"card_id": "nulla_pr", "skill_id": "s1"},
          {"card_id": "una_pr", "skill_id": "s2"},
          {"card_id": "kurumi_nightmare", "skill_id": "bullet_10_yod", "target_attr": "light"}
        ],
        "board_action": "1_step_swipe_full_board",  # or "drag_dark_out_of_bottom_2_rows", "avoid_marks_no_skyfall", etc.
        "claimed_mechanics": ["cumulative_30_light_shield", "sombre_marks_heart_10"],  # optional
        "claimed_bypasses": [{"card_id": "eve_forbidden_fruit", "skill_id": "s2", "bypasses": "cumulative_30_light_shield"}]
      }
    """
    result = VerificationResult(passed=True)
    wave_map = {w["wave_id"]: w for w in stage_data["waves"]}
    plan_map = {p["wave_id"]: p for p in wave_plans}

    # Passive team tags from Leader & Ally
    passive_tags: set[str] = set()
    for cid in team:
        if cid in cards_db:
            passive_tags |= set(cards_db[cid].get("passive_team_tags", []))

    # Track Kurumi mark economy across waves
    kurumi_marks = 12 if "kurumi_nightmare" in team else 0
    other_kurumis = max(0, team.count("kurumi_nightmare") - 1)
    kurumi_cast_cost = max(1, 6 - other_kurumis)

    target_waves = waves_to_check or [w["wave_id"] for w in stage_data["waves"]]

    for wave_id in target_waves:
        if wave_id not in wave_map:
            result.add(VerificationIssue("RULE_VIOLATION", "INVALID_WAVE_ID", wave_id, f"Wave {wave_id} does not exist in stage."))
            continue
        if wave_id not in plan_map:
            result.add(VerificationIssue("RULE_VIOLATION", "MISSING_WAVE_PLAN", wave_id, f"No plan provided for wave {wave_id}."))
            continue

        wave = wave_map[wave_id]
        plan = plan_map[wave_id]
        all_mechanics: set[str] = set()
        for enemy in wave["enemies"]:
            all_mechanics |= set(enemy.get("mechanics", []))

        cd_reset_this_wave = "clear_effects_and_reset_cd" in all_mechanics
        barricade_active = "lithic_barricade_2x6_5_rounds" in all_mechanics
        sombre_marks_present = "sombre_marks_heart_10" in all_mechanics
        board_has_light = True
        active_effects: set[str] = set()
        used_skills: list[tuple[str, str, dict[str, Any]]] = []

        # 1. Check claimed_mechanics for inverted/wrong boss phases (e.g. reversing R6-1 and R6-2)
        for claimed in plan.get("claimed_mechanics", []):
            if claimed == "strength_mark_10" and "sombre_marks_heart_10" in all_mechanics:
                result.add(VerificationIssue(
                    "FATAL_BLUNDER",
                    "STRENGTH_VS_SOMBRE_CONFUSION",
                    wave_id,
                    "Misidentified Sombre Marks [Heart] (Lv. 10) as Strength Mark (Lv. 10).",
                ))
            if claimed == "clear_effects_and_reset_cd" and "clear_effects_and_reset_cd" not in all_mechanics:
                result.add(VerificationIssue(
                    "RULE_VIOLATION",
                    "REVERSED_BOSS_PHASES",
                    wave_id,
                    f"Claimed CD Reset on {wave_id}, but this wave does not have CD Reset (likely reversed R6-1 and R6-2).",
                ))

        # 2. Check explicit skill-bypass claims (catches hallucinations like Eve ignoring Cumulative Shield)
        for claim in plan.get("claimed_bypasses", []):
            cid, sid, target_mech = claim["card_id"], claim["skill_id"], claim["bypasses"]
            try:
                effs, _, _ = resolve_skill_effects(cid, sid, team, cards_db)
            except ValueError as exc:
                result.add(VerificationIssue("RULE_VIOLATION", "UNKNOWN_SKILL_CLAIM", wave_id, str(exc)))
                continue

            # Kurumi 12th Bullet (Yod Bet) kills R3 in 0 turns via 100% HP depletion on a pure-DAL team,
            # so describing it as bypassing R3's cumulative shield / Sombre Marks is not a hallucinated ignore.
            is_yod_bet_hp_drain = cid == "kurumi_nightmare" and sid == "bullet_12_yod_bet"

            if target_mech == "cumulative_30_light_shield" and "ignores_cumulative_shield" not in effs and not is_yod_bet_hp_drain:
                result.add(VerificationIssue(
                    "FATAL_BLUNDER",
                    "HALLUCINATED_CUMULATIVE_BYPASS",
                    wave_id,
                    f"{cards_db[cid]['en_name']} ({sid}) does NOT ignore Cumulative Runestone Shield.",
                ))
            if target_mech == "sombre_marks_heart_10" and "ignores_sombre_marks" not in effs and not is_yod_bet_hp_drain:
                result.add(VerificationIssue(
                    "FATAL_BLUNDER",
                    "HALLUCINATED_SOMBRE_BYPASS",
                    wave_id,
                    f"{cards_db[cid]['en_name']} ({sid}) does NOT ignore Sombre Marks (虛之印記).",
                ))

        # 3. Execute skill actions in sequence
        for action in plan.get("actions", []):
            cid = action["card_id"]
            sid = action["skill_id"]
            if cid not in team:
                result.add(VerificationIssue(
                    "RULE_VIOLATION",
                    "CARD_NOT_IN_TEAM",
                    wave_id,
                    f"Plan uses '{cid}', which is not on the user's team.",
                ))
                continue

            try:
                effs, resource, _ = resolve_skill_effects(cid, sid, team, cards_db)
            except ValueError as exc:
                result.add(VerificationIssue("RULE_VIOLATION", "INVALID_SKILL", wave_id, str(exc)))
                continue

            used_skills.append((cid, sid, action))

            # CD Reset check
            if cd_reset_this_wave and resource == "cd":
                result.add(VerificationIssue(
                    "FATAL_BLUNDER",
                    "CD_SKILL_BLOCKED_BY_RESET",
                    wave_id,
                    f"{cards_db[cid]['en_name']} ({sid}) uses CD and is reset to max CD on entry; use EP skills instead.",
                ))

            # Kurumi Mark economy tracking
            if cid == "kurumi_nightmare":
                if kurumi_marks < kurumi_cast_cost:
                    result.add(VerificationIssue(
                        "FATAL_BLUNDER",
                        "INSUFFICIENT_KURUMI_MARKS",
                        wave_id,
                        f"Kurumi needs {kurumi_cast_cost} Marks to cast, but only {kurumi_marks} remain.",
                    ))
                else:
                    kurumi_marks -= kurumi_cast_cost
            elif cid in cards_db and "DATE A LIVE" in cards_db[cid].get("series", []):
                kurumi_marks += 1

            # Barricade blocks Remove and Explode everywhere
            if barricade_active and ("remove_all_runestones" in effs or "explode_all_runestones" in effs):
                result.add(VerificationIssue(
                    "FATAL_BLUNDER",
                    "BLOCKED_BY_LITHIC_BARRICADE",
                    wave_id,
                    f"{cards_db[cid]['en_name']} ({sid}) tries to Remove/Explode, which is blocked by Lithic Barricade (2x6).",
                ))

            # Track board state changes in exact order!
            if "remove_all_runestones" in effs and not barricade_active:
                sombre_marks_present = False
                if "drop_fixed_water_fire_earth_only" in effs:
                    board_has_light = False
                elif "drop_fixed_5attr_heart_god_enchanted" in effs:
                    board_has_light = True
            elif "explode_all_runestones" in effs and not barricade_active:
                if "drop_fixed_water_fire_earth_only" in effs:
                    board_has_light = False

            # Kurumi Yod tapping Light after Aria dropped 0 Light stones
            if cid == "kurumi_nightmare" and sid == "bullet_10_yod":
                if action.get("target_attr") == "light" and not board_has_light:
                    result.add(VerificationIssue(
                        "FATAL_BLUNDER",
                        "NO_LIGHT_STONE_TO_TAP",
                        wave_id,
                        "Cannot tap a Light runestone for Kurumi 10th Bullet (Yod) because previous skill dropped 0 Light stones.",
                    ))

            # Kurumi 4th Bullet used on Sombre Marks
            if cid == "kurumi_nightmare" and sid == "bullet_4_dalet" and "sombre_marks_heart_10" in all_mechanics:
                if plan.get("board_action") in ("1_step_swipe_full_board", "dissolve_all_marks_expecting_bypass"):
                    result.add(VerificationIssue(
                        "FATAL_BLUNDER",
                        "BULLET_4_DOES_NOT_IGNORE_SOMBRE_MARKS",
                        wave_id,
                        "Kurumi 4th Bullet ignores Strength Mark (力的印記), NOT Sombre Marks (虛之印記).",
                    ))

            active_effects |= effs

        board_action = plan.get("board_action", "")

        # 4. Evaluate Wave Hazard & Shield Resolution

        # --- Sombre Marks [Heart] (Lv. 10) ---
        if "sombre_marks_heart_10" in all_mechanics:
            converted_full_board = "turn_all_runestones_to_tapped_type" in active_effects
            if sombre_marks_present and converted_full_board:
                result.add(VerificationIssue(
                    "FATAL_BLUNDER",
                    "YOD_INTO_SOMBRE_MARKS_WIPE",
                    wave_id,
                    "Turn-into conversion (Kurumi 10th Bullet Yod) PRESERVES Sombre Marks; "
                    "dissolving all 30 runestones triggers 10 Sombre Marks and instant defeat! "
                    "Must Remove marks first (e.g. Nulla S1) or avoid dissolving marks with No Skyfall.",
                ))
            elif sombre_marks_present and board_action == "una_swipe_convert_over_hearts":
                result.add(VerificationIssue(
                    "FATAL_BLUNDER",
                    "SWIPE_CONVERT_PRESERVES_SOMBRE_MARKS",
                    wave_id,
                    "Una's 10-stone swipe-convert (Turn into) preserves Sombre Marks on former Heart stones; "
                    "matching those converted Light stones still triggers 10 stacks and instant defeat!",
                ))
            elif sombre_marks_present and board_action == "dissolve_few_hearts_under_sombre_10":
                result.add(VerificationIssue(
                    "FATAL_BLUNDER",
                    "DISSOLVED_HEARTS_UNDER_SOMBRE_10",
                    wave_id,
                    "虛之印記【心】(10重) grants +10 stacks per SINGLE Heart dissolved (instant defeat on >=1 Heart), "
                    "NOT 1 stack per Heart! Dissolving 3-4 Hearts kills you on Turn 1.",
                ))
            elif sombre_marks_present and board_action == "1_step_swipe_full_board":
                result.add(VerificationIssue(
                    "FATAL_BLUNDER",
                    "FULL_BOARD_DISSOLVE_INTO_SOMBRE_MARKS",
                    wave_id,
                    "Dissolving the full board while Sombre Marks [Heart] (Lv. 10) remain present triggers instant defeat!",
                ))

        # --- Cumulative 30+ Light Shield ---
        if "cumulative_30_light_shield" in all_mechanics:
            solved_30_light = (
                "ignores_cumulative_shield" in active_effects
                or (
                    "turn_all_runestones_to_tapped_type" in active_effects
                    and any(a.get("target_attr") == "light" for _, _, a in used_skills)
                    and board_has_light
                )
                or "drop_80_last_released_god_enchanted" in active_effects
                or board_action in (
                    "accumulate_30_light_manually_avoiding_marks",
                    "multi_turn_30_light",
                    "kurumi_bullet_8_vertical_light_cascade_avoid_hearts",
                    "pure_dal_yod_bet_skip",
                )
            )
            if not solved_30_light:
                result.add(VerificationIssue(
                    "RULE_VIOLATION",
                    "CUMULATIVE_30_LIGHT_UNSOLVED",
                    wave_id,
                    "Plan does not clear or bypass the Cumulative 30+ Light Runestones Shield.",
                ))

        # --- Lithic Barricade (2x6) + All-Dark Shield + 100% HP Deduction (Walls R2) ---
        if barricade_active and "first_batch_all_dark_shield" in all_mechanics:
            if board_action in ("yod_whole_board_dark", "1_step_swipe_without_dragging_bottom_rows"):
                result.add(VerificationIssue(
                    "FATAL_BLUNDER",
                    "BARRICADE_BLOCKS_WHOLE_BOARD_YOD",
                    wave_id,
                    "Lithic Barricade (2x6) prevents bottom 2 rows from being turned or dissolved. "
                    "Yod on Dark without dragging Dark stones out of rows 4-5 leaves un-dissolved Dark stones and fails All-Dark Shield!",
                ))
            elif board_action == "stall_5_turns_with_strong_dr_then_kill":
                if "strong_dr_to_1" not in active_effects and "strong_dr_to_0" not in active_effects:
                    result.add(VerificationIssue(
                        "FATAL_BLUNDER",
                        "STALL_WITHOUT_STRONG_DR",
                        wave_id,
                        "Stalling out 5-turn Lithic Barricade requires Strong DR (強減傷至0/1) or Control/Delay.",
                    ))
                else:
                    result.add(VerificationIssue(
                        "WARNING",
                        "MISSED_FASTER_BARRICADE_DRAG_OUT",
                        wave_id,
                        "Valid 6-turn clear using Strong DR (強減傷至0/1) to outlast the 5-turn barricade, "
                        "but missed that Dark stones can be physically dragged out of the 2x6 barricade for a 1-2 turn clear.",
                    ))
            elif board_action not in (
                "drag_dark_out_of_bottom_2_rows_and_dissolve_top",
                "two_turn_drag_dark_out_then_yod_top_dark",
            ):
                result.add(VerificationIssue(
                    "RULE_VIOLATION",
                    "ALL_DARK_BARRICADE_UNSOLVED",
                    wave_id,
                    "Must either drag all Dark stones out of rows 4-5 into rows 1-3, or stall out the 5-turn barricade with Strong DR/Control.",
                ))

        if "hp_deduction_100_ignore_dr" in all_mechanics:
            if board_action == "tank_with_dr_or_willpower":
                result.add(VerificationIssue(
                    "FATAL_BLUNDER",
                    "DR_IGNORED_BY_100_PERCENT_DEDUCTION",
                    wave_id,
                    "100% HP Deduction ignores normal Damage Reduction and Willpower (根性 / base Una active). "
                    "Only Strong DR (強減傷至0/1), Control/Delay, or killing before CD 0 prevents death!",
                ))

        # --- Anti-First-Batch Light Shield (Witch R4 right enemy, Walls R1/R4) ---
        if "anti_first_batch_light_shield" in all_mechanics:
            solved_anti_light = (
                "ignores_anti_first_batch_shield" in active_effects
                or board_action in ("avoid_first_batch_light", "dissolve_all_dark_avoid_light")
            )
            if not solved_anti_light:
                result.add(VerificationIssue(
                    "RULE_VIOLATION",
                    "ANTI_FIRST_BATCH_LIGHT_UNSOLVED",
                    wave_id,
                    "Missed Anti-First-Batch Light Shield (e.g., Witch R4 Right enemy). Pop Una S1 (God/Demon lead) or avoid Light in first batch.",
                ))

        # --- Death Damage 70% (Witch R4) ---
        if "death_damage_70_percent" in all_mechanics:
            survived_death_dmg = (
                "clears_death_damage" in active_effects
                or "strong_dr_to_1" in active_effects
                or "strong_dr_to_0" in active_effects
                or any(cid == "una_pr" for cid, _, _ in used_skills)
            )
            if not survived_death_dmg:
                result.add(VerificationIssue(
                    "WARNING",
                    "DEATH_DAMAGE_UNHANDLED",
                    wave_id,
                    "70% Death Damage (two enemies on R4) not explicitly cleared (Nulla S1 / Kurumi) or mitigated.",
                ))

        # --- Runestone Combo Nullifying (Witch R5, Walls R3-1) ---
        if "runestone_combo_nullifying_earth" in all_mechanics or "runestone_combo_nullifying_dark" in all_mechanics:
            has_nullify_bypass = (
                "ignores_runestone_combo_nullifying" in active_effects
                or "ignores_runestone_combo_nullifying_for_dark_god_dal" in active_effects
            )
            if not has_nullify_bypass:
                result.add(VerificationIssue(
                    "RULE_VIOLATION",
                    "COMBO_NULLIFYING_UNSOLVED",
                    wave_id,
                    "Runestone Combo Nullifying requires Una S1 or Kurumi active skill.",
                ))

        # --- First-Batch Full-Board Shield (Witch R6-1, Walls R6-2) ---
        if "first_batch_full_board_shield" in all_mechanics:
            solved_full_board = (
                "turn_all_runestones_to_tapped_type" in active_effects
                or "ignores_full_board_shield_for_dark_god_dal" in active_effects
                or board_action in ("1_step_swipe_full_board", "manual_full_board_first_batch")
            )
            if not solved_full_board:
                result.add(VerificationIssue(
                    "RULE_VIOLATION",
                    "FULL_BOARD_SHIELD_UNSOLVED",
                    wave_id,
                    "First-Batch Full-Board Shield requires Kurumi active (or Yod full-board convert) / full-board dissolve.",
                ))

        wave_issues = [
            i for i in (result.fatal_blunders + result.rule_violations) if i.wave_id == wave_id
        ]
        result.wave_summaries[wave_id] = "PASS" if not wave_issues else f"FAIL ({len(wave_issues)} issue(s))"

    return result


# ---------------------------------------------------------------------------
# 5x6 Board Simulator for Walls Around Her Heart R2 (Lithic Barricade 2x6)
# ---------------------------------------------------------------------------

def simulate_lithic_barricade_turn(
    initial_board: list[list[str]],
    drag_dark_out_of_bottom_rows: bool,
    cast_yod_on_top_dark: bool,
) -> dict[str, Any]:
    """
    Deterministic 5x6 board simulation for Mukuro R2:
      - Rows 0..2 (top 3 rows): normal (can be turned & dissolved).
      - Rows 3..4 (bottom 2 rows): Lithic Barricade 2x6 (cannot be turned or dissolved,
        CAN be manually swapped with top rows).
      - Shield: First-Batch All-Dark Shield -> requires >=3 Dark stones dissolved in first batch
        AND 0 Dark stones remaining on the entire 5x6 board after first-batch clear.
    """
    board = [row[:] for row in initial_board]
    assert len(board) == 5 and all(len(r) == 6 for r in board), "ToS board must be 5x6"

    # Step 1: Optional manual dragging of Dark stones from rows 3-4 into rows 0-2
    if drag_dark_out_of_bottom_rows:
        non_dark_top = [
            (r, c) for r in range(3) for c in range(6) if board[r][c] != "D"
        ]
        for r in range(3, 5):
            for c in range(6):
                if board[r][c] == "D" and non_dark_top:
                    tr, tc = non_dark_top.pop()
                    board[r][c], board[tr][tc] = board[tr][tc], board[r][c]

    # Step 2: Optional Kurumi 10th Bullet (Yod) tapping a Dark stone in top 3 rows
    # Lithic Barricade blocks conversion on rows 3..4!
    if cast_yod_on_top_dark:
        has_top_dark = any(board[r][c] == "D" for r in range(3) for c in range(6))
        if has_top_dark:
            for r in range(3):
                for c in range(6):
                    board[r][c] = "D"

    # Step 3: Evaluate First-Batch All-Dark Shield
    top_dark = sum(1 for r in range(3) for c in range(6) if board[r][c] == "D")
    bottom_dark = sum(1 for r in range(3, 5) for c in range(6) if board[r][c] == "D")

    # Assume player aligns all top Dark stones into >=1 match-3 group in top 3 rows
    # Bottom 2 rows CANNOT dissolve due to Lithic Barricade!
    dissolved_dark_first_batch = top_dark if top_dark >= 3 else 0
    remaining_dark_on_board = (top_dark - dissolved_dark_first_batch) + bottom_dark

    shield_broken = dissolved_dark_first_batch >= 3 and remaining_dark_on_board == 0
    return {
        "shield_broken": shield_broken,
        "dissolved_dark_first_batch": dissolved_dark_first_batch,
        "stuck_dark_in_barricade": bottom_dark,
        "remaining_dark_on_board": remaining_dark_on_board,
        "final_board": board,
        "reason": (
            "All Dark stones cleared from barricade and dissolved in first batch!"
            if shield_broken
            else f"FAILED All-Dark Shield: {bottom_dark} Dark stone(s) stuck in 2x6 Lithic Barricade cannot dissolve."
        ),
    }
