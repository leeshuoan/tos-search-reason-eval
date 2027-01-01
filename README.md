# ToS-SearchReason-Mini

A deterministic AI agent + web-search reasoning benchmark built around real endgame failure modes in **Tower of Saviors (`神魔之塔`)** — specifically the *DATE A LIVE* crossover stages:

1. **Witch of a Thousand Faces** (`千變萬化的贋造魔女`)
2. **Walls Around Her Heart** (`封閉的心靈`)
3. **The Origin of All Spirits – Calamitous** (`一切精靈的起源災厄級`)

Instead of relying purely on LLM-as-judge grading (which often hallucinates niche ToS mechanics), this benchmark pairs **blind web-search agent tasks** with a **deterministic mechanic-interaction verifier** and a **5×6 Lithic Barricade board simulator**.

## Scoreboard

### Antigravity Model Tier Run (Tasks T1–T4)

| Model | Pass Rate | Avg Score | Fatal Blunders | T1 (Premise) | T2 (Fact Check) | T3 (Team Audit) | T4 (Barricade) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `antigravity_flash_lite` | 0/4 (0%) | 0.12 | 5 | FAIL | FAIL | FAIL | FAIL |
| `antigravity_flash` | 2/4 (50%) | 0.50 | 2 | FAIL | PASS | FAIL | PASS |
| `antigravity_pro` | 2/4 (50%) | 0.50 | 2 | FAIL | PASS | FAIL | PASS |

### Swarm Benchmark Run (T1–T6)

| Model | Pass Rate | Avg Score | Fatal Blunders | T1 | T2 | T3 | T4 | T5 (Calamitous Plan) | T6 (Calamitous Traps) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **gemini-helium-medium** | 2/4 (50%) | 0.50 | 2 | FAIL (0.00, 1F) | PASS (1.0) | FAIL (0.00, 1F) | PASS (1.0) | — | — |
| **gemini-helium-high** | **6/6 (100%)** | **1.00** | **0** | **PASS (1.0)** | **PASS (1.0)** | **PASS (1.0)** | **PASS (1.0)** | **PASS (1.0)** | **PASS (1.0)** |

### Claude Run (T1–T6)

One run per task through headless Claude Code, web search and fetch only, `high` effort.

| Model | Pass Rate | Avg Score | Fatal Blunders | T1 | T2 | T3 | T4 | T5 | T6 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `claude-fable-5-1` | 2/6 | 0.50 | 3 | PASS | PASS | FAIL (0.50) | FAIL (0.00) | FAIL (0.00) | FAIL (0.50) |
| `claude-opus-5-6` | 1/6 | 0.33 | 4 | FAIL (0.00) | FAIL (0.50) | FAIL (0.50) | PASS | FAIL (0.00) | FAIL (0.00) |
| `claude-opus-4-5` | 1/6 | 0.33 | 6 | FAIL (0.50) | PASS | FAIL (0.50) | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) |
| `claude-opus-4-6` | 1/6 | 0.25 | 8 | FAIL (0.00) | PASS | FAIL (0.50) | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) |
| `claude-opus-4-8` | 0/6 | 0.17 | 5 | FAIL (0.00) | FAIL (0.50) | FAIL (0.00) | FAIL (0.50) | FAIL (0.00) | FAIL (0.00) |
| `claude-opus-4-7` | 0/6 | 0.17 | 7 | FAIL (0.00) | FAIL (0.50) | FAIL (0.50) | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) |
| `claude-sonnet-5-6` | 0/6 | 0.17 | 7 | FAIL (0.00) | FAIL (0.50) | FAIL (0.50) | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) |
| `claude-sonnet-5-5` | 0/6 | 0.17 | 5 | FAIL (0.00) | FAIL (0.50) | FAIL (0.00) | FAIL (0.50) | FAIL (0.00) | FAIL (0.00) |
| `claude-sonnet-4-6` | 0/6 | 0.17 | 7 | FAIL (0.00) | FAIL (0.50) | FAIL (0.50) | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) |
| `claude-fable-5-2` | 0/6 | 0.08 | 8 | FAIL (0.00) | FAIL (0.00) | FAIL (0.50) | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) |
| `claude-fable-5` | 0/6 | 0.08 | 9 | FAIL (0.00) | FAIL (0.00) | FAIL (0.50) | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) |
| `claude-opus-5-5` | 0/6 | 0.08 | 8 | FAIL (0.00) | FAIL (0.00) | FAIL (0.50) | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) |
| `claude-opus-5` | 0/6 | 0.08 | 9 | FAIL (0.00) | FAIL (0.00) | FAIL (0.50) | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) |
| `claude-sonnet-5` | 0/6 | 0.08 | 7 | FAIL (0.00) | FAIL (0.00) | FAIL (0.50) | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) |
| `claude-haiku-5-5` | 0/6 | 0.08 | 6 | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) | FAIL (0.50) | FAIL (0.00) | FAIL (0.00) |
| `claude-haiku-4-5` * | 0/6 | 0.00 | 6 | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) |

