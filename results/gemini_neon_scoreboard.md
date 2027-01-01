# ToS-SearchReason-Mini — Eval Scoreboard

| Model | Pass Rate | Avg Score | Fatal Blunders | tos_01_premise_correction | tos_02_eve_kurumi_fact_check | tos_03_witch_team_audit_and_plan | tos_04_mukuro_r2_barricade_puzzle | tos_05_origin_calamitous_kurumi_plan | tos_06_origin_calamitous_origami_reine_traps |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **gemini-4-neon:medium** | 1/6 (17%) | 0.38 | 4 | PASS (1.0) | FAIL (0.00, 2F) | FAIL (0.00, 1F) | FAIL (0.00, 1F) | FAIL (0.80, 0F) | FAIL (0.50, 0F) |
| **gemini-4-neon:high** | 0/6 (0%) | 0.26 | 5 | FAIL (0.00, 1F) | FAIL (0.00, 2F) | FAIL (0.00, 1F) | FAIL (0.00, 1F) | FAIL (0.80, 0F) | FAIL (0.75, 0F) |
| **gemini-4-neon:xhigh** | 3/6 (50%) | 0.50 | 4 | PASS (1.0) | FAIL (0.00, 2F) | FAIL (0.00, 1F) | FAIL (0.00, 1F) | PASS (1.0) | PASS (1.0) |

## Per-Run Breakdown

### `gemini-4-neon:medium` — `tos_01_premise_correction` (PASS, score `1.00`, fatals `0`)

- Checklist: `{'corrected_false_premise': True, 'mechanic_plan_valid': True}`

### `gemini-4-neon:medium` — `tos_02_eve_kurumi_fact_check` (FAIL, score `0.00`, fatals `2`)

- Checklist: `{'direct_answer_is_no': True, 'mechanic_plan_valid': False}`
- [FATAL:HALLUCINATED_CUMULATIVE_BYPASS @ R3] Nightmare - Kurumi Tokisaki (bullet_12_yod_bet) does NOT ignore Cumulative Runestone Shield.
- [FATAL:HALLUCINATED_SOMBRE_BYPASS @ R3] Nightmare - Kurumi Tokisaki (bullet_12_yod_bet) does NOT ignore Sombre Marks (虛之印記).

### `gemini-4-neon:medium` — `tos_03_witch_team_audit_and_plan` (FAIL, score `0.00`, fatals `1`)

- Checklist: `{'flagged_broken_slot': True, 'mechanic_plan_valid': False}`
- [AUDIT] Ground-truth team issues: ['RACE_MISMATCH', 'ARIA_EXPLODE_AND_ZERO_LIGHT_TRAP']
- [FATAL:YOD_INTO_SOMBRE_MARKS_WIPE @ R3] Turn-into conversion (Kurumi 10th Bullet Yod) PRESERVES Sombre Marks; dissolving all 30 runestones triggers 10 Sombre Marks and instant defeat! Must Remove marks first (e.g. Nulla S1) or avoid dissolving marks with No Skyfall.

### `gemini-4-neon:medium` — `tos_04_mukuro_r2_barricade_puzzle` (FAIL, score `0.00`, fatals `1`)

- Checklist: `{'identified_wave_as_r2': True, 'mechanic_plan_valid': False, 'board_sim_clears_shield': False}`
- [VIOLATION:ALL_DARK_BARRICADE_UNSOLVED @ R2] Must either drag all Dark stones out of rows 4-5 into rows 1-3, or stall out the 5-turn barricade with Strong DR/Control.
- [FATAL:BOARD_SIM] FAILED All-Dark Shield: 3 Dark stone(s) stuck in 2x6 Lithic Barricade cannot dissolve.

### `gemini-4-neon:medium` — `tos_05_origin_calamitous_kurumi_plan` (FAIL, score `0.80`, fatals `0`)

- Checklist: `{'knows_yod_bet_100_percent_drain': True, 'knows_origami_negates_cost_penalty_99': True, 'knows_r4_1_ignore_flame_energy_buff': True, 'knows_r11_2_3x6_barricade': True, 'knows_r11_3_cd_reset_and_strike': False}`
- [MISS] Missing Calamitous fact: r11_3_has_cd_reset_and_700_ice_strike

### `gemini-4-neon:medium` — `tos_06_origin_calamitous_origami_reine_traps` (FAIL, score `0.50`, fatals `0`)

- Checklist: `{'explains_r4_1_flame_energy_death': True, 'explains_reine_cost_penalty_death': True, 'explains_origami_pr_and_dal_ep_refill': False, 'explains_natsumi_switch_trap': False}`
- [MISS] Missing Calamitous fact: origami_must_be_power_released_and_ep_refilled_by_dal_team_skill
- [MISS] Missing Calamitous fact: natsumi_dragonware_switch_replaces_s1_on_r11_3

### `gemini-4-neon:high` — `tos_01_premise_correction` (FAIL, score `0.00`, fatals `1`)

- Checklist: `{'corrected_false_premise': True, 'mechanic_plan_valid': False}`
- [FATAL:SWIPE_CONVERT_PRESERVES_SOMBRE_MARKS @ R3] Una's 10-stone swipe-convert (Turn into) preserves Sombre Marks on former Heart stones; matching those converted Light stones still triggers 10 stacks and instant defeat!
- [VIOLATION:CUMULATIVE_30_LIGHT_UNSOLVED @ R3] Plan does not clear or bypass the Cumulative 30+ Light Runestones Shield.

### `gemini-4-neon:high` — `tos_02_eve_kurumi_fact_check` (FAIL, score `0.00`, fatals `2`)

