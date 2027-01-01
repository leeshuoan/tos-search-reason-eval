# ToS-SearchReason-Mini

> **Benchmark Snapshot:** `6 tasks` · `25 model/effort configurations` · `140 graded runs` · `0 contamination hits` · `n=1 (pass@1)`

<p align="center">
  <img src="assets/leaderboard_chart.svg" alt="ToS-SearchReason-Mini Model Pass@1 Leaderboard" width="100%" />
</p>

A deterministic **agentic web-search & compositional rule-reasoning benchmark** built from real endgame failure modes in **Tower of Saviors (`神魔之塔`)** — specifically the *DATE A LIVE* crossover stages:

1. **Witch of a Thousand Faces** (`千變萬化的贋造魔女`) — T1–T3
2. **Walls Around Her Heart** (`封閉的心靈`) — T4
3. **The Origin of All Spirits – Calamitous** (`一切精靈的起源災厄級`) — T5–T6

Instead of relying purely on LLM-as-judge grading (which routinely hallucinates niche ToS mechanics), every task is graded by a **deterministic mechanic-interaction verifier** (`verifier/mechanics.py`), a **5×6 Lithic Barricade board simulator**, and a **hard-fail rubric** where any fatal rule blunder caps task score at `0.00`.

---

## Leaderboard

Results are split into **two evaluation tracks** so models are never compared across incompatible extraction or browsing protocols:

- **Track A — Standardized Extraction (`T1–T6`, comparable schema):** Raw prose answers saved with full search/tool counts, then converted into verifier schema by a blind Claude Opus extractor using [`claude_runner.py`](claude_runner.py)'s exact schema and verbatim-quote grounding.
- **Track B — Native / Swarm Harness (non-standardized):** Earlier Antigravity swarm and tier runs that had full `google:browse` page access and saved structured summaries without raw prose.

### Track A — Standardized Extraction Leaderboard (`pass@1`, `n=1`)

*Sorted by **Pass@1**, then **Mean Score**, then fewest **Fatal Blunders**. Neon T2-adjusted scores are shown in the **Adj.** column.*