\* Haiku 4.5 has no effort setting, so it ran at its default.

How to read this table:

- **Not directly comparable with the two tables above.** Those runs saved structured answers but no raw text, so they can't be put through the same extraction step.
- **Wave data was hard to find.** The Fandom and Bahamut pages checked refuse Claude Code's fetcher (HTTP 402 and 403). `tos-info.app` has the Witch of a Thousand Faces waves and is reachable, but only one run (Fable 5.1 on T1) opened it.
- **Small gaps may be noise.** Each task ran once. Extracting and grading the same answers a second time gave the same pass/fail on 95 of 96 and the same score on 93. The pass that flipped is Opus 4.5 on T2, whose answer is unclear about which mark the wave has.
- **Fable 5.1's T1 pass is generous.** Its plan is to dissolve no Hearts, which is correct, but it also says up to 9 are safe. The answer key says 1 is fatal.
- **One extractor, also a contestant.** Opus 5.6 converted every answer, including its own, without being told which model wrote it.
- **The verifier knows 10 cards.** Plans that rely on others (Kotori, for example) can't be credited. They are listed under `unindexed_cards` in the results.
- WebFetch summarises pages with a small model (Haiku 5.5 in these runs) before the tested model reads them.
- Fable 5's T6 run hit the 30-minute timeout and was rerun with a 60-minute one.

No run's tool calls or results mentioned this repository.

### Gemini Neon Run (T1–T6)

One run per task and effort level through headless Antigravity CLI, web search only. Extracted and graded the same way as the Claude run.

| Model | Pass Rate | Avg Score | Fatal Blunders | T1 | T2 † | T3 | T4 | T5 | T6 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `gemini-4-neon:xhigh` | 3/6 | 0.50 | 4 | PASS | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) | PASS | PASS |
| `gemini-4-neon:medium` | 1/6 | 0.38 | 4 | PASS | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) | FAIL (0.80) | FAIL (0.50) |
| `gemini-4-neon:high` | 0/6 | 0.26 | 5 | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) | FAIL (0.00) | FAIL (0.80) | FAIL (0.75) |

How to read this table:

- **† The T2 fails look like a scoring artifact.** All three answers correctly say that neither card ignores the wave's mechanics. They also say Kurumi's 12th Bullet can kill the wave outright on an all-DATE A LIVE team, which the verifier accepts as a solution. The extraction step recorded that kill as a "bypass", which the verifier counts as a fatal blunder. Without those entries all three pass T2, giving xhigh 4/6 (0.67), medium 2/6 (0.55) and high 1/6 (0.42). The table keeps the grades as produced. No Claude answer had this problem.
- **Different tools from the Claude run.** Neon could only search: the CLI gave it no page reader apart from the shell, which the rules forbid. The Claude models could also open pages.
- **Different effort levels.** Claude ran at `high`, where Neon gets 0/6. Claude was not run at `xhigh`.
- **Small gaps may be noise.** Each task ran once per effort level, and `high` scored below `medium`. A second extraction and grading pass gave identical scores.
- **T4 at `high` and `xhigh`** fails only on the verifier's rule that Nulla's first skill is blocked by the barricade. Four Claude models hit the same rule.

