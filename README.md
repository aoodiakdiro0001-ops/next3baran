# next3Baran - resume any project in 30 seconds

**A zero-dependency CLI that answers the three questions you actually have when you come back to a project: where was I, what is next, and how much budget is left.**

```bash
python3 -m next3 brief              # one-page resume brief (English)
python3 -m next3 brief --lang ar    # التقرير بالعربية
python3 -m next3 brief --json       # machine-readable
python3 -m next3 init               # create next3.json (budget template)
python3 -m next3 budget add 25      # log 25 of spend
```

Python 3.8+ standard library only. No install, no account, no network, no telemetry.

## The problem it solves

An HN user put it plainly (item 12548656, 73 points, 62 comments):

> "…it quickly gives me the ability to understand at what point of the project I am… the general view of the status I left the project last time and what are the next steps."

Context switching costs more than the work itself. next3 rebuilds your mental state from what is already on disk - git state, TODOs, file timestamps, budget - instead of asking you to remember it.

## What you get

- **`brief [PATH]`** - one page: branch, last commit, uncommitted files, recently touched files, open TODO/FIXME tasks, unchecked Markdown checklist items, budget status, and the **next 3 ranked steps** with a reason for each.
- **Ranked, not random** - uncommitted work first, budget warnings above it when money is nearly gone, then tests, then the oldest task, then the stale-project nudge.
- **`--json`** - the whole brief as structured data for your own scripts.
- **`--lang ar|en`** - Arabic or English output (or `NEXT3_LANG`).
- **`init`** - writes a `next3.json` budget template (never overwrites).
- **`budget add N`** - atomic update of spent amount, so the 80% warning stays honest.
- **Read-only by construction** - the only writes are `init` and `budget add`, both to `next3.json`.
- **It never opens your secrets** - `.env*`, `*.pem`, `*.key`, `id_rsa`, credential stores and symlinks are skipped; a unit test proves it.
- **No network code at all** - nothing leaves the machine.

## Proven live (this build)

A disposable git repo with one dirty file, a TODO, a checklist item and a budget at 82%:

```
$ python3 -m next3 brief /private/var/folders/.../next3-demo --lang en
next3 - Resume any project in 30 seconds.
======================================================
Project: /private/var/folders/.../next3-demo
Branch: master | Last commit: a8d9e19 2026-12-15 03:44 first commit
Uncommitted changes (1): M app.py
Recently touched: app.py, next3.json, tests/test_app.py, README.md
Open tasks: 1 (TODO 1) - app.py:4 "reject negative prices"
Budget: 82.00 / 100.00 USD - 18.00 remaining (82%)
!! 80% of the budget is used - slow down or re-scope.

Next 3 steps:
  1. Budget is 82% used - review spend before the next task
  2. Commit or stash the 1 uncommitted file(s) - start with app.py
  3. Run the test suite: python3 -m unittest discover -s tests -v
```

The same repo in Arabic:

```
$ python3 -m next3 brief /private/var/folders/.../next3-demo --lang ar
...
الميزانية: 82.00 / 100.00 USD - 18.00 متبقٍ (82%)
!! استُهلك 80% من الميزانية - أبطئ أو أعد تحديد النطاق.

الخطوات الثلاث التالية:
  1. الميزانية مستهلكة 82% - راجع الإنفاق قبل المهمة التالية
  2. التزم أو خزّن 1 ملفاً غير ملتزم - ابدأ بـapp.py
  3. شغّل الاختبارات: python3 -m unittest discover -s tests -v
```

## Tests

`python3 -m unittest discover -s tests -v` -> **11/11 pass**, covering git metadata, dirty-work ranking, TODO/checklist detection, the secrets-skip guarantee, budget parsing (nested and flat), the 80% warning, `init`/`budget add`, non-git folders, language key parity, JSON output and "never prints file contents".

## What's in the ZIP

Full source (`next3/` package: `gitio` · `scan` · `brief` · `i18n` · `cli`), the 11-test suite, this README, MIT LICENSE and `examples/next3.json`. No keys, no user data.

## Requirements

Python 3.8+ standard library only. `git` is optional: without it, file scanning still works and the brief says so.

## Honest scope

- The next 3 steps are **heuristics**, not code understanding: it reads git state, markers, timestamps and your budget file.
- The budget is manual (`next3.json`); it does not connect to a bank or an ad account.
- The test command is a **hint** - next3 never runs it for you.
- UI languages: English and Arabic.

---

# العربية - next3Baran

**أداة سطر أوامر بلا أي تبعيات تجيب الأسئلة الثلاثة التي تواجهك عند عودتك إلى مشروع: أين توقفت، ما التالي، وكم بقي من الميزانية.**

- **`brief [PATH]`** - صفحة واحدة: الفرع، آخر التزام، الملفات غير الملتزمة، الملفات التي لُمست مؤخراً، مهام TODO/FIXME المفتوحة، عناصر قوائم Markdown غير المكتملة، حالة الميزانية، و**ثلاث خطوات تالية مرتّبة** مع سبب لكل خطوة.
- **ترتيب له معنى:** العمل غير الملتزم أولاً، وقبلها تحذير الميزانية عندما يقترب المال من النفاد، ثم الاختبارات، ثم أقدم مهمة، ثم تنبيه المشروع الراكد.
- **`--json`** للبيانات المنظمة · **`--lang ar|en`** للغة المخرجات.
- **`init`** ينشئ قالب `next3.json` (ولا يستبدل موجوداً) · **`budget add N`** يحدّث المنفَق كتابةً ذرّية.
- **قراءة فقط بطبيعته:** لا يكتب إلا `next3.json` بأمري `init` و`budget add`.
- **لا يفتح أسرارك:** يتجاوز `.env*` و`*.pem` و`*.key` و`id_rsa` ومخازن بيانات الاعتماد والروابط الرمزية - والاختبارات تُثبت ذلك.
- **بلا شبكة إطلاقاً:** لا شيء يغادر جهازك.
- **11/11 اختباراً ناجحاً** · Python 3.8+ ومكتبته المعيارية فقط · `git` اختياري.

**النطاق بصدق:** الخطوات الثلاث اجتهاد من الحالة على القرص (git، العلامات، التواريخ، الميزانية) وليست فهماً للكود؛ والميزانية يدوية؛ وأمر الاختبار اقتراح ولا يُنفَّذ تلقائياً.

---

**Support:** bug fixes free for one year - 📧 baranavisat@gmail.com · ☎️ / WhatsApp +90 531 326 37 22 · wa.me/905313263722
BTC: bc1q8dhtdrndxsl70e97t8grydfe6pjue37zrhzf6c · USDT-TRC20: TLWdTjqqogkXNEXGiPWsGdjFP6ioycxeWW

**License:** MIT © 2026 Baran Avisat - free to use, modify and redistribute with the copyright notice kept. Paying for it funds continued development and support.

**Tags:** project-management, productivity, cli, git, context-switching, focus, developer-tools, python, offline, no-dependencies, budget, obsidian, notion