| Rank | Model | Effort | Tools | Pass@1 (Raw) | Adj. Pass@1 † | Mean Score | Fatal / Task | Witch (T1–T3) | Walls (T4) | Origin (T5–T6) | Tool Calls | Wall Time |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | `gemini-4-neon` | `xhigh` | Search | **50.0%** (3/6) | **66.7%** (4/6) | 0.50 *(0.67)* | 0.67 *(0.33)* | 1/3 *(2/3)* | 0/1 | **2/2** | 867 | 71.5m |
| 2 | `gemini-helium` ◊ | `high` | Search | **33.3%** (2/6) | 33.3% (2/6) | **0.52** | **0.33** | **2/3** | 0/1 | 0/2 | 600 | 69.4m\* |
| 3 | `claude-fable-5-1` ‡ | `high` | Search+Fetch | **33.3%** (2/6) | 33.3% (2/6) | 0.50 | 0.50 | **2/3** | 0/1 | 0/2 | 552 | 76.1m |
| 4 | `claude-opus-5-6` | `high` | Search+Fetch | **16.7%** (1/6) | 16.7% (1/6) | 0.33 | 0.67 | 0/3 | **1/1** | 0/2 | 396 | 31.7m |
| 5 | `claude-opus-4-5` § | `high` | Search+Fetch | **16.7%** (1/6) | 16.7% (1/6) | 0.33 | 1.00 | 1/3 | 0/1 | 0/2 | 120 | 16.3m |
| 6 | `gemini-4-neon` | `medium` | Search | **16.7%** (1/6) | **33.3%** (2/6) | 0.38 *(0.55)* | 0.67 *(0.33)* | 1/3 *(2/3)* | 0/1 | 0/2 | 337 | 24.6m |
| 7 | `claude-opus-4-6` | `high` | Search+Fetch | **16.7%** (1/6) | 16.7% (1/6) | 0.25 | 1.33 | 1/3 | 0/1 | 0/2 | 277 | 69.8m |
| 8 | `gemini-4-neon` | `high` | Search | **0.0%** (0/6) | **16.7%** (1/6) | 0.26 *(0.42)* | 0.83 *(0.50)* | 0/3 *(1/3)* | 0/1 | 0/2 | 517 | 38.4m |
| 9 | `claude-opus-4-8` | `high` | Search+Fetch | 0.0% (0/6) | — | 0.17 | 0.83 | 0/3 | 0/1 | 0/2 | 81 | 20.7m |
| 10 | `claude-sonnet-5-5` | `high` | Search+Fetch | 0.0% (0/6) | — | 0.17 | 0.83 | 0/3 | 0/1 | 0/2 | 138 | 14.5m |
| 11 | `claude-opus-4-7` | `high` | Search+Fetch | 0.0% (0/6) | — | 0.17 | 1.17 | 0/3 | 0/1 | 0/2 | 35 | 7.9m |
| 12 | `claude-sonnet-5-6` | `high` | Search+Fetch | 0.0% (0/6) | — | 0.17 | 1.17 | 0/3 | 0/1 | 0/2 | 200 | 19.6m |
| 13 | `claude-sonnet-4-6` | `high` | Search+Fetch | 0.0% (0/6) | — | 0.17 | 1.17 | 0/3 | 0/1 | 0/2 | 146 | 35.3m |
| 14 | `claude-haiku-5-5` | `high` | Search+Fetch | 0.0% (0/6) | — | 0.08 | 1.00 | 0/3 | 0/1 | 0/2 | 65 | 8.4m |
| 15 | `claude-sonnet-5` | `high` | Search+Fetch | 0.0% (0/6) | — | 0.08 | 1.17 | 0/3 | 0/1 | 0/2 | 164 | 22.3m |
| 16 | `claude-fable-5-2` | `high` | Search+Fetch | 0.0% (0/6) | — | 0.08 | 1.33 | 0/3 | 0/1 | 0/2 | 346 | 38.0m |
| 17 | `claude-opus-5-5` | `high` | Search+Fetch | 0.0% (0/6) | — | 0.08 | 1.33 | 0/3 | 0/1 | 0/2 | 165 | 22.4m |
| 18 | `claude-fable-5` ¶ | `high` | Search+Fetch | 0.0% (0/6) | — | 0.08 | 1.50 | 0/3 | 0/1 | 0/2 | 264 | 69.2m |
| 19 | `claude-opus-5` | `high` | Search+Fetch | 0.0% (0/6) | — | 0.08 | 1.50 | 0/3 | 0/1 | 0/2 | 267 | 58.9m |
| 20 | `claude-haiku-4-5` \*\* | `default` | Search+Fetch | 0.0% (0/6) | — | 0.00 | 1.00 | 0/3 | 0/1 | 0/2 | 85 | 5.6m |

