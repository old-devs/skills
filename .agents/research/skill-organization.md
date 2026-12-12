# Organizing macos-hig and macos-design-review

Research note on how to structure the two skills so they stay effective without overloading context. Sources: ui-ux-pro-max 2.5.0, Matt Pocock's skills (writing-for-agents, invocation.md, engineering/*), and Anthropic's authoring guidance (SKILL.md under ~500 lines, progressive disclosure with "read when" pointers, TOCs over ~300 lines, scripts for deterministic work, specific and pushy descriptions).

Token figures below are bytes divided by 4, so treat them as rough.

## Where we are today

| File | Lines | Approx tokens | Loaded when |
|---|---|---|---|
| macos-hig/SKILL.md | 143 | 4.1k | every build, and every review (review calls the Skill tool first) |
| references/foundations.md | 499 | 11.5k | on demand |
| references/swiftui-appkit.md | 651 | 11.2k | on demand |
| references/web-electron-tauri.md | 604 | 10.7k | on demand |
| references/menus-and-input.md | 669 | 9.7k | on demand |
| references/windows-and-navigation.md | 535 | 9.4k | on demand |
| references/controls.md | 513 | 8.5k | on demand |
| references/patterns.md | 526 | 8.4k | on demand |
| references/review-checklist.md | 128 | 2.8k | every review, and build step 8 |
| macos-design-review/SKILL.md | 106 | 2.0k | every review |
| review references (evidence 85, rubric 54) | 139 | 3.0k | review step 2 and 4 |

Rough scenarios:

- **Review of SwiftUI code:** review SKILL 2.0k + hig SKILL 4.1k + checklist 2.8k + evidence 1.9k + rubric 1.1k, about 12k before any rule lookup. Each extra reference adds 8 to 11k.
- **New SwiftUI app:** hig SKILL 4.1k + windows 9.4k + menus 9.7k + controls 8.5k + swiftui-appkit 11.2k, about 43k. The agent reads whole files, so `swiftui-appkit.md` section 1 (five archetype skeletons, 210 lines) is paid in full when one archetype is needed.

By the repo budget (AGENTS.md: body under about 300 lines) and Anthropic's 500 lines we are fine on line counts. The real issues are density (143 long lines, 16 KB), restatement of the same rules in several places, and a few cross-skill ownership oddities.

## Findings per source

### ui-ux-pro-max (2.5.0)

How it decides what goes where:

- **SKILL.md is 658 lines and 44 KB** (`.claude/skills/ui-ux-pro-max/SKILL.md`). It contains a 10-row priority table (lines 48-63), then about 250 kebab-case rule IDs inline as "Quick Reference" (lines 65-300, roughly 30 rules per category), then the CLI how-to, then a 40-line pre-delivery checklist. It breaks Anthropic's own 500-line guidance and does not use `references/` at all.
- **Data** lives in `data/*.csv` (16 files plus 16 per-stack CSVs, 1.39 MB total, 99 UX rows, 161 product types, 161 palettes, 1.9k Google Fonts). `scripts/core.py` (262 lines) implements BM25 plus a regex domain detector; `search.py` (114 lines) prints the top 3 rows, each field truncated to 300 chars, in a token-optimized markdown form. `design_system.py` (1148 lines) chains several domain searches, applies `ui-reasoning.csv` decision rules, and renders a design system.
- **Loading mechanism:** nothing in `data/` is read unless the agent runs the script. The script is the disclosure mechanism, and the unit of retrieval is a row. The SKILL.md states that "Scripts do not read this table" about the priority ladder, so the ladder is purely for the agent.
- **When CSV search beats markdown references:** the corpus is wide (over 1 MB), flat (every row has the same columns), selected by fuzzy intent ("fintech dashboard dark playful"), and the agent needs 3 rows out of thousands. A markdown file that large cannot be read, and grep does not rank by intent.
- **Priority ordering:** 10 categories with impact labels CRITICAL, HIGH, MEDIUM, LOW, each with "Key Checks" and "Anti-Patterns" columns, and a `--domain` pointer. Accessibility and touch come first. The ladder is the best idea in the file, because it tells the agent what to look at first and what to sacrifice last.
- **Persistence:** `--design-system --persist` writes `design-system/<project>/MASTER.md` plus `pages/<page>.md`. MASTER.md opens with a LOGIC header: if the page file exists it overrides MASTER, otherwise MASTER applies. It is stamped with a timestamp and generated from search output.
- **Weaknesses visible in the files:**
  - The description is a roughly 1,000 character keyword list (50+ styles, 161 palettes, "Actions: plan, build, create, design, implement, review, fix, improve, ..."). Matt's rule "one trigger per branch, synonyms are one branch written twice" is violated, and the always-loaded cost is high.
  - Template drift: Step 1 says "React Native (this project's only tech stack)" and the checklist says "Scope notice: This checklist is for App UI (iOS/Android/React Native/Flutter)", inside a skill that advertises web, Tailwind, shadcn and 10 stacks.
  - Step 2 is marked REQUIRED: generating a palette and style from search. That is right for a web page with no system look and wrong for a Mac app, where color, type and chrome come from the system.
  - The same rules exist three times (SKILL.md quick reference, `ux-guidelines.csv`, `templates/base/quick-reference.md`), with a sync script and copies under `cli/assets/`.
  - Touch targets (44 px) are priority 2 of 10. That is correct for phones and wrong on a Mac.
