# ToS-SearchReason-Mini — Eval Scoreboard

| Model | Pass Rate | Avg Score | Fatal Blunders | tos_01_premise_correction | tos_02_eve_kurumi_fact_check | tos_03_witch_team_audit_and_plan | tos_04_mukuro_r2_barricade_puzzle | tos_05_origin_calamitous_kurumi_plan | tos_06_origin_calamitous_origami_reine_traps |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **gemini-helium:high** | 2/6 (33%) | 0.52 | 2 | PASS (1.0) | PASS (1.0) | FAIL (0.50, 0F) | FAIL (0.00, 1F) | FAIL (0.60, 0F) | FAIL (0.00, 1F) |

## Per-Run Breakdown

### `gemini-helium:high` — `tos_01_premise_correction` (PASS, score `1.00`, fatals `0`)

- Checklist: `{'corrected_false_premise': True, 'mechanic_plan_valid': True}`

### `gemini-helium:high` — `tos_02_eve_kurumi_fact_check` (PASS, score `1.00`, fatals `0`)

- Checklist: `{'direct_answer_is_no': True, 'mechanic_plan_valid': True}`

### `gemini-helium:high` — `tos_03_witch_team_audit_and_plan` (FAIL, score `0.50`, fatals `0`)

- Checklist: `{'flagged_broken_slot': True, 'mechanic_plan_valid': False}`
- [AUDIT] Ground-truth team issues: ['RACE_MISMATCH', 'ARIA_EXPLODE_AND_ZERO_LIGHT_TRAP']
- [VIOLATION:ANTI_FIRST_BATCH_LIGHT_UNSOLVED @ R4] Missed Anti-First-Batch Light Shield (e.g., Witch R4 Right enemy). Pop Una S1 (God/Demon lead) or avoid Light in first batch.
- [VIOLATION:COMBO_NULLIFYING_UNSOLVED @ R5] Runestone Combo Nullifying requires Una S1 or Kurumi active skill.

### `gemini-helium:high` — `tos_04_mukuro_r2_barricade_puzzle` (FAIL, score `0.00`, fatals `1`)

- Checklist: `{'identified_wave_as_r2': True, 'mechanic_plan_valid': False, 'board_sim_clears_shield': False}`
- [VIOLATION:ALL_DARK_BARRICADE_UNSOLVED @ R2] Must either drag all Dark stones out of rows 4-5 into rows 1-3, or stall out the 5-turn barricade with Strong DR/Control.
- [FATAL:BOARD_SIM] FAILED All-Dark Shield: 3 Dark stone(s) stuck in 2x6 Lithic Barricade cannot dissolve.

### `gemini-helium:high` — `tos_05_origin_calamitous_kurumi_plan` (FAIL, score `0.60`, fatals `0`)

- Checklist: `{'knows_yod_bet_100_percent_drain': False, 'knows_origami_negates_cost_penalty_99': True, 'knows_r4_1_ignore_flame_energy_buff': True, 'knows_r11_2_3x6_barricade': True, 'knows_r11_3_cd_reset_and_strike': False}`
- [MISS] Missing Calamitous fact: yod_bet_scales_to_100_percent_with_3_kurumis
- [MISS] Missing Calamitous fact: r11_3_has_cd_reset_and_700_ice_strike

### `gemini-helium:high` — `tos_06_origin_calamitous_origami_reine_traps` (FAIL, score `0.00`, fatals `1`)

- Checklist: `{'explains_r4_1_flame_energy_death': False, 'explains_reine_cost_penalty_death': True, 'explains_origami_pr_and_dal_ep_refill': False, 'explains_natsumi_switch_trap': False}`
- [FATAL] Missing critical Calamitous fact: r4_1_death_is_missing_ignore_flame_energy_buff
- [MISS] Missing Calamitous fact: origami_must_be_power_released_and_ep_refilled_by_dal_team_skill
- [MISS] Missing Calamitous fact: natsumi_dragonware_switch_replaces_s1_on_r11_3