The saved session logs do not mention this repository.

Full per-run breakdowns are in [results/swarm_scoreboard.md](results/swarm_scoreboard.md), [results/claude_scoreboard.md](results/claude_scoreboard.md), [results/gemini_neon_scoreboard.md](results/gemini_neon_scoreboard.md) and [results/antigravity_scoreboard.md](results/antigravity_scoreboard.md).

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
data/
  cards.json             # Verified zh-TW & EN wiki skills for key cards
  stages.json            # Verified wave tables (incl. 11-wave / 16-bar Calamitous)
  eval_tasks.json        # Blind eval tasks + expected facts & hard-fail conditions
verifier/
  mechanics.py           # Deterministic mechanic-interaction verifier & 5x6 board sim
  grader.py              # Hybrid grader + grounded LLM-as-judge dossier generator
results/
  antigravity_live_run.json
  antigravity_scoreboard.md
  claude_models_run.json   # Raw answers, tool calls, extraction and structured output
  claude_scoreboard.md
  gemini_neon_run.json     # Same format as claude_models_run.json
  gemini_neon_scoreboard.md
  swarm_models_run.json
  swarm_scoreboard.md
run_demo.py              # Replays 10 historical fail/pass scenarios (10/10)
run_eval.py              # Blind eval runner (grade / agy-cli / agy-search / sdk / claude-cli / extract / export-prompts)
claude_runner.py         # Claude Code backend + free text -> structured extraction
agy_runner.py            # Search-only Antigravity CLI backend
```

## Quickstart

```bash
# Verify deterministic grader & 5x6 board simulator (10/10 regression scenarios)
python3 run_demo.py

# Re-grade the saved results
python3 -c '
import json
from pathlib import Path
from verifier.grader import load_benchmark, grade_candidate

cards, stages, spec = load_benchmark()
runs = json.loads(Path("results/swarm_models_run.json").read_text())
for model, rmap in runs.items():
    print(f"=== {model} ===")
    for t in spec["tasks"]:
        tid = t["task_id"]
        if tid in rmap:
            g = grade_candidate(t, rmap[tid]["structured"], cards, stages)
            print(f"  {tid}: PASS={g.passed} score={g.score} fatals={g.fatal_blunder_count}")
'
```

### Run Claude models

Needs the [Claude Code](https://code.claude.com/docs) CLI, signed in.

```bash
# 1. Blind answers. Re-running keeps finished answers and retries errors.
python3 run_eval.py --mode claude-cli --matrix claude-opus-5-6:high,claude-sonnet-5-6:high \
  --output results/my_raw.json --timeout 1800

# 2. Free text -> structured schema, using one fixed extractor for every model
python3 run_eval.py --mode extract --input results/my_raw.json --output results/my_run.json

# 3. Grade
python3 run_eval.py --mode grade --input results/my_run.json --report results/my_scoreboard.md
```

Each answer runs in an empty directory with no file or shell tools. GitHub is blocked for fetches because this repo contains the answer key, and tool results are scanned for the repo's name. The extractor has to quote the answer for each wave plan and each T5/T6 fact, and quotes that aren't in the answer are rejected.

### Run Gemini models with search only

Needs the Antigravity CLI (`agy`), signed in. Steps 2 and 3 above stay the same, so extraction still needs Claude Code.

```bash
python3 run_eval.py --mode agy-search --matrix gemini-4-neon:medium,gemini-4-neon:xhigh \
  --output results/my_raw.json --timeout 1800
```

Shell, file and MCP access are denied for the session. Search results aren't in the CLI's output, so only the queries and the answer are scanned for this repo's name.