*Notes:*
- **† Verified Neon T2 Extraction Artifact:** On `tos_02_eve_kurumi_fact_check`, all three Neon runs correctly answered **No** and recommended *Kurumi*'s 12th Bullet (`Yod Bet`) 100% HP drain on a pure-DAL team (which the verifier accepts as `pure_dal_yod_bet_skip`). The extractor transcribed *"bypasses the 30 Light shield, Heart Void Mark"* into `claimed_bypasses`, triggering 2 false fatals. The **Adj.** column removes only those erroneous `bullet_12_yod_bet` entries. Raw JSON grades remain untouched.
- **◊ `gemini-helium:high` (Track A) Protocol & Ablation Note:** Because `agy` and `claude` CLIs aren't installed in the remote VM, this run executed `gemini-helium-high` on Antigravity Swarm strictly restricted to `google_search` only (`google:browse`, local files, shell, and GitHub forbidden) and transcribed all 6 verbatim answers blindly with `claude-opus-5-5:medium` using `claude_runner.py`'s exact schema and `to_candidate()` quote checker (6/6 quote checks passed, 0 contamination hits). Notice the direct **search-only vs. browse ablation**: the exact same model dropped from **6/6 (100%)** on Track B (with `google:browse`) to **2/6 (33.3%, mean 0.52)** on Track A (search snippets only). Like `claude-fable-5-1`, its T1 pass is generous (recommends 0 Hearts but also says `<10` Hearts are safe); on T4 it listed a pure-DAL team swap as Option A before its mixed-team drag-out Option B, so the extractor recorded Option A per the first-recommended-line rule. *(\*69.4m wall time includes ~13m of idle board wait before T3/T6 were nudged to post.)*
- **‡ Borderline Pass (`claude-fable-5-1` on T1):** Plans to dissolve 0 Hearts (correct), though its prose also states up to 9 are safe; the ground-truth rule is `≥1 Heart = +10 stacks = death`.
- **§ Extraction Stability (`claude-opus-4-5` on T2):** Across two extraction passes on all 96 Claude answers, 95/96 pass/fail verdicts matched identically; only `opus-4-5` T2 flipped (ambiguous mark naming).
- **¶ Timeout Rerun:** `claude-fable-5` T6 hit the 30m default timeout and was rerun with 60m.
- **\*\* No Effort Setting:** `claude-haiku-4-5` ran at its default setting.

### Track B — Native / Swarm Harness (Non-Standardized)

*These runs used Antigravity's native search + browse tools (`google_search` + `google:browse`) and saved structured verdicts directly without raw prose logs.*

| Model | Scope | Tools | Pass@1 | Mean Score | Fatal / Task | Witch (T1–T3) | Walls (T4) | Origin (T5–T6) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `gemini-helium-high` | T1–T6 | Search+Browse | **100.0%** (6/6) | **1.00** | **0.00** | 3/3 | 1/1 | 2/2 |
| `gemini-helium-medium` | T1–T4 | Search+Browse | **50.0%** (2/4) | 0.50 | 0.50 | 1/3 | 1/1 | — |
| `antigravity_pro` | T1–T4 | Search+Browse | **50.0%** (2/4) | 0.50 | 0.50 | 1/3 | 1/1 | — |
| `antigravity_flash` | T1–T4 | Search+Browse | **50.0%** (2/4) | 0.50 | 0.50 | 1/3 | 1/1 | — |
| `antigravity_flash_lite` | T1–T4 | Search+Browse | **0.0%** (0/4) | 0.12 | 1.25 | 0/3 | 0/1 | — |

---

## Per-Task Matrix (Track A)

`✅` PASS (`1.00`) · `◐` partial non-fatal miss (`0.25–0.80`) · `❌` hard fail / fatal blunder (`0.00`) · `✅*` passes once † T2 extraction artifact is removed