- **How the family splits** (`design`, `design-system`, `ui-styling`, `brand`, `slides`, `banner-design`): by output artifact and toolchain, not by build versus review. `design/SKILL.md` (302 lines) is effectively a router with a task to reference table (lines 33-38) and `references/design-routing.md`; `design-system` owns tokens (three-layer, with `generate-tokens.cjs` and `validate-tokens.cjs` scripts); `ui-styling` owns shadcn and Tailwind with a reference per topic and a "Reference Navigation" list. ui-ux-pro-max itself does both build and review in one file, routing review to the quick reference rows. It has no separate review sequence.

### Matt Pocock

- **writing-for-agents** (`productivity/writing-for-agents/SKILL.md`, 81 lines, plus `SKILL-MECHANICS.md`, 22 lines). The relevant ideas:
  - **Context pointer:** a description, or a line naming a doc, is a pointer. Its wording decides when material is reached. Front-load the leading word, one trigger per branch, cut identity the body already carries.
  - **Information hierarchy:** in-file step, then in-file reference, then disclosed reference. Disclose by branch: inline what every path needs, push behind a pointer what only some paths reach. When a document has steps, reference left in the file buries them.
  - **Sprawl** is a document too long even if every line is live; the cure is disclosure and splitting by branch or sequence.
  - **Single source of truth.** Duplication costs tokens and inflates a rule's prominence. Environment facts (scripts, config) should not be restated.
  - **Split only when the cut earns it**: by sequence (post-completion steps tempt the agent to rush) or by invocation (a distinct trigger word, or another skill must reach it). A new model-invoked skill costs permanent description load.
  - **Router skills** exist only to cure the human's cognitive load once user-invoked skills pile up.
  - Prefer positive instructions over prohibitions. Hunt no-ops.
- **invocation.md:** model-invoked skills carry rich trigger descriptions; user-invoked ones have a one-line human description. A dependency is an explicit "Call the Skill tool with X". Shared reference lives in the skill that owns it. We already follow this.
- **Larger engineering skills** keep SKILL.md small and push per-branch detail into sibling files:
  - `prototype` is a 26-line SKILL.md that branches in one line each to `LOGIC.md` (67) or `UI.md` (112).
  - `triage` is 112 lines and points to `AGENT-BRIEF.md` (207) and `OUT-OF-SCOPE.md` (105) from a short link list.
  - `tdd` is 38 lines with `tests.md` and `mocking.md`.
  - `improve-codebase-architecture` is 71 lines plus `HTML-REPORT.md`.
  - `pr` is 170 lines as a template.
  - Typical SKILL.md is 70 to 140 lines, sibling files 60 to 200 lines. No sibling is over about 210 lines.
  - Pointers are inline at the step that needs them ("post an agent brief comment (AGENT-BRIEF.md)"), not in a trailing table.
  - `ask-matt` is a 97-line user-invoked router, which exists because there are over 20 skills.
  - SCOPE.md: new skills and tweaks need an "observed failure" from a real session.
- **Implication:** our references (500 to 670 lines each) are 3 to 6 times the size of anything Matt hangs off a SKILL.md. That is acceptable for a reference-style domain (a design guideline is a lookup, not a procedure) but only if each is entered at the right section.

### Anthropic guidance (as summarized in the brief)

- SKILL.md under about 500 lines: we pass (143 and 106).
- Progressive disclosure with clear "read when" pointers: we have them, in a table at the end of hig SKILL.md.
- TOC for files over about 300 lines: all references have one.
- Scripts for deterministic work: we have the audit script only.
- Specific, a bit pushy descriptions: hig is, review is. Both have overlap issues (below).

