# -*- coding: utf-8 -*-
"""next3 command line: brief / init / budget add."""
import argparse
import json
import os
import tempfile
import time

from . import __version__, brief
from .i18n import t

TEMPLATE = {
    "project": "",
    "budget": {
        "amount": 100.0,
        "spent": 0.0,
        "currency": "USD",
        "hours": 10.0,
        "hours_spent": 0.0,
    },
}


def _add_lang(parser):
    parser.add_argument(
        "--lang",
        choices=["ar", "en"],
        default=os.environ.get("NEXT3_LANG", "en"),
        help="output language (default: $NEXT3_LANG or en)",
    )


def _atomic_write(path, data):
    folder = os.path.dirname(os.path.abspath(path)) or "."
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".next3-", text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        os.chmod(tmp, 0o600)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def render(data, lang):
    """Human-readable brief, never containing file contents beyond TODO text."""
    lines = ["next3 - " + t(lang, "tagline"), "=" * 54]
    lines.append("%s: %s" % (t(lang, "project"), data["project"]))

    git = data.get("git")
    if git:
        commit = git.get("last_commit")
        if commit:
            when = time.strftime("%Y-%m-%d %H:%M", time.localtime(commit["timestamp"]))
            head = "%s: %s | %s: %s %s %s" % (
                t(lang, "branch"), git.get("branch") or "-",
                t(lang, "last_commit"), commit["short"], when, commit["subject"],
            )
        else:
            head = "%s: %s | %s: -" % (
                t(lang, "branch"), git.get("branch") or "-", t(lang, "last_commit"))
        lines.append(head)
        dirty = git.get("dirty") or []
        if dirty:
            shown = ", ".join("%s %s" % (code, name) for code, name in dirty[:5])
            if len(dirty) > 5:
                shown += " (+%d)" % (len(dirty) - 5)
            lines.append("%s (%d): %s" % (t(lang, "dirty"), len(dirty), shown))
        else:
            lines.append(t(lang, "clean"))
    else:
        lines.append(t(lang, "no_git"))

    recent = data["files"].get("recent") or []
    if recent:
        lines.append("%s: %s" % (
            t(lang, "recent"), ", ".join(r[0] for r in recent)))

    counts = data["files"].get("todo_counts") or {}
    if counts:
        parts = ", ".join("%s %d" % (key, value) for key, value in sorted(counts.items()))
        first = data["files"]["todos"][0]
        lines.append("%s: %d (%s) - %s:%d \"%s\"" % (
            t(lang, "tasks"), sum(counts.values()), parts,
            first["path"], first["line"], first["text"][:60]))
    else:
        lines.append(t(lang, "no_tasks"))

    budget = data.get("budget")
    if budget and budget.get("error"):
        lines.append("%s: %s" % (t(lang, "budget"), t(lang, "budget_invalid")))
    elif budget:
        amount, spent = budget["amount"], budget["spent"]
        if amount > 0:
            pct = spent / amount * 100
            lines.append("%s: %.2f / %.2f %s - %.2f %s (%.0f%%)" % (
                t(lang, "budget"), spent, amount, budget["currency"],
                amount - spent, t(lang, "remaining"), pct))
            if pct >= 100:
                lines.append("!! " + t(lang, "over"))
            elif pct >= 80:
                lines.append("!! " + t(lang, "at_80"))
        else:
            lines.append("%s: %.2f %s %s" % (
                t(lang, "budget"), spent, budget["currency"], t(lang, "spent")))
    else:
        lines.append(t(lang, "no_budget"))

    lines.append("")
    lines.append(t(lang, "next") + ":")
    steps = data.get("next_steps") or []
    if steps:
        for index, step in enumerate(steps, 1):
            lines.append("  %d. %s" % (index, t(lang, step["key"], **step["params"])))
    else:
        lines.append("  " + t(lang, "usage_hint"))
    return "\n".join(lines)


def _cmd_brief(args):
    path = os.path.abspath(args.path)
    if not os.path.isdir(path):
        print(t(args.lang, "not_a_dir", path=path))
        return 2
    data = brief.build(path)
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(render(data, args.lang))
    return 0


def _cmd_init(args):
    path = os.path.abspath(args.path)
    if not os.path.isdir(path):
        print(t(args.lang, "not_a_dir", path=path))
        return 2
    target = os.path.join(path, brief.BUDGET_FILE)
    if os.path.exists(target):
        print(t(args.lang, "init_exists", path=target))
        return 0
    with open(target, "w", encoding="utf-8") as fh:
        json.dump(TEMPLATE, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print(t(args.lang, "init_done", path=target))
    return 0


def _cmd_budget_add(args):
    path = os.path.abspath(args.path)
    target = os.path.join(path, brief.BUDGET_FILE)
    if not os.path.isfile(target):
        print(t(args.lang, "budget_missing", path=brief.BUDGET_FILE))
        return 1
    try:
        amount = float(args.amount)
    except ValueError:
        amount = 0.0
    if amount <= 0:
        print(t(args.lang, "bad_amount"))
        return 1
    try:
        with open(target, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        print(t(args.lang, "budget_invalid"))
        return 1
    if not isinstance(data, dict):
        data = {}
    block = data.get("budget")
    if isinstance(block, dict):
        block["spent"] = round(float(block.get("spent", 0) or 0) + amount, 2)
    else:
        data["spent_usd"] = round(float(data.get("spent_usd", 0) or 0) + amount, 2)
    _atomic_write(target, data)
    after = brief.load_budget(path) or {"spent": 0.0, "amount": 0.0, "currency": "USD"}
    print(t(args.lang, "budget_added",
            amount="%g" % amount,
            spent="%.2f" % after["spent"],
            total="%.2f %s" % (after["amount"], after["currency"])))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="next3", description="Resume any project in 30 seconds.")
    parser.add_argument("--version", action="version", version="next3 " + __version__)
    sub = parser.add_subparsers(dest="cmd")

    p = sub.add_parser("brief", help="one-page resume brief")
    p.add_argument("path", nargs="?", default=".")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    _add_lang(p)
    p.set_defaults(func=_cmd_brief)

    p = sub.add_parser("init", help="create next3.json (budget template)")
    p.add_argument("path", nargs="?", default=".")
    _add_lang(p)
    p.set_defaults(func=_cmd_init)

    p = sub.add_parser("budget", help="budget bookkeeping")
    budget_sub = p.add_subparsers(dest="budget_cmd")
    a = budget_sub.add_parser("add", help="add an amount to spent")
    a.add_argument("amount")
    a.add_argument("--path", default=".")
    _add_lang(a)
    a.set_defaults(func=_cmd_budget_add)

    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    return args.func(args)
