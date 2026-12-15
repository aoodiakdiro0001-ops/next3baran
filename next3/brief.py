# -*- coding: utf-8 -*-
"""Assemble the resume brief and rank the next three steps."""
import json
import os
import time

from . import __version__, gitio
from . import scan as scanmod

BUDGET_FILE = "next3.json"


def load_budget(root):
    """Read next3.json (nested or flat keys). None when the file is absent."""
    path = os.path.join(root, BUDGET_FILE)
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return {"amount": 0.0, "spent": 0.0, "hours": 0.0,
                "hours_spent": 0.0, "currency": "USD", "error": "invalid"}
    if not isinstance(data, dict):
        data = {}
    block = data.get("budget") if isinstance(data.get("budget"), dict) else {}

    def num(*keys):
        for key in keys:
            value = block.get(key, data.get(key))
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                return float(value)
        return 0.0

    return {
        "amount": num("amount", "budget_usd"),
        "spent": num("spent", "spent_usd"),
        "hours": num("hours", "hours_budget"),
        "hours_spent": num("hours_spent"),
        "currency": block.get("currency", data.get("currency", "USD")),
    }


def _contains(path, needle):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            return needle in fh.read(200000)
    except OSError:
        return False


def detect_test_command(root):
    """Best-effort, honest hint - never runs anything."""
    def has(*parts):
        return os.path.exists(os.path.join(root, *parts))

    if has("go.mod"):
        return "go test ./..."
    if has("Cargo.toml"):
        return "cargo test"
    if has("package.json") and _contains(os.path.join(root, "package.json"), '"test"'):
        return "npm test"
    if has("pytest.ini") or (has("pyproject.toml") and _contains(
            os.path.join(root, "pyproject.toml"), "pytest")) or (
            has("setup.cfg") and _contains(os.path.join(root, "setup.cfg"), "[tool:pytest]")):
        return "python3 -m pytest -q"
    if has("tests") or has("test"):
        return "python3 -m unittest discover -s tests -v"
    if has("Makefile") and _contains(os.path.join(root, "Makefile"), "test:"):
        return "make test"
    return None


def rank_steps(root, git, files, budget):
    steps = []

    if budget and budget.get("amount", 0) > 0:
        pct = budget["spent"] / budget["amount"] * 100
        if pct >= 80:
            steps.append({
                "key": "step_budget",
                "params": {"pct": int(round(pct))},
                "priority": 120 if pct >= 100 else 105,
            })

    dirty = (git or {}).get("dirty") or []
    if dirty:
        steps.append({
            "key": "step_commit",
            "params": {"n": len(dirty), "file": dirty[0][1]},
            "priority": 100,
        })

    cmd = detect_test_command(root)
    if cmd:
        steps.append({"key": "step_tests", "params": {"cmd": cmd}, "priority": 80})

    todos = files.get("todos") or []
    if todos:
        first = todos[0]
        steps.append({
            "key": "step_todo",
            "params": {
                "where": "%s:%d" % (first["path"], first["line"]),
                "text": first["text"][:70],
            },
            "priority": 70,
        })

    checklist = files.get("checklist") or []
    if checklist:
        steps.append({
            "key": "step_checklist",
            "params": {"text": checklist[0]["text"][:70]},
            "priority": 60,
        })

    commit = (git or {}).get("last_commit")
    if commit and commit.get("timestamp"):
        days = int((time.time() - commit["timestamp"]) // 86400)
        if days >= 7:
            steps.append({"key": "step_stale", "params": {"days": days}, "priority": 55})

    recent = files.get("recent") or []
    if recent:
        steps.append({"key": "step_resume", "params": {"file": recent[0][0]}, "priority": 40})

    steps.sort(key=lambda step: -step["priority"])
    return steps[:3]


def build(root="."):
    """Return the full brief as plain data (localized only when printed)."""
    root = os.path.abspath(root)
    git = gitio.snapshot(root)
    files = scanmod.scan(root)
    budget = load_budget(root)
    return {
        "tool": "next3",
        "version": __version__,
        "generated_at": int(time.time()),
        "project": root,
        "git": git,
        "files": files,
        "budget": budget,
        "next_steps": rank_steps(root, git, files, budget),
    }