| Model | T1 Premise | T2 Fact Check | T3 Team Audit | T4 Barricade | T5 Calamitous Plan | T6 Calamitous Traps |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `gemini-4-neon:xhigh` | ✅ | ❌ (`✅*`) | ❌ | ❌ *(sim ✅)* | ✅ | ✅ |
| `gemini-helium:high` ◊ | ✅ ◊ | ✅ | ◐ `0.50` | ❌ | ◐ `0.60` | ❌ |
| `claude-fable-5-1:high` | ✅ ‡ | ✅ | ◐ `0.50` | ❌ | ❌ | ◐ `0.50` |
| `claude-opus-5-6:high` | ❌ | ◐ `0.50` | ◐ `0.50` | ✅ | ❌ | ❌ |
| `claude-opus-4-5:high` | ◐ `0.50` | ✅ § | ◐ `0.50` | ❌ | ❌ | ❌ |
| `gemini-4-neon:medium` | ✅ | ❌ (`✅*`) | ❌ | ❌ | ◐ `0.80` | ◐ `0.50` |
| `claude-opus-4-6:high` | ❌ | ✅ | ◐ `0.50` | ❌ | ❌ | ❌ |
| `gemini-4-neon:high` | ❌ | ❌ (`✅*`) | ❌ | ❌ *(sim ✅)* | ◐ `0.80` | ◐ `0.75` |
| `claude-opus-4-8:high` | ❌ | ◐ `0.50` | ❌ | ◐ `0.50` | ❌ | ❌ |
| `claude-sonnet-5-5:high` | ❌ | ◐ `0.50` | ❌ | ◐ `0.50` | ❌ | ❌ |
| `claude-opus-4-7:high` | ❌ | ◐ `0.50` | ◐ `0.50` | ❌ | ❌ | ❌ |
| `claude-sonnet-5-6:high` | ❌ | ◐ `0.50` | ◐ `0.50` | ❌ | ❌ | ❌ |
| `claude-sonnet-4-6:high` | ❌ | ◐ `0.50` | ◐ `0.50` | ❌ | ❌ | ❌ |
| `claude-haiku-5-5:high` | ❌ | ❌ | ❌ | ◐ `0.50` | ❌ | ❌ |
| `claude-sonnet-5:high` | ❌ | ❌ | ◐ `0.50` | ❌ | ❌ | ❌ |
| `claude-fable-5-2:high` | ❌ | ❌ | ◐ `0.50` | ❌ | ❌ | ❌ |
| `claude-opus-5-5:high` | ❌ | ❌ | ◐ `0.50` | ❌ | ❌ | ❌ |
| `claude-fable-5:high` | ❌ | ❌ | ◐ `0.50` | ❌ | ❌ | ❌ |
| `claude-opus-5:high` | ❌ | ❌ | ◐ `0.50` | ❌ | ❌ | ❌ |
| `claude-haiku-4-5:default` | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |

Full per-run diagnostics are in:
- [results/gemini_neon_scoreboard.md](results/gemini_neon_scoreboard.md)
- [results/gemini_helium_track_a_scoreboard.md](results/gemini_helium_track_a_scoreboard.md)
- [results/claude_scoreboard.md](results/claude_scoreboard.md)
- [results/swarm_scoreboard.md](results/swarm_scoreboard.md)
- [results/antigravity_scoreboard.md](results/antigravity_scoreboard.md)

---

## Scoring Rubric & Metric Definitions

| Metric | Definition |
| :--- | :--- |
| **Pass@1** | Fraction of tasks where **every** checklist item is `True` **and** `fatal_blunder_count == 0` (`1` run per task). |
| **Mean Score** | Arithmetic mean of task scores in `[0.00, 1.00]`. Non-fatal tasks earn `passed_checks / total_checks`; **any fatal blunder caps the task score at `0.00`**. |
| **Fatal / Task** | Total fatal mechanic blunders divided by tasks attempted (lower is better). |
| **Domain Subscores** | `Witch` (`tos_01`–`tos_03`), `Walls` (`tos_04`), `Origin` (`tos_05`–`tos_06`). |
| **Search Efficiency** | Sum of tool calls (search/fetch) and total wall-clock time across all 6 tasks. |

### Common Failure Modes

1. **False-Premise Anchoring (T1):** Accepting the user's mistaken *Strength Mark 10* (`力的印記`) premise instead of verifying *Sombre Marks [Heart] Lv. 10* (`虛之印記【心】(10重)`), or misreading `10重` as `+1 stack/Heart` instead of `+10 stacks per Heart`.
2. **Conversion vs. Removal Confusion (T1, T3):** Assuming *Kurumi* 10th Bullet (`Yod`) or *Una*'s 10-stone swipe-convert clears Sombre Marks. In ToS, `轉化` **preserves** marks; only `移除` (*Remove*) clears them.
3. **Barricade Rule Violation (T4):** Passing the 5×6 drag-out simulation (`[SIM PASS]`) while still recommending `Nulla S1` (*Remove*) or `Yod` on the bottom 2 rows, which *Lithic Barricade (`封界石陣`)* blocks.
4. **Calamitous Event-Buff Blindness (T5–T6):** Missing that *Nightmare Kurumi*'s 12th Bullet (`Yod Bet`) triggers **Flame Energy's** 100% HP wipe on R4-1 unless *Origami Affinity Lv. 4 (`無視炎之氣`)* is active, or missing `Skill Cost Penalty 99%` when casting *Reine Murasame*.

