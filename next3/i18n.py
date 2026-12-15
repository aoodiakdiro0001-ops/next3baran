# -*- coding: utf-8 -*-
"""Minimal two-language layer (Arabic / English) - no dependencies."""

STRINGS = {
    "en": {
        "tagline": "Resume any project in 30 seconds.",
        "project": "Project",
        "branch": "Branch",
        "last_commit": "Last commit",
        "no_git": "No git repository here - scanning files only.",
        "dirty": "Uncommitted changes",
        "clean": "Working tree clean",
        "recent": "Recently touched",
        "tasks": "Open tasks",
        "no_tasks": "No TODO/FIXME markers found.",
        "budget": "Budget",
        "no_budget": "No next3.json budget file (run: next3 init).",
        "remaining": "remaining",
        "spent": "spent",
        "over": "OVER BUDGET",
        "at_80": "80% of the budget is used - slow down or re-scope.",
        "next": "Next 3 steps",
        "step_commit": "Commit or stash the {n} uncommitted file(s) - start with {file}",
        "step_tests": "Run the test suite: {cmd}",
        "step_todo": "Close the oldest open task: {where} - {text}",
        "step_budget": "Budget is {pct}% used - review spend before the next task",
        "step_checklist": "Finish the next checklist item: {text}",
        "step_stale": "It has been {days} days since the last commit - re-read it and decide: continue or archive",
        "step_resume": "Continue with the most recently touched file: {file}",
        "generated": "Generated",
        "usage_hint": "Run inside any project folder: python3 -m next3 brief",
        "init_done": "Created {path}",
        "init_exists": "{path} already exists - left untouched.",
        "budget_added": "Added {amount} - spent is now {spent} of {total}.",
        "budget_missing": "No {path}. Run: next3 init",
        "budget_invalid": "next3.json is not valid JSON - fix it.",
        "bad_amount": "Amount must be a positive number.",
        "not_a_dir": "Not a directory: {path}",
    },
    "ar": {
        "tagline": "استأنف أي مشروع في 30 ثانية.",
        "project": "المشروع",
        "branch": "الفرع",
        "last_commit": "آخر التزام",
        "no_git": "لا يوجد مستودع Git هنا - فحص الملفات فقط.",
        "dirty": "تغييرات غير مُلتزمة",
        "clean": "شجرة العمل نظيفة",
        "recent": "ملفات لُمست مؤخراً",
        "tasks": "مهام مفتوحة",
        "no_tasks": "لا توجد علامات TODO/FIXME.",
        "budget": "الميزانية",
        "no_budget": "لا يوجد ملف ميزانية next3.json (شغّل: next3 init).",
        "remaining": "متبقٍ",
        "spent": "مُنفَق",
        "over": "تجاوزت الميزانية",
        "at_80": "استُهلك 80% من الميزانية - أبطئ أو أعد تحديد النطاق.",
        "next": "الخطوات الثلاث التالية",
        "step_commit": "التزم أو خزّن {n} ملفاً غير ملتزم - ابدأ بـ{file}",
        "step_tests": "شغّل الاختبارات: {cmd}",
        "step_todo": "أغلق أقدم مهمة مفتوحة: {where} - {text}",
        "step_budget": "الميزانية مستهلكة {pct}% - راجع الإنفاق قبل المهمة التالية",
        "step_checklist": "أكمل العنصر التالي في قائمة المهام: {text}",
        "step_stale": "مرّ {days} يوماً منذ آخر التزام - أعد قراءته وقرر: أكمل أو أرشِف",
        "step_resume": "أكمل بأحدث ملف لُمس: {file}",
        "generated": "أُنشئ",
        "usage_hint": "شغّله داخل أي مجلد مشروع: python3 -m next3 brief",
        "init_done": "أُنشئ {path}",
        "init_exists": "{path} موجود مسبقاً - لم أمسّه.",
        "budget_added": "أُضيف {amount} - أصبح المُنفَق {spent} من {total}.",
        "budget_missing": "لا يوجد {path}. شغّل: next3 init",
        "budget_invalid": "ملف next3.json ليس JSON صالحاً - أصلحه.",
        "bad_amount": "المبلغ يجب أن يكون رقماً موجباً.",
        "not_a_dir": "ليس مجلداً: {path}",
    },
}


def t(lang, key, **kw):
    """Translate a key, falling back to English and then to the key itself."""
    table = STRINGS.get(lang) or STRINGS["en"]
    text = table.get(key) or STRINGS["en"].get(key) or key
    if kw:
        try:
            return text.format(**kw)
        except (KeyError, IndexError, ValueError):
            return text
    return text
