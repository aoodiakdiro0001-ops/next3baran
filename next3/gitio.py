# -*- coding: utf-8 -*-
"""Read-only git helpers. No shell, no writes, short timeout."""
import subprocess

TIMEOUT = 10


def _run(path, args, strip=True):
    cmd = ["git", "-C", path] + list(args)
    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=TIMEOUT,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    out = proc.stdout.decode("utf-8", "replace")
    return out.strip() if strip else out


def is_repo(path):
    return _run(path, ["rev-parse", "--is-inside-work-tree"]) == "true"


def branch(path):
    return _run(path, ["branch", "--show-current"]) or ""


def last_commit(path):
    out = _run(path, ["log", "-1", "--format=%h%x00%ct%x00%an%x00%s"])
    if not out:
        return None
    parts = out.split("\x00", 3)
    if len(parts) != 4:
        return None
    short, ts, author, subject = parts
    try:
        ts = int(ts)
    except ValueError:
        ts = 0
    return {"short": short, "timestamp": ts, "author": author, "subject": subject}


def status(path):
    """Return [(code, path), ...] or None when git fails."""
    out = _run(path, ["status", "--porcelain=v1"], strip=False)
    if out is None:
        return None
    files = []
    for line in out.splitlines():
        if len(line) < 4:
            continue
        code = line[:2].strip() or line[:2]
        name = line[3:]
        if " -> " in name:
            name = name.split(" -> ", 1)[1]
        files.append((code, name))
    return files


def snapshot(path):
    """Everything git knows, read-only; None when this is not a repository."""
    if not is_repo(path):
        return None
    return {
        "branch": branch(path),
        "last_commit": last_commit(path),
        "dirty": status(path) or [],
    }
