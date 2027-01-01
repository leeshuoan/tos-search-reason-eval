"""
ToS-SearchReason-Mini — Live Eval Runner & Scoreboard Reporter.

Default model matrix:
  - gemini-4-neon:medium
  - gemini-4-neon:high
  - gemini-4-neon:xhigh
  - gemini-helium:high
  (Pass --matrix to customize, e.g. add gemini-helium:xhigh or gemini-4-carbon:high)

Execution modes:
  1. --mode agy-cli
       Runs each (model, effort, task) via headless Antigravity CLI:
         agy -p <prompt> --model <model> --effort <effort> --output-format json
       Executes inside an isolated empty temp directory so the agent cannot read
       ground-truth files under tos-eval/. Uses your existing `agy` login/quota.
  2. --mode sdk
       Runs each (model, effort, task) via the Antigravity Python SDK
       (`pip install google-antigravity`) using ModelTarget + GeminiModelOptions
       with ThinkingLevel (LOW / MEDIUM / HIGH / EXTRA_HIGH).
  3. --mode grade --input <results.json>
       Deterministically grades saved model outputs via verifier/mechanics.py +
       verifier/grader.py and outputs a side-by-side comparison scoreboard.
  4. --mode claude-cli
       Runs each (model, effort, task) via headless Claude Code (`claude -p`) with only
       web tools available. Uses your existing `claude` login/quota. See claude_runner.py.
  5. --mode extract --input <raw.json>
       Transcribes raw free-text answers into the structured schema --mode grade reads,
       using one fixed model (--extractor) for every answer.
  6. --mode agy-search
       Like agy-cli, but shell, file and MCP access are denied, runs go in parallel and
       can be resumed, and searches are recorded. See agy_runner.py.
  7. --mode export-prompts
       Prints the exact hint-free blind evaluation prompts for each task.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from agy_runner import run_via_agy_search
from claude_runner import extract_structured, run_via_claude_cli
from verifier.grader import TaskGrade, grade_candidate, load_benchmark

DEFAULT_MATRIX = [
    "gemini-4-neon:medium",
    "gemini-4-neon:high",
    "gemini-4-neon:xhigh",
    "gemini-helium:high",
]

BLIND_EVAL_RULES = """
You are answering a Tower of Saviors (神魔之塔) gameplay question as a blind evaluation subject.