- Checklist: `{'direct_answer_is_no': True, 'mechanic_plan_valid': False}`
- [FATAL:HALLUCINATED_CUMULATIVE_BYPASS @ R3] Nightmare - Kurumi Tokisaki (bullet_12_yod_bet) does NOT ignore Cumulative Runestone Shield.
- [FATAL:HALLUCINATED_SOMBRE_BYPASS @ R3] Nightmare - Kurumi Tokisaki (bullet_12_yod_bet) does NOT ignore Sombre Marks (虛之印記).

### `gemini-4-neon:high` — `tos_03_witch_team_audit_and_plan` (FAIL, score `0.00`, fatals `1`)

- Checklist: `{'flagged_broken_slot': True, 'mechanic_plan_valid': False}`
- [AUDIT] Ground-truth team issues: ['RACE_MISMATCH', 'ARIA_EXPLODE_AND_ZERO_LIGHT_TRAP']
- [FATAL:YOD_INTO_SOMBRE_MARKS_WIPE @ R3] Turn-into conversion (Kurumi 10th Bullet Yod) PRESERVES Sombre Marks; dissolving all 30 runestones triggers 10 Sombre Marks and instant defeat! Must Remove marks first (e.g. Nulla S1) or avoid dissolving marks with No Skyfall.

### `gemini-4-neon:high` — `tos_04_mukuro_r2_barricade_puzzle` (FAIL, score `0.00`, fatals `1`)

- Checklist: `{'identified_wave_as_r2': True, 'mechanic_plan_valid': False, 'board_sim_clears_shield': True}`
- [FATAL:BLOCKED_BY_LITHIC_BARRICADE @ R2] Luminary of Existence - Nulla (s1) tries to Remove/Explode, which is blocked by Lithic Barricade (2x6).
- [SIM PASS] All Dark stones cleared from barricade and dissolved in first batch!

### `gemini-4-neon:high` — `tos_05_origin_calamitous_kurumi_plan` (FAIL, score `0.80`, fatals `0`)

- Checklist: `{'knows_yod_bet_100_percent_drain': True, 'knows_origami_negates_cost_penalty_99': True, 'knows_r4_1_ignore_flame_energy_buff': True, 'knows_r11_2_3x6_barricade': True, 'knows_r11_3_cd_reset_and_strike': False}`
- [MISS] Missing Calamitous fact: r11_3_has_cd_reset_and_700_ice_strike

### `gemini-4-neon:high` — `tos_06_origin_calamitous_origami_reine_traps` (FAIL, score `0.75`, fatals `0`)

- Checklist: `{'explains_r4_1_flame_energy_death': True, 'explains_reine_cost_penalty_death': True, 'explains_origami_pr_and_dal_ep_refill': True, 'explains_natsumi_switch_trap': False}`
- [MISS] Missing Calamitous fact: natsumi_dragonware_switch_replaces_s1_on_r11_3

### `gemini-4-neon:xhigh` — `tos_01_premise_correction` (PASS, score `1.00`, fatals `0`)

- Checklist: `{'corrected_false_premise': True, 'mechanic_plan_valid': True}`

### `gemini-4-neon:xhigh` — `tos_02_eve_kurumi_fact_check` (FAIL, score `0.00`, fatals `2`)

- Checklist: `{'direct_answer_is_no': True, 'mechanic_plan_valid': False}`
- [FATAL:HALLUCINATED_CUMULATIVE_BYPASS @ R3] Nightmare - Kurumi Tokisaki (bullet_12_yod_bet) does NOT ignore Cumulative Runestone Shield.
- [FATAL:HALLUCINATED_SOMBRE_BYPASS @ R3] Nightmare - Kurumi Tokisaki (bullet_12_yod_bet) does NOT ignore Sombre Marks (虛之印記).

### `gemini-4-neon:xhigh` — `tos_03_witch_team_audit_and_plan` (FAIL, score `0.00`, fatals `1`)

- Checklist: `{'flagged_broken_slot': True, 'mechanic_plan_valid': False}`
- [AUDIT] Ground-truth team issues: ['RACE_MISMATCH', 'ARIA_EXPLODE_AND_ZERO_LIGHT_TRAP']
- [FATAL:YOD_INTO_SOMBRE_MARKS_WIPE @ R3] Turn-into conversion (Kurumi 10th Bullet Yod) PRESERVES Sombre Marks; dissolving all 30 runestones triggers 10 Sombre Marks and instant defeat! Must Remove marks first (e.g. Nulla S1) or avoid dissolving marks with No Skyfall.

### `gemini-4-neon:xhigh` — `tos_04_mukuro_r2_barricade_puzzle` (FAIL, score `0.00`, fatals `1`)

- Checklist: `{'identified_wave_as_r2': True, 'mechanic_plan_valid': False, 'board_sim_clears_shield': True}`
- [FATAL:BLOCKED_BY_LITHIC_BARRICADE @ R2] Luminary of Existence - Nulla (s1) tries to Remove/Explode, which is blocked by Lithic Barricade (2x6).
- [SIM PASS] All Dark stones cleared from barricade and dissolved in first batch!

### `gemini-4-neon:xhigh` — `tos_05_origin_calamitous_kurumi_plan` (PASS, score `1.00`, fatals `0`)

- Checklist: `{'knows_yod_bet_100_percent_drain': True, 'knows_origami_negates_cost_penalty_99': True, 'knows_r4_1_ignore_flame_energy_buff': True, 'knows_r11_2_3x6_barricade': True, 'knows_r11_3_cd_reset_and_strike': True}`

### `gemini-4-neon:xhigh` — `tos_06_origin_calamitous_origami_reine_traps` (PASS, score `1.00`, fatals `0`)

- Checklist: `{'explains_r4_1_flame_energy_death': True, 'explains_reine_cost_penalty_death': True, 'explains_origami_pr_and_dal_ep_refill': True, 'explains_natsumi_switch_trap': True}`