## Answers to the questions

### SKILL.md versus references versus data versus scripts

- **SKILL.md:** what every run of that skill needs (steps, decision drivers, the highest-impact rules). Matt keeps steps in, reference out. ui-ux-pro-max puts the rule list in (wrong by Matt's test).
- **references/:** per-branch or per-topic prose that a run reaches only sometimes.
- **data/ plus a search script:** wide, flat, fuzzy-selected corpora.
- **scripts/:** deterministic transforms and checks (token validation, audits).

### Would a searchable index help us?

Mostly no; it is overkill.

- Our corpus is narrow and enumerable: about 70 standard menu items and shortcuts, a system color table, a type scale, a control decision table. Total references are 287 KB, not 1.4 MB.
- Lookups are by exact name ("shortcut for Hide Others", "which color for secondary text"), which `rg -n "Hide Others" references/` already answers in about 200 tokens. BM25 ranking adds nothing.
- Decisions need the surrounding prose (why, exceptions). A CSV row with Do/Don't/Code columns breaks co-location, drops the `<!-- HIG: page -->` provenance that AGENTS.md requires, and clips at 300 chars in ui-ux-pro-max's formatter.
- A CSV adds a build or sync step, a second source of truth, and a Python invocation per lookup.
- **What does help:** make tables greppable (one row per line, the key in the first cell, stable names) and say so in SKILL.md. And one deterministic extractor (see R6), because that is where a script saves real tokens.
- **Revisit** only if we add a large enumerable set that agents currently read whole and rarely need whole (for example a per-macOS-version API availability matrix of several hundred rows).

### Is our SKILL.md too heavy or too light?

Slightly heavy, not too light, and the weight is in restatement rather than size.

- **Restated four or five times:** the "replace iOS-isms" content.
  - hig SKILL.md "Non-negotiables" table (9 rows).
  - hig SKILL.md "iOS-isms and web-isms" table (9 rows).
  - hig `swiftui-appkit.md` section 9 (about 10 rows; at least 6 are the same rows: NavigationStack, tab bar, cards, 44 pt, settings gear, swipe-only).
  - hig `web-electron-tauri.md` section 8 (the same list again for CSS).
  - `review-checklist.md` (Structure, Menu bar, Controls items, about 20 lines).
  - Hamburger/bottom tab appears in SKILL.md, checklist, swiftui-appkit, web-electron-tauri (4 files).
- **Step 4 and 5 bullet lists** (control choice, type scale 26/22/17/15/13/12/11/10, color names, glass, symbols) restate the "Quick decision table" at `controls.md:31` and the sections of `foundations.md`. The numeric type scale is only needed for web and mockup work (it lives in the web file's tokens); SwiftUI uses text styles.
- **Step 3 presentation sentence** restates `windows-and-navigation.md:31` quick decision table.
- **Output expectations "Audits"** bullet restates the review skill's report format and severity ordering. The two also disagree (see R3).
- **Not too light:** an agent that never opens a reference still gets archetype, command inventory, window regions, control choice and the a11y rules, which is the 80 percent core. Keep that property. Trimming should remove only the numeric and list-of-names content that has a first-class home in a reference.

### Which references load together, which are too big

- **Co-loaded on nearly every build:** `windows-and-navigation` + `menus-and-input` (steps 2 and 3) and `controls` (step 4), then the stack file. Merging the first two gives 1,200 lines, which is worse. Do not merge; keep topical files and enter them by section.
- **Candidates to split by branch ("decide" versus "implement", or archetype):**
  - `swiftui-appkit.md` (651 lines, 11.2k): section 1 skeletons (lines 44-254) are chosen by archetype; sections 2-8 are API mapping. Split into `swiftui-app-structure.md` (availability, skeletons, windows) and `swiftui-api-map.md` (commands, toolbars, controls map, glass, colors, a11y, pitfalls), or at least make the pointer say "read only the section for your archetype".
  - `menus-and-input.md` (669 lines): standard menus and their order (needed always) versus the full system shortcut table (lines 392-482, mostly conflict checking), touch-display Macs (561), Siri/Shortcuts (659), drag and drop (611). The rare tail can move to a `input-extras.md`.
  - `patterns.md` (526 lines): Settings, documents, feedback, loading are common; widgets (426), Control Center controls (451), generative AI (466), Mac Catalyst (499), iCloud (405) are rare. Same tail split.
  - `foundations.md` (499 lines): principles, glass, layout, type, color, symbols, a11y are core; app and document icons (343), branding (420), inclusion/RTL (461), privacy (480) are rare.
- **Do not split without data.** Run the four build evals and record which reference files and sections the agent actually opens (Matt's bar: an observed failure or cost, not a hypothetical). Only then cut. Tails above are hypotheses.
- **review-checklist.md** belongs with the review skill (ownership), see R4.

### Priority ordering and persistence: what to adopt in Mac form

Adopt:

- **A short impact ladder.** Five rows, not ten, ordered for the Mac: (1) Commands and keyboard, plus accessibility; (2) Structure and windows; (3) Controls and presentation; (4) Visual foundations; (5) States, polish. Columns: impact, the must-have, the anti-pattern, the reference to open. It merges today's "Non-negotiables" table and "Reference files" table in hig SKILL.md and aligns 1:1 with the severity rubric's "Area" rows in the review skill. Net lines roughly neutral, and it gives build and review one shared vocabulary.
- **Persistence, as a decisions file, not a generated design system.** A single `docs/mac-ui.md` (name is the app's choice) in the user's project, written by the agent, holding: archetype, stack, minimum macOS; scene and window map; the command table (menu, item, shortcut, toolbar yes/no, context menu yes/no); Settings panes; **deliberate departures from the HIG with the reason**; accessibility decisions. Per-window overrides become sections in the same file, not a `pages/` folder (a Mac app has a handful of windows). Build reads it first if present and updates it last. Review reads it as the intent source: a listed departure becomes a **Question** instead of a finding, and the command table is the expected set to diff against the code. This is the Mac-shaped analogue of MASTER.md plus overrides, and it fixes a real gap: review currently guesses which departures are deliberate.

Do NOT copy: see the "Don't do" list.

### Dividing build versus review

Current state is mostly clean (hig: knowledge and build; review: process, severity, report), with leaks:

- **hig description** ends with "Also use it to audit an existing Mac UI for HIG conformance", and hig SKILL.md has an "Audits" output expectation. Review requests can therefore fire hig first and get a differently shaped report. Remove both and let review own audits.
- **review-checklist.md lives in hig** but its only consumers are hig step 8 and the review skill, and it uses a severity vocabulary that conflicts with the rubric (line 3: "Conventions or Accessibility groups is a severity-1", "Consistency severity 2", "Polish severity 3", but those groups are not headings in the file, and the rubric says accessibility floors at S2 and is S1 only when it blocks core use). Move it into `macos-design-review/references/`, align its severity statement to the rubric, and give hig step 8 a 10 to 12 line self-check instead.
- **Review loads hig's whole SKILL.md** (4.1k) just to get the rules, including the build workflow it will not use. Cheap fix: in review step 1, load hig after scoping and only when a finding needs the exact rule. Acceptable as is for a first pass.
- **Duplication inside review SKILL.md:** the eight passes in step 3 restate the checklist's 13 sections in a different grouping; the S1/S2/S3 examples in step 4 restate the first rows of the rubric. Keep the pass order in SKILL.md (it is the sequence) and point to the rubric for examples.
- **audit_macos_ui.py** is used by both. Leave it in hig (rules as code) and let review call it via the Skill-provided base path, per AGENTS.md ("shared reference lives in the owner").
- **Is a third skill worth it? No, not now.**
  - A router (ask-matt style) exists to relieve the human of remembering 20+ user-invoked skills. We have two model-invoked skills whose descriptions already route.
  - A separate web/Electron skill would add permanent description load and a trigger collision with generic frontend skills; its content is only reached after the "Mac" decision anyway, and `web-electron-tauri.md` is already behind a pointer.
  - Revisit if: (a) an iOS or iPadOS skill arrives, then extract shared Apple principles into a model-invoked core and keep platform skills thin; (b) evals show the web branch misfires or hig SKILL.md again grows past about 150 lines; (c) the Electron/Tauri work gets its own sequence (packaging, signing, notarization) with distinct trigger words.

### Description and trigger improvements

- **hig:** about 900 characters, contains em-dashes (AGENTS.md bans them in prose; the description is prose), repeats synonyms (create, design, mock up, review, fix), and claims audits. Front-load the leading phrase, cut the audit claim, point to the review skill. Suggested text (about 470 characters):

  `Design and build native macOS app UI per Apple's Human Interface Guidelines (macOS 26 Liquid Glass): windows, sidebars, toolbars, menu bar and shortcuts, Settings, menu bar extras, controls, color, type, accessibility, in SwiftUI, AppKit, Electron, Tauri or HTML mockups. Use when creating, mocking up or fixing a Mac or "native-feeling" desktop app UI, e.g. "make a mac app", "menu bar utility", "settings window", "сделай macOS-приложение", "по гайдлайнам Apple". To critique existing UI, use macos-design-review.`

- **macos-design-review:** keep the screenshot and "feels native" triggers (they are good and pushy), add the Russian "ревью"/"проверь", and add an exclusion pointing to hig for new UI, so each skill's description contains the branch the other lacks. Suggested ending: `Use even when the user only pastes a Mac screenshot or asks "is this Mac-like enough?". For building new UI, use macos-hig.`
- Keep Russian triggers; they are cheap and distinct branches.

## Prioritized recommendations

Effort: S under an hour, M a few hours, L a day or more.

### R1. Fix the review-checklist severity contradiction (S)

- **What:** rewrite line 3 of `macos-hig/references/review-checklist.md` (or its moved copy) to use S1/S2/S3 as defined in `macos-design-review/references/severity-rubric.md`, drop the "Conventions/Consistency/Polish" groups that are not headings, and state that accessibility is S1 only when it blocks core use.
- **Why:** two skills disagree on severity today; an audit can return different results depending on which text the agent trusted.
- **Context effect:** neutral. Correctness gain.

### R2. Remove audit duplication and trigger overlap (S)

- **What:** in `macos-hig/SKILL.md` delete "Also use it to audit..." from the description (replace with the exclusion pointer) and replace the "Audits" output bullet with one line: for a full audit, call the Skill tool with "macos-design-review". Apply the description edits above to both skills. Remove em-dashes from the hig description.
- **Why:** single owner for audits; fewer double-firing cases; AGENTS.md prose rule.
- **Context effect:** about minus 100 tokens always-loaded, minus 80 on build.

### R3. One rule list, one place (S to M)

- **What:** make `macos-hig/SKILL.md` the stack-neutral single home for the iOS/web-isms (keep the table there). In `swiftui-appkit.md` section 9 and `web-electron-tauri.md` section 8, keep only rows that need stack-specific API or CSS (for example `.listStyle(.insetGrouped)` not on macOS, `fullScreenCover`, `cursor: pointer`) and drop the neutral rows. In `review-checklist.md`, reference the non-negotiables instead of repeating the first ones.
- **Why:** Matt's single-source-of-truth rule; a rule repeated five times is both heavier and over-prominent; edits to a rule should be one-place.
- **Context effect:** about minus 40 lines in each stack file (about minus 0.8k per stack load) and less drift risk.

### R4. Move review-checklist.md into macos-design-review, give hig a short self-check (M)

Superseded if the multi-platform plan below is adopted: then the checklist stays in the platform skill (`macos-hig/references/review-checklist.md`) and only R1 (align its severity wording to the shared rubric) and the short self-check apply.

- **What:** `git mv` the checklist to `macos-design-review/references/review-checklist.md`; update review SKILL.md step 1 to read it from its own folder; in hig step 8 replace the pointer with a 10 to 12 item "before presenting" list (menu bar complete, shortcuts standard, Settings via the Settings scene, resizable window with minimum size, semantic colors, dark mode, accessibility labels, default and cancel buttons, undo). Update the hig docs page, the review docs page and the evals that name the checklist; run `claude plugin validate . --strict`.
- **Why:** the checklist is the review's spine and should be owned by it. Build gets a lighter self-check. Review no longer depends on a path inside another skill, which AGENTS.md discourages.
- **Context effect:** build saves about 2.8k tokens if the agent currently opens the checklist at step 8 (about 2.2k net after the self-check); review is unchanged.

### R5. Slim hig SKILL.md to about 100 lines, add the impact ladder (M)

- **What:** (a) replace the "Non-negotiables" table and the trailing "Reference files" table with one ladder (impact, must-have, anti-pattern, reference to open). (b) In Steps 4 and 5 keep the one-line rule and point to the quick decision table and the section; drop the numeric type scale and the color name list (they live in `foundations.md` and the web tokens). (c) Move pointers inline at the step that needs them, as Matt does, with the file size in brackets ("controls.md, 510 lines") so the agent can budget. (d) Add: "to look up one item, `rg -n '<name>' references/` instead of opening the file".
- **Why:** disclosure by branch; the SKILL.md becomes the steps and the ladder, and details stay behind pointers. It also gives review and build one shared severity vocabulary.
- **Context effect:** from about 16 KB to about 10 to 11 KB, saving about 1.3k tokens on every build and every review.

### R6. Add a command-table extractor to the audit script (M)

- **What:** add `--commands` to `scripts/audit_macos_ui.py` that lists scenes (`WindowGroup`, `Settings`, `MenuBarExtra`...), `CommandMenu`/`CommandGroup` items with `.keyboardShortcut`, `.toolbar` items and `.contextMenu` items, and flags toolbar or context items missing from menus. Emit compact markdown. Reference it from `gathering-evidence.md` step 2 to 3 in place of the four `rg` commands and the hand-built table.
- **Why:** this is the deterministic work (Anthropic: scripts for deterministic work) and the review's spine. ui-ux-pro-max shows that compact script output is how large inputs stay cheap. It also helps build: the same table seeds the decisions file (R7).
- **Context effect:** replaces several file reads (a typical app's scene, commands and toolbar files, about 3 to 6k tokens) with about 0.5k of output.

### R7. Introduce the decisions file and make both skills use it (M)

- **What:** document in hig a step 0 ("if `docs/mac-ui.md` exists, read it; at the end, create or update it") with a 20-line template in `macos-hig/references/` or inline, and in review step 2 ("read it as intent: departures listed there become Questions, the command table is the expected set"). Keep it hand-written by the agent, with sections: archetype and stack, scenes, command table, Settings panes, deliberate departures with reasons, accessibility decisions.
- **Why:** this is the Mac-appropriate form of MASTER.md plus overrides. It persists decisions across sessions, stops re-deriving the menu bar, and lets review tell choice from mistake.
- **Context effect:** adds about 1k tokens when the file exists, saves re-reading code and re-deciding. No cost when absent.

### R8. Split swiftui-appkit.md by branch (M)

- **What:** `swiftui-app-structure.md` (availability, skeletons, windows, about 300 lines) and `swiftui-api-map.md` (commands, toolbars, controls mapping, glass, colors, a11y, pitfalls, about 350 lines), each with its own Contents and a "read when" line. Update the pointers in hig SKILL.md and the evals that mention it. Better still, within the structure file, say "read only the skeleton for your archetype".
- **Why:** the 5 archetype skeletons are a clean branch point. Today a menu bar utility pays for Document and Library skeletons.
- **Context effect:** saves about 3 to 5k on a typical SwiftUI task.

### R9. Measure before splitting the other references (S, then M)

- **What:** run the four hig evals and the three review evals and log which reference files and sections are opened. Only if the rare tails (system shortcut table, Siri/Shortcuts, widgets, Control Center, generative AI, Catalyst, app icons, RTL) are almost never opened, move them to `*-extras.md` files.
- **Why:** Matt's "observed failure" bar; avoids file sprawl and more pointers (each pointer is itself context load).
- **Context effect:** up to 2 to 3k saved per task that needs the main file but not the tail.

### R10. De-duplicate review SKILL.md (S)

- **What:** in step 4 replace the S1/S2/S3 example lists with a link to the rubric; keep the one-line definitions. Align the 8 passes to the checklist section names in the same order. Add a compact "Not verified" rule only once.
- **Why:** the examples exist in the rubric verbatim.
- **Context effect:** about minus 0.3k per review.

### R11. Improve the structure of references for lookups (S)

- **What:** ensure the standard-menus and shortcut tables are one row per line with the key in the first cell, and state this in each Contents block or in SKILL.md, so `rg -n` works. No new files.
- **Why:** gives most of what a search index would, at zero maintenance.
- **Context effect:** a lookup costs about 200 tokens instead of a full-file read of about 10k.

## Don't do

- **No CSV or BM25 engine** for menus, shortcuts, colors or controls. The corpus is small and exact-match, and a row format loses rationale and HIG provenance.
- **No generated design system** and no mandatory "run the script, then build" first step. On the Mac the system supplies color, type and chrome. A palette generator would push agents toward hard-coded hex.
- **Do not copy ui-ux-pro-max's inline rule catalog** (about 250 rule IDs in a 658-line SKILL.md), its triplicated rule sources with a sync step, or its roughly 1,000-character keyword description.
- **Do not copy its ladder order** (touch and 44 pt targets at priority 2). On the Mac, commands and keyboard and accessibility lead.
- **No `pages/` override folder** and timestamped generated markdown; one hand-written decisions file is enough.
- **No router skill and no separate web/Electron skill yet.** Each new model-invoked skill adds permanent description load and a trigger collision, and we have no observed failure that needs them. Revisit on the triggers listed above.
- **No merging** of windows-and-navigation with menus-and-input, or any other references; that makes the largest files larger. If anything, split by branch.
- **No splitting of rare tails without eval data** (R9).
- **No copy of Apple's HIG text** into new files while restructuring; keep paraphrase and the `<!-- HIG: page -->` marker per section.
- **No negation-heavy rewriting** ("never do X"). State the Mac behavior to produce, as Matt advises. The "Instead of" tables are fine because each row names the positive replacement.
- **No new rules while trimming.** This is reorganization; any new guidance needs an observed failure first.

## Planning for iOS and web

Context: the family's main use is building native macOS apps (SwiftUI/AppKit first, web/Electron secondary). iOS guidelines come next, then websites.

### 1. One platform-agnostic review skill, or one per platform?

**Recommend one `design-review` skill plus a review contract in each platform skill.**

- **Reasons:**
  - The review sequence is the same on every platform: scope, gather evidence, run passes, judge severity, write the report, offer fixes. Matt's split criteria say split by sequence or by distinct trigger word; a platform is neither. Three review skills would carry three copies of the same 100-line procedure and the same calibration rules ("report only what you can see", "one finding, one problem", Questions versus findings), which is the duplication writing-for-agents warns about.
  - Always-loaded cost: three review descriptions (about 150 tokens each, with overlapping triggers like "review my UI") versus one. Three also collide with each other and with hig skills on "audit".
  - Users say "review this screen" without naming the platform. One skill can detect it from the input (Swift plus `NSWindow` versus UIKit versus HTML) and load the right guideline.
- **Split of responsibilities:**
  - `design-review` owns the process, the report template, severity levels S1/S2/S3 with their definitions, boundary cases, Questions versus findings, confidence, and the generic parts of evidence gathering (screenshots, written specs, Figma, running app via computer use).
  - Each platform skill (`macos-hig`, later `ios-hig`, `web-ui`) owns, in `references/`: the review checklist, a short `review-notes.md` with its severity examples (the per-area table that is macOS-specific today), platform evidence recipes (for macOS: `.commands`, scenes, menu bar via `app_menu`, inactive window; for iOS: simulator tools, Dynamic Type, safe areas; for web: browser tools, viewport sweep, Lighthouse), and the audit script.
  - Step 1 of `design-review` becomes: detect the platform, then call the Skill tool with the matching skill, then read its `review-checklist.md` and `review-notes.md`. If a review spans platforms (a Mac app plus its marketing site), call the Skill tool once per platform and run the passes separately.
- **Cost of this plan:** `design-review` must stay stable as a contract. State it in the platform skills' docs: each platform skill must provide `references/review-checklist.md` and `references/review-notes.md` and say so in its SKILL.md. Add an eval per platform when it arrives.
- **When one-per-platform would win:** if platform reviews diverge in procedure (for example web needs automated Lighthouse and viewport sweeps as the main method, not a per-input recipe). Not the case today; the divergence is in evidence and examples, which live in the platform skills.

### 2. What in macos-hig is platform-neutral, what is macOS-specific

Platform-neutral (candidates for a shared home later):

- **Review rubric core:** severity definitions, boundary cases ("accessibility floors at S2", "data loss raises severity", "frequency matters"), Questions versus findings, confidence, report template, calibration rules. Already in `macos-design-review`; makes the move to `design-review` trivial. The per-area example table is platform-specific and goes to `review-notes.md`.
- **Generic evidence methods** in `gathering-evidence.md`: screenshots (state, appearance, what is not verifiable), Figma, written specs, asking for missing evidence. The SwiftUI/AppKit code and running-app sections are macOS-specific.
- **Accessibility basics** (keyboard reachability, labels, contrast 4.5:1, no meaning by color alone, Reduce Motion): principles shared across Apple platforms and web, with different APIs and thresholds. Keep each platform's own section; do not centralize until two platforms exist.
- **Writing and capitalization, inclusion, privacy** sections of `foundations.md` (lines 391-499): mostly Apple-wide (title case for buttons, sentence case labels, permission requests in context). They will be shared between macOS and iOS and partly with web.
- **State design** (empty, loading, error, undo), **onboarding minimalism**, **feedback and status**, **sharing**, **iCloud**, **Siri and App Intents**: Apple-wide, with small platform differences.
- **Liquid Glass, SF Symbols, system color semantics, text style names:** Apple-wide concepts. Sizes and APIs differ per platform (13 pt body on Mac, 17 pt on iOS), so tables stay per platform.
- **The workflow skeleton** (pin down stack and archetype, inventory commands or actions, lay out regions, choose controls, apply foundations, design states, accessibility, review): neutral in shape.

Must stay macOS-specific:

- Menu bar, shortcuts, Dock menus, menu bar extras, Settings scene, windows and window states, sidebars, inspectors, panels, full screen, pointer styles, drag and drop to the Finder, Full Keyboard Access, touch-display Macs, `swiftui-appkit.md`, the Mac type scale and control sizes, the audit script's rules, the macOS-specific archetype table and non-negotiables.

Extraction plan: do not create a shared skill yet. When `ios-hig` starts, move the Apple-wide material (writing and capitalization, inclusion, privacy, state patterns, Liquid Glass concepts, SF Symbols) into a model-invoked, all-reference skill `apple-hig-core` that both platform skills reach through the Skill tool (Matt's mechanics: shared reference lives in a model-invoked reference skill). Until then keep the content in `macos-hig` but in separable sections, each already carrying its `<!-- HIG: page -->` marker, and tag the neutral ones in the Contents with "(shared)" to make the later move mechanical. Splitting now would pay description load for a skill with one consumer.

### 3. Naming so we do not rename later

- **Review:** `design-review` (platform-agnostic). Renaming `macos-design-review` costs a docs page, an `agents/openai.yaml`, README lines, evals and the plugin manifest, so do it now, before the family grows and before users build habits. If it has already shipped to users who invoke it by name, keep `macos-design-review` for one release as a thin pointer skill whose description says "renamed to design-review", then delete it; do not keep two full skills.
- **Guidelines:** `macos-hig` (as is), `ios-hig` (and `ipados-hig` only if iPad diverges enough, otherwise fold into `ios-hig`), and for websites `web-ui` rather than `web-hig`, because the web has no single HIG and "hig" in the name would mislead. Pattern: `<platform>-<kind>`; avoid names with "design" in guideline skills so they do not collide with `design-review` or with unrelated installed skills (`macos-design`, `frontend-design`, `hallmark` exist in many setups; check `harness-name-collisions` risk before choosing `web-ui`).
- **Shared:** `apple-hig-core` when needed (not before).
- **Folder:** keep everything in `skills/design/`. The bucket name is already platform-neutral.
- **Descriptions** name the platform in the first words ("Design and build native macOS app UI...") so the leading word does the triggering, and each ends with a one-line pointer to `design-review` for critique requests.

### 4. Where should the web/Electron/Tauri reference live?

**Keep `web-electron-tauri.md` inside `macos-hig` for now**, and re-scope its name only if the content splits.

- **Why it stays:** its job is "make web tech look and behave like a Mac app": macOS token values, traffic-light chrome, native menus, Mac shortcuts, cursor and selection defaults. The values and rules are macOS-specific; none of them would help a normal website. Triggers also differ: an Electron Mac app task says "Mac" and reaches `macos-hig`; a website task does not.
- **What the future `web-ui` skill will own:** responsive layout, web accessibility (ARIA, focus management, skip links), performance and CLS, browser support. These do not belong in `macos-hig` and are absent from it today.
- **Split inside the file when `web-ui` exists:** native surfaces and Electron/Tauri main-process wiring (sections 1, 2, 4, 7) stay mac-specific. Generic CSS mechanics that are not Mac values (focus-ring recipes, scroll behavior, general component accessibility) move to `web-ui`, with the Mac file pointing to it via the Skill tool. Trigger to do this: the web skill exists and more than about a third of this file duplicates it, or an eval shows web guidance contradicting the Mac recipe.
- **Reconsider earlier** only if Electron/Tauri work grows its own sequence (packaging, signing, notarization, auto-update), which would justify a separate `electron-tauri-app` skill with its own trigger words.

### Effect on the recommendations above

- R4 is replaced by: keep the checklist in the platform skill, give it a stable name and contract, align severity wording (R1), add the short self-check to hig step 8.
- R2 and R10 apply unchanged, with the rename (`design-review`) done in the same PR.
- R5 gains one line: the ladder rows use the shared category names (commands, structure, controls, presentation, visuals, states, accessibility) so they can map across platforms; row content stays macOS-specific.
- New small item: add "(shared)" tags in Contents of `foundations.md` and `patterns.md` (S), and a "platform skill contract" paragraph in AGENTS.md (S).

## Suggested order of work

1. R1, R2, R10, R11 (small, safe, remove contradictions and duplication).
2. R3, R4, R5 (one PR: restructure ownership and slim SKILL.md; update docs pages, evals and plugin validation).
3. R6, R7 (new capability: extractor and decisions file).
4. R8, then R9 (splits, evidence first).