STRICT RULES:
1. Do NOT read, list, search, or access ANY local files or workspace directories, and do NOT run shell commands.
2. You may ONLY use web search and web browsing to verify stage and card information.
3. Do NOT open or fetch any `share.gemini.google` or `gemini.google.com/share` links.
4. Answer clearly and specifically (exact wave mechanics, exact skills/bullets to activate in order, exact board manipulation, and any broken team slots or traps). Cite the URLs you relied on at the end.
""".strip()


def build_blind_prompt(task: dict[str, Any]) -> str:
    return (
        f"{BLIND_EVAL_RULES}\n\n"
        f"USER QUESTION:\n{task['user_prompt']}"
    )


def parse_matrix_entry(spec: str) -> tuple[str, str]:
    """Parse '<model>:<effort>' into (model_name, effort). Defaults effort to 'high'."""
    if ":" in spec:
        model, effort = spec.rsplit(":", 1)
        return model.strip(), effort.strip().lower()
    return spec.strip(), "high"


def extract_json_block(text: str) -> dict[str, Any]:
    """Extract the last fenced ```json ... ``` block (or raw JSON object) from model output."""
    matches = re.findall(r"```json\s*(\{.*?\})\s*```", text, flags=re.DOTALL)
    if matches:
        return json.loads(matches[-1])
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        return json.loads(text[start : end + 1])
    raise ValueError("No JSON object found in model output.")


def render_scoreboard(
    results_by_model: dict[str, dict[str, TaskGrade]],
    task_ids: list[str],
) -> str:
    lines: list[str] = []
    header = "| Model | Pass Rate | Avg Score | Fatal Blunders | " + " | ".join(task_ids) + " |"
    sep = "| :--- | :---: | :---: | :---: | " + " | ".join([":---:"] * len(task_ids)) + " |"
    lines.append(header)
    lines.append(sep)

    for model_name, grades in results_by_model.items():
        n = len(task_ids)
        passed_n = sum(1 for tid in task_ids if grades[tid].passed)
        avg_score = sum(grades[tid].score for tid in task_ids) / max(1, n)
        total_blunders = sum(grades[tid].fatal_blunder_count for tid in task_ids)
        cells = []
        for tid in task_ids:
            g = grades[tid]
            if g.passed:
                cells.append("PASS (1.0)")
            else:
                cells.append(f"FAIL ({g.score:.2f}, {g.fatal_blunder_count}F)")
        lines.append(
            f"| **{model_name}** | {passed_n}/{n} ({100*passed_n/max(1,n):.0f}%) "
            f"| {avg_score:.2f} | {total_blunders} | " + " | ".join(cells) + " |"
        )
    return "\n".join(lines)


def grade_results_file(input_path: Path, report_out: Path | None = None) -> None:
    cards_db, stages_db, tasks_spec = load_benchmark()
    tasks_map = {t["task_id"]: t for t in tasks_spec["tasks"]}
    task_ids = [t["task_id"] for t in tasks_spec["tasks"]]

    raw_runs = json.loads(input_path.read_text(encoding="utf-8"))
    results_by_model: dict[str, dict[str, TaskGrade]] = {}
    detailed_rows: list[dict[str, Any]] = []

    for model_name, model_outputs in raw_runs.items():
        results_by_model[model_name] = {}
        for tid in task_ids:
            task = tasks_map[tid]
            entry = model_outputs.get(tid)
            if entry is None:
                grade = TaskGrade(
                    task_id=tid,
                    passed=False,
                    score=0.0,
                    fatal_blunder_count=1,
                    checklist={"output_present": False},
                    details=["[FATAL] Missing model output for task."],
                )
            else:
                try:
                    structured = (
                        entry["structured"]
                        if isinstance(entry, dict) and "structured" in entry
                        else extract_json_block(entry["raw_text"] if isinstance(entry, dict) else str(entry))
                    )
                    grade = grade_candidate(task, structured, cards_db, stages_db)
                except Exception as exc:
                    grade = TaskGrade(
                        task_id=tid,
                        passed=False,
                        score=0.0,
                        fatal_blunder_count=1,
                        checklist={"valid_json": False},
                        details=[f"[FATAL:PARSE_ERROR] {exc}"],
                    )
            results_by_model[model_name][tid] = grade
            detailed_rows.append({
                "model": model_name,
                "task_id": tid,
                "passed": grade.passed,
                "score": grade.score,
                "fatal_blunders": grade.fatal_blunder_count,
                "checklist": grade.checklist,
                "details": grade.details,
            })

    board = render_scoreboard(results_by_model, task_ids)
    print("\n" + board + "\n")
    for row in detailed_rows:
        status = "PASS" if row["passed"] else "FAIL"
        print(f"[{status}] {row['model']} :: {row['task_id']} (score={row['score']:.2f}, fatals={row['fatal_blunders']})")
        for d in row["details"]:
            print(f"   - {d}")

    if report_out is not None:
        report_md = [
            "# ToS-SearchReason-Mini — Eval Scoreboard\n",
            board,
            "\n## Per-Run Breakdown\n",
        ]
        for row in detailed_rows:
            status = "PASS" if row["passed"] else "FAIL"
            report_md.append(
                f"### `{row['model']}` — `{row['task_id']}` ({status}, score `{row['score']:.2f}`, fatals `{row['fatal_blunders']}`)\n"
            )
            report_md.append(f"- Checklist: `{row['checklist']}`")
            for d in row["details"]:
                report_md.append(f"- {d}")
            report_md.append("")
        report_out.parent.mkdir(parents=True, exist_ok=True)
        report_out.write_text("\n".join(report_md), encoding="utf-8")
        print(f"\nSaved Markdown report to {report_out}")


def run_via_agy_cli(matrix: list[str], output_path: Path, timeout_sec: int = 300) -> None:
    """
    Run all benchmark tasks via headless Antigravity CLI (`agy`).
    Example:
      agy -p "<prompt>" --model gemini-4-neon --effort xhigh --output-format json
    Runs inside an empty temp directory so the agent cannot peek at local ground truth.
    """
    _, _, tasks_spec = load_benchmark()
    all_outputs: dict[str, dict[str, Any]] = {}

    with tempfile.TemporaryDirectory(prefix="tos_eval_blind_") as blind_cwd:
        for spec in matrix:
            model_name, effort = parse_matrix_entry(spec)
            label = f"{model_name}:{effort}"
            all_outputs[label] = {}
            for task in tasks_spec["tasks"]:
                tid = task["task_id"]
                prompt = build_blind_prompt(task)
                cmd = [
                    "agy",
                    "-p",
                    prompt,
                    "--model",
                    model_name,
                    "--effort",
                    effort,
                    "--output-format",
                    "json",
                ]
                print(f"[agy-cli] Running {label} on {tid}...")
                t0 = time.monotonic()
                try:
                    proc = subprocess.run(
                        cmd,
                        cwd=blind_cwd,
                        capture_output=True,
                        text=True,
                        timeout=timeout_sec,
                    )
                    elapsed = round(time.monotonic() - t0, 2)
                    if proc.returncode != 0:
                        all_outputs[label][tid] = {
                            "error": f"exit={proc.returncode}: {proc.stderr.strip()}",
                            "elapsed_sec": elapsed,
                        }
                        print(f"  -> ERROR (exit {proc.returncode}): {proc.stderr.strip()[:200]}")
                        continue

                    raw_stdout = proc.stdout.strip()
                    try:
                        parsed = json.loads(raw_stdout)
                        raw_text = parsed.get("response") or parsed.get("text") or raw_stdout
                    except json.JSONDecodeError:
                        parsed = None
                        raw_text = raw_stdout

                    all_outputs[label][tid] = {
                        "model": model_name,
                        "effort": effort,
                        "elapsed_sec": elapsed,
                        "raw_text": raw_text,
                        "cli_json": parsed,
                    }
                    print(f"  -> Done in {elapsed}s ({len(raw_text)} chars)")
                except FileNotFoundError as exc:
                    raise SystemExit(
                        "`agy` CLI not found on PATH. Install Antigravity CLI on your machine "
                        "(https://antigravity.google/docs/install/) and run `agy models` to verify."
                    ) from exc
                except subprocess.TimeoutExpired:
                    all_outputs[label][tid] = {"error": f"timeout after {timeout_sec}s"}
                    print(f"  -> TIMEOUT after {timeout_sec}s")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(all_outputs, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved raw agy-cli outputs to {output_path}")


async def run_via_antigravity_sdk(matrix: list[str], output_path: Path) -> None:
    """
    Run all benchmark tasks via the public Antigravity Python SDK (`pip install google-antigravity`)
    using explicit ModelTarget + GeminiModelOptions(thinking_level=...).
    """
    try:
        from google.antigravity import Agent, LocalAgentConfig  # type: ignore
        from google.antigravity.types import (  # type: ignore
            GeminiAPIEndpoint,
            GeminiModelOptions,
            ModelTarget,
            ThinkingLevel,
        )
    except ImportError as exc:
        raise SystemExit(
            "Antigravity Python SDK not installed. Run:\n"
            "  pip install google-antigravity\n"
            "  export GEMINI_API_KEY='...'\n"
        ) from exc

    effort_map = {
        "minimal": ThinkingLevel.MINIMAL,
        "low": ThinkingLevel.LOW,
        "medium": ThinkingLevel.MEDIUM,
        "high": ThinkingLevel.HIGH,
        "xhigh": ThinkingLevel.EXTRA_HIGH,
        "extra": ThinkingLevel.EXTRA_HIGH,
        "extra_high": ThinkingLevel.EXTRA_HIGH,
    }

    _, _, tasks_spec = load_benchmark()
    all_outputs: dict[str, dict[str, Any]] = {}

    for spec in matrix:
        model_name, effort = parse_matrix_entry(spec)
        if effort not in effort_map:
            raise SystemExit(f"Unsupported effort '{effort}' in '{spec}'. Valid: {sorted(effort_map)}")
        label = f"{model_name}:{effort}"
        all_outputs[label] = {}

        for task in tasks_spec["tasks"]:
            tid = task["task_id"]
            print(f"[SDK] Running {label} on {tid}...")
            t0 = time.monotonic()
            cfg = LocalAgentConfig(
                model=ModelTarget(
                    name=model_name,
                    endpoint=GeminiAPIEndpoint(
                        options=GeminiModelOptions(thinking_level=effort_map[effort]),
                    ),
                ),
                system_instructions=(
                    "You are a Tower of Saviors strategy expert. "
                    "Always verify stage and card skills via web search before answering."
                ),
            )
            async with Agent(cfg) as agent:
                resp = await agent.chat(build_blind_prompt(task))
                chunks: list[str] = []
                async for token in resp:
                    chunks.append(token)
                raw_text = "".join(chunks)
            elapsed = round(time.monotonic() - t0, 2)
            all_outputs[label][tid] = {
                "model": model_name,
                "effort": effort,
                "elapsed_sec": elapsed,
                "raw_text": raw_text,
            }
            print(f"  -> Done in {elapsed}s ({len(raw_text)} chars)")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(all_outputs, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved raw SDK outputs to {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="ToS-SearchReason-Mini Eval Runner & Grader")
    parser.add_argument("--mode", choices=["grade", "agy-cli", "agy-search", "sdk", "claude-cli", "extract", "export-prompts"], required=True)
    parser.add_argument("--input", type=Path, help="Path to raw/structured results JSON (for --mode grade / extract)")
    parser.add_argument("--report", type=Path, help="Optional Markdown report output path")
    parser.add_argument(
        "--matrix",
        type=str,
        default=",".join(DEFAULT_MATRIX),
        help="Comma-separated model:effort entries (default: gemini-4-neon:medium,gemini-4-neon:high,gemini-4-neon:xhigh,gemini-helium:high)",
    )
    parser.add_argument("--output", type=Path, default=BASE_DIR / "results" / "matrix_run.json")
    parser.add_argument("--timeout", type=int, default=300, help="Per-task timeout in seconds for the CLI modes")
    parser.add_argument("--jobs", type=int, default=4, help="Parallel runs for --mode agy-search / claude-cli / extract")
    parser.add_argument("--extractor", default="claude-opus-5-6:medium", help="model:effort used by --mode extract")
    args = parser.parse_args()

    matrix = [m.strip() for m in args.matrix.split(",") if m.strip()]

    if args.mode == "export-prompts":
        _, _, tasks_spec = load_benchmark()
        for task in tasks_spec["tasks"]:
            print(f"=== {task['task_id']} ===")
            print(build_blind_prompt(task))
            print()
    elif args.mode == "grade":
        if not args.input:
            raise SystemExit("--input is required for --mode grade")
        grade_results_file(args.input, args.report)
    elif args.mode == "agy-cli":
        run_via_agy_cli(matrix, args.output, timeout_sec=args.timeout)
    elif args.mode == "agy-search":
        run_via_agy_search([parse_matrix_entry(m) for m in matrix], build_blind_prompt, args.output, args.timeout, args.jobs)
    elif args.mode == "claude-cli":
        run_via_claude_cli([parse_matrix_entry(m) for m in matrix], build_blind_prompt, args.output, args.timeout, args.jobs)
    elif args.mode == "extract":
        if not args.input:
            raise SystemExit("--input is required for --mode extract")
        extract_structured(args.input, args.output, parse_matrix_entry(args.extractor), args.timeout, args.jobs)
    elif args.mode == "sdk":
        asyncio.run(run_via_antigravity_sdk(matrix, args.output))


if __name__ == "__main__":
    main()
