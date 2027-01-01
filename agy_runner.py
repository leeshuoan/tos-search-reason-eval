"""
Search-only Antigravity CLI backend for ToS-SearchReason-Mini.

run_via_agy_search   blind prompt -> free-text answer, via headless `agy -p`

Follow it with --mode extract, like the claude-cli mode. Isolation of the blind run:
  - empty temp cwd, and session-only settings that deny shell, file and MCP access
    (your own agy settings are not changed)
  - `search_web` is then the only way to look things up: agy 1.5.25 offered the tested model
    no page-reading tool, so it never opened a page itself
  - agy's event stream has no search results, so `contamination` covers only the queries and
    the answer. The full session logs are under ~/.gemini/antigravity-cli.
"""

from __future__ import annotations

import json
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock
from typing import Any, Callable

from claude_runner import CONTAMINATION_RE, _load, _save
from verifier.grader import load_benchmark

SETTINGS = {
    "permissions": {
        "allow": ["search_web(*)"],
        "deny": ["command(*)", "read_file(*)", "write_file(*)", "edit_file(*)", "mcp(*)"],
    }
}


class AgyCliError(RuntimeError):
    pass


def _agy(prompt: str, model_id: str, timeout_sec: int) -> list[dict[str, Any]]:
    """Run `agy -p` in an empty directory and return its stream-json events."""
    with tempfile.TemporaryDirectory(prefix="tos_eval_") as tmp:
        cwd = Path(tmp) / "blind"
        cwd.mkdir()
        settings = Path(tmp) / "settings.json"
        settings.write_text(json.dumps(SETTINGS), encoding="utf-8")
        cmd = [
            "agy", "-p", prompt, "--model", model_id, "--output-format", "stream-json",
            "--disable-slash-commands", "--settings", str(settings),
        ]
        try:
            proc = subprocess.run(
                cmd, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True,
                text=True, encoding="utf-8", errors="replace", timeout=timeout_sec,
            )
        except FileNotFoundError as exc:
            raise SystemExit("`agy` CLI not found on PATH: https://antigravity.google/docs/install/") from exc
        except subprocess.TimeoutExpired as exc:
            raise AgyCliError(f"timeout after {timeout_sec}s") from exc
    events = []
    for line in proc.stdout.splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    result = next((e["result"] for e in reversed(events) if e.get("event") == "result"), None)
    if result is None:
        raise AgyCliError(f"exit={proc.returncode}, no result event: {proc.stderr.strip()[:300]}")
    if result.get("status") != "SUCCESS" or not (result.get("response") or "").strip():
        raise AgyCliError(f"status={result.get('status')}: {str(result.get('error') or 'empty answer')[:300]}")
    return events


def parse_agy_run(events: list[dict[str, Any]]) -> dict[str, Any]:
    result = next(e["result"] for e in reversed(events) if e.get("event") == "result")
    tool_calls = []
    for event in events:
        step = event.get("step_update") or {}
        if step.get("step_type") != "tool" or step.get("state") == "ACTIVE":
            continue
        params = (step.get("tool_info") or {}).get("parameters") or {}
        call = {"tool": step.get("tool_name"), **{k: v for k, v in params.items() if k == "query"}}
        if step.get("state") == "ERROR":
            call["failed"] = True
        tool_calls.append(call)
    scanned = json.dumps([tool_calls, result["response"]], ensure_ascii=False)
    return {
        "raw_text": result["response"],
        "served_models": [e["init"]["model"] for e in events if e.get("event") == "init"],
        "tool_calls": tool_calls,
        "contamination": CONTAMINATION_RE.findall(scanned),
        "usage": result.get("usage"),
    }


def run_via_agy_search(
    matrix: list[tuple[str, str]],
    build_prompt: Callable[[dict[str, Any]], str],
    output_path: Path,
    timeout_sec: int,
    jobs: int,
) -> None:
    """Run every (model, effort, task). Finished answers in output_path are kept; errors are retried."""
    _, _, spec = load_benchmark()
    outputs = _load(output_path)
    lock = Lock()

    def one(job: tuple[str, str, dict[str, Any]]) -> None:
        model, effort, task = job
        label, tid = f"{model}:{effort}", task["task_id"]
        t0 = time.monotonic()
        try:
            # `agy models` lists one id per effort level, e.g. gemini-4-neon-xhigh.
            entry = parse_agy_run(_agy(build_prompt(task), f"{model}-{effort}", timeout_sec))
        except AgyCliError as exc:
            entry = {"error": str(exc)}
        entry = {"model": model, "effort": effort, "elapsed_sec": round(time.monotonic() - t0, 1), **entry}
        with lock:
            outputs.setdefault(label, {})[tid] = entry
            _save(output_path, outputs)
            print(f"[agy-search] {label} {tid}: {entry.get('error') or str(len(entry['raw_text'])) + ' chars'}"
                  f" ({entry['elapsed_sec']}s)", flush=True)

    todo = [
        (model, effort, task)
        for model, effort in matrix
        for task in spec["tasks"]
        if "raw_text" not in outputs.get(f"{model}:{effort}", {}).get(task["task_id"], {})
    ]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        list(pool.map(one, todo))
    print(f"\nSaved raw agy-search outputs to {output_path}")