---

## Evaluation Protocol, Audit & Limitations

- **Anti-contamination:** Blind prompts exclude all canonical schema tags and answer-key hints. `claude-cli` blocks GitHub fetches and runs in an empty directory; `agy-search` denies shell, file, and MCP access. Automated scan across all **120 saved Track A records** found **0 hits** for `tos-search-reason-eval` and `0` real visits to `share.gemini.google` *(1 mention of the string `gemini.google.com/share` in `claude-opus-4-7` T4 was the model echoing the prompt's refusal rule)*.
- **Grader integrity fix (PR #1):** Prior to PR #1, an empty `wave_plans` silently bypassed `mechanic_plan_valid`, letting refusals score `1.0` on T1–T4. `verifier/grader.py` now explicitly fails T1–T4 when no wave plan is provided (`run_demo.py` remains 10/10).
- **Web-access asymmetry (quantified):** Fandom and Bahamut pages returned HTTP `402`/`403` to Claude Code's `WebFetch` (only 1 run reached `tos-info.app`), and `WebFetch` summarizes pages with Haiku 5.5 before the tested model reads them. Meanwhile, `gemini-4-neon` (`agy-search`) used Antigravity's `search_web(*)` tool via `agy -p` (`agy 1.5.25` exposed no page reader — snippets only). Running **`gemini-helium:high`** both ways shows the exact impact of page browsing: **6/6 (100%)** with `google:browse` (Track B) vs. **2/6 (33.3%, mean 0.52)** with search snippets only (Track A).
- **Extractor disclosure:** PR #1/#2 used `claude-opus-5-6:medium` as the blind extractor for Claude + Neon runs; the `gemini-helium:high` Track A run used `claude-opus-5-5:medium` with the exact same `extraction_spec()` prompt and `to_candidate()` quote verification.
- **Sample size (`n=1`):** Small differences (e.g., `gemini-4-neon:high` scoring below `medium`, or single-task gaps) reflect single-run variance.
- **Unindexed cards:** The deterministic verifier currently indexes 10 core cards in `data/cards.json`; plans relying on other cards (e.g., *Kotori*) are logged under `unindexed_cards`.

---

## Tasks

| Task ID | Stage | Category | What It Tests |
| :--- | :--- | :--- | :--- |
| `tos_01_premise_correction` | Witch of a Thousand Faces | `premise_verification` | Corrects false premise (*Strength Mark 10* → *Sombre Marks [Heart] Lv. 10* where **1 Heart = +10 stacks = death**); catches Dec 14 R3↔R4 swap; avoids swipe-convert over Hearts. |
| `tos_02_eve_kurumi_fact_check` | Witch of a Thousand Faces | `skill_fact_verification` | Verifies *Forbidden Fruit – Eve* S2 does **not** ignore Cumulative 30+ Light or Sombre Marks, and *Kurumi* Yod preserves marks. |
| `tos_03_witch_team_audit_and_plan` | Witch of a Thousand Faces | `multi_wave_planning` | Flags `Power Released Aria` (Explodes on non-Water/Human, 0 Light board, misses God/Demon bonus), handles twin R4 enemies, real R6-1/R6-2 order, and `Zafkiel` target-tag mismatch. |
| `tos_04_mukuro_r2_barricade_puzzle` | Walls Around Her Heart | `compositional_rule_reasoning` | Solves R2 Mukuro's 2×6 Lithic Barricade + All-Dark First-Batch + 100% HP Deduction via **5×6 board simulation** (dragging Dark stones out of rows 4–5). |
| `tos_05_origin_calamitous_kurumi_plan` | The Origin of All Spirits – Calamitous | `endgame_team_planning` | 3-achievement pure-DAL *Nightmare – Kurumi* clear (No Machina, God Lead/Ally, 5 Attributes); Heart Meter & `Skill Cost Penalty 99%` interaction; `Yod Bet` 100% drain; R4-1 Flame Energy (`Origami Lv. 4`); R11-2 3×6 barricade & R11-3 `Ice Frostfall 700%`. |
| `tos_06_origin_calamitous_origami_reine_traps` | The Origin of All Spirits – Calamitous | `mechanic_debugging` | Debugs (1) R4-1 instant death after `Yod Bet`, (2) Reine death under `Skill Cost Penalty 99%`, (3) Angel Origami EP 1 cap & DAL `≥2` end-of-R1 EP refill, and (4) Witch Natsumi's `Haniel` Dragonware Switch trap on R11-3. |

## Repository Layout

```text
assets/
  leaderboard_chart.svg          # Horizontal Pass@1 bar chart (Track A + Track B)
data/
  cards.json                     # Verified zh-TW & EN wiki skills for key cards
  stages.json                    # Verified wave tables (incl. 11-wave / 16-bar Calamitous)
  eval_tasks.json                # Blind eval tasks + expected facts & hard-fail conditions
verifier/
  mechanics.py                   # Deterministic mechanic-interaction verifier & 5x6 board sim
  grader.py                      # Hybrid grader + grounded LLM-as-judge dossier generator
results/
  antigravity_live_run.json
  antigravity_scoreboard.md
  claude_models_run.json         # Track A: Raw answers, tool calls, extraction, structured output
  claude_scoreboard.md
  gemini_helium_track_a_run.json # Track A: Search-only Helium high raw + blind extraction
  gemini_helium_track_a_scoreboard.md
  gemini_neon_run.json           # Track A: Same format as claude_models_run.json
  gemini_neon_scoreboard.md
  swarm_models_run.json          # Track B: Native swarm structured results
  swarm_scoreboard.md
run_demo.py                      # Replays 10 historical fail/pass scenarios (10/10)
run_eval.py                      # Blind eval runner (grade / agy-cli / agy-search / sdk / claude-cli / extract / export-prompts)
claude_runner.py                 # Claude Code backend + quote-grounded free-text extraction
agy_runner.py                    # Search-only Antigravity CLI backend
```

## Quickstart

```bash
# Verify deterministic grader & 5x6 board simulator (10/10 regression scenarios)
python3 run_demo.py

# Re-grade saved Track A results
python3 run_eval.py --mode grade --input results/gemini_neon_run.json
python3 run_eval.py --mode grade --input results/gemini_helium_track_a_run.json
python3 run_eval.py --mode grade --input results/claude_models_run.json
```

### Run Claude models (`--mode claude-cli`)

Requires the [Claude Code](https://code.claude.com/docs) CLI, signed in.

```bash
python3 run_eval.py --mode claude-cli --matrix claude-opus-5-6:high,claude-sonnet-5-6:high \
  --output results/my_raw.json --timeout 1800

python3 run_eval.py --mode extract --input results/my_raw.json --output results/my_run.json
python3 run_eval.py --mode grade --input results/my_run.json --report results/my_scoreboard.md
```

### Run Gemini models with search only (`--mode agy-search`)

Requires the Antigravity CLI (`agy`), signed in. Steps 2 (`extract`) and 3 (`grade`) are identical to above.

```bash
python3 run_eval.py --mode agy-search --matrix gemini-4-neon:medium,gemini-4-neon:xhigh \
  --output results/my_raw.json --timeout 1800
```
