# next3Baran - Ad Angles, Hooks & Scripts

> Draft ad pack. Nothing here is published. All claims are limited to what the
> build proves: 11/11 tests, offline, read-only, secrets skipped.

## Positioning

**Category:** developer productivity / project resume.
**One line:** "Your project already knows what to do next. next3 asks it."
**Buyer:** developers, indie hackers, freelancers and small agencies juggling
several repos; anyone who pays for tools out of their own pocket.

## 5 hooks (first 3 seconds)

1. "You have 14 unfinished projects. You just don't remember where you stopped."
2. "Coming back to a project after 3 weeks shouldn't cost 40 minutes."
3. "The real reason side projects die isn't motivation. It's the reload cost."
4. "This project can tell you the next 3 steps. In 30 seconds."
5. "Stop opening files to remember what you were doing."

## Angle matrix

| Angle | Pain | Audience | Proof line | CTA |
|---|---|---|---|---|
| **A - Reload tax** | context switching | devs / indie hackers | one command rebuilds git + TODOs + recents | "Resume in 30 seconds" |
| **B - Budget blind spot** | money silently spent | freelancers / agencies | 80% warning before the next task | "Know before you burn" |
| **C - Offline & private** | cloud tools see your code | security-minded devs | no network code; .env and keys never opened | "Nothing leaves your machine" |

## 30-second script (screen recording + captions)

| Time | Visual | Voiceover / caption |
|---|---|---|
| 0-3s | terminal, 12 project folders on screen | "You have 14 unfinished projects. You just don't remember where you stopped." |
| 3-8s | open an old repo, blank stare, 30 tabs | "Coming back costs 40 minutes: what was I doing? what broke? where was I?" |
| 8-14s | `python3 -m next3 brief` runs | "next3 reads what is already on disk - git, TODOs, timestamps, budget - and gives you one page." |
| 14-22s | output: dirty file, TODO, next 3 steps | "Three ranked next steps. With the budget warning first when money is nearly gone." |
| 22-26s | `--json`, `--lang ar`, `init` | "JSON for your scripts. Arabic or English. Manual budget you control." |
| 26-30s | logo + store URL | "next3Baran - resume any project in 30 seconds. At baranavi.gumroad.com." |

## 15-second cut

1. 0-2s: hook 1.
2. 2-6s: the messy folder + the blank stare.
3. 6-11s: the brief output (zoom on "Next 3 steps").
4. 11-13s: "Offline. Read-only. No account."
5. 13-15s: CTA.

## Static ad concepts

1. **Before/after split:** left, 27 opened files; right, one brief page. Caption: "Same project. 30 seconds later."
2. **Budget gauge:** 82% red bar with "still writing code like the budget is infinite?" Caption: "next3 warns you before the next task."
3. **Privacy:** a suitcase packed for a trip with the caption "your code stays here"; subline "no network code in next3".

## Visual notes

- Real terminal output beats stock footage; record at 1080p with a large font.
- Show the Arabic output once for regional relevance (`--lang ar`).
- Captions burned in; most views are silent.
- Keep the store URL on screen for the last 4 seconds.

## Test plan (small budget)

- 3 variants (A, B, C), same 15s length, one platform at a time.
- Metric: CTR first, then checkout starts - not views.
- Kill any variant below half the best CTR after 1,000 impressions.
- No sales promises in copy: the product is a heuristic brief, not an AI that understands code.

## Facts we may claim / must not claim

**May:** 11/11 tests; Python 3.8+ stdlib only; offline; read-only; never opens
`.env`/keys; Arabic + English; ranked next 3 steps; budget guard at 80%.
**Must not:** "understands your codebase", "guaranteed to finish your project",
"replaces your PM", any customer count or revenue figure.
