# -*- coding: utf-8 -*-
"""Read-only project scanner.

Safety rule: it never opens .env files, private keys or credential stores.
"""
import os
import re

SKIP_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv", "venv", "env", "dist",
    "build", ".next", ".nuxt", "target", "vendor", "Pods", ".mypy_cache",
    ".pytest_cache", ".ruff_cache", "coverage", ".idea", ".vscode", ".tox",
    ".eggs", "site-packages", ".cache",
}

SKIP_SUFFIXES = (
    ".pem", ".key", ".p12", ".pfx", ".jks", ".keystore", ".der", ".min.js",
    ".map", ".lock", ".pyc", ".so", ".dylib", ".dll", ".exe", ".bin",
)

SKIP_NAMES = {
    ".env", ".env.local", ".env.production", ".env.development", ".DS_Store",
    "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519",
    "OWNER-CREDENTIALS-PRIVATE.md",
}

TEXT_EXT = {
    ".py", ".md", ".txt", ".json", ".toml", ".yaml", ".yml", ".js", ".ts",
    ".tsx", ".jsx", ".go", ".rs", ".java", ".rb", ".php", ".sh", ".bash",
    ".zsh", ".css", ".scss", ".html", ".sql", ".c", ".h", ".cpp", ".hpp",
    ".cs", ".kt", ".swift", ".ini", ".cfg", ".conf", ".xml", ".vue",
    ".svelte", ".dart", ".lua", ".r", ".ex", ".exs", ".erl", ".hrl", ".clj",
    ".scala", ".mdx",
}

TEXT_NAMES = {"Makefile", "Dockerfile", "Rakefile", "Gemfile", "Justfile"}

MAX_BYTES = 512 * 1024
MAX_LINES = 20000
MAX_ENTRIES = 200

TODO_RE = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b[:\-\s]*(.{0,120})")
CHECK_RE = re.compile(r"^\s*[-*]\s*\[ \]\s+(.{1,120})")


def _skip_file(name):
    low = name.lower()
    if name in SKIP_NAMES or low.startswith(".env"):
        return True
    if low.endswith(SKIP_SUFFIXES):
        return True
    if "credential" in low or low.endswith((".secret", ".secrets")):
        return True
    return False


def iter_files(root):
    """Yield (full_path, stat) for regular, non-symlink files under root."""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            if _skip_file(name):
                continue
            full = os.path.join(dirpath, name)
            if os.path.islink(full) or not os.path.isfile(full):
                continue
            try:
                st = os.stat(full)
            except OSError:
                continue
            yield full, st


def scan(root, recent_limit=5):
    """Scan a project folder and return recent files, TODOs and checklists."""
    root = os.path.abspath(root)
    recent, todos, checklist = [], [], []
    total = 0

    for full, st in iter_files(root):
        total += 1
        rel = os.path.relpath(full, root)
        recent.append((rel, st.st_mtime, st.st_size))

        if st.st_size > MAX_BYTES:
            continue
        ext = os.path.splitext(full)[1].lower()
        base = os.path.basename(full)
        if ext not in TEXT_EXT and base not in TEXT_NAMES:
            continue

        try:
            with open(full, "r", encoding="utf-8", errors="ignore") as fh:
                for no, line in enumerate(fh, 1):
                    if len(todos) < MAX_ENTRIES:
                        match = TODO_RE.search(line)
                        if match:
                            todos.append({
                                "path": rel,
                                "line": no,
                                "tag": match.group(1),
                                "text": match.group(2).strip(),
                            })
                    if ext == ".md" and len(checklist) < MAX_ENTRIES:
                        item = CHECK_RE.match(line)
                        if item:
                            checklist.append({
                                "path": rel,
                                "line": no,
                                "text": item.group(1).strip(),
                            })
                    if no >= MAX_LINES:
                        break
        except OSError:
            continue

    recent.sort(key=lambda r: (-r[1], r[0]))
    counts = {}
    for todo in todos:
        counts[todo["tag"]] = counts.get(todo["tag"], 0) + 1

    return {
        "files": total,
        "recent": recent[:recent_limit],
        "todos": todos,
        "todo_counts": counts,
        "checklist": checklist,
    }
