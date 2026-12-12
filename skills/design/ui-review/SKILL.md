---
name: ui-review
description: Review an app's interface against its platform's design guidelines and return a prioritized, evidence-backed report with concrete fixes. Today it covers native macOS apps (SwiftUI, AppKit, Electron, Tauri) and iPhone and iPad apps (SwiftUI, UIKit, React Native, Flutter, PWA) by Apple's Human Interface Guidelines, and it reviews code, screenshots, a running app, Figma frames, HTML mockups or a written UI spec. Use it whenever the user asks to review, audit, critique or sanity-check the design or UX of an app, asks whether a UI follows the HIG or "feels native", wants a pre-release design pass, or pastes a screenshot and asks what's wrong, e.g. "review my settings window", "is this mac-like enough?", "does this iPhone screen follow the HIG?". Requests in any language count. To build new UI, use the platform's guideline skill (macos-hig, ios-hig) instead.
---

# UI review

Review an interface the way an experienced platform designer would: find what breaks the platform's conventions, explain why it matters to the people who use that platform every day, and give a fix concrete enough to apply. The guidelines live in the platform skills (today `macos-hig` and `ios-hig`). This skill owns the review discipline: scope, evidence, severity and the report.

A good review is **evidence-backed** (every finding points at something visible in the input), **prioritized** (the few things that break platform habits come before polish) and **actionable** (each finding has a fix, in code when the input is code). Forty equal-weight nitpicks, or problems the reviewer can't actually see, are worse than no review.

## Workflow

### 1. Detect the platform and load its guidelines

Decide the platform from the input, then call the Skill tool with its guideline skill:

| Signals in the input | Platform | Skill |
|---|---|---|
| `NSWindow`, `NSApplication`, `MenuBarExtra`, `.commands`, `Settings` scene, macOS deployment target; Electron or Tauri desktop apps; screenshots of Mac windows | macOS | "macos-hig" |
| `UIKit`, `UIApplication`, `UIViewController`, `TabView` with `Tab`, `.navigationBarTitleDisplayMode`, `.sheet` with detents, an iOS or iPadOS deployment target; React Native, Expo or Flutter mobile apps; mobile web or PWA; screenshots of iPhone or iPad screens | iOS and iPadOS | "ios-hig" |

A multiplatform SwiftUI codebase is reviewed per platform it ships on. Then:

1. Call the Skill tool with the platform's skill.
2. Read that skill's `references/review-checklist.md` (the passes, item by item) and `references/review-notes.md` (severity examples, usual questions, and evidence recipes for each input type). Open other references of the platform skill only when a pass needs the exact rule; search them with `rg -n`.

If the input is for a platform no installed guideline skill covers, say so and review only against the platform-neutral parts of this skill (evidence, severity, report), labelled as such. If a review spans platforms, load each platform skill and run the passes separately.

### 2. Establish scope, intent and evidence

- **Scope:** what is under review (whole app, one window, one flow), the stack, the archetype, and the minimum OS version. Ask only if the input can't tell you.
- **Intent:** if the project has a decisions file (`docs/mac-ui.md` for Mac apps, `docs/ios-ui.md` for iPhone and iPad apps), read it. Departures it lists are intent: raise them as questions, not findings. Its command or actions table is the expected set.
- **Evidence:** follow the platform's recipes for each input type, and the general rules in `references/gathering-evidence.md`. Audit scripts and checklists produce candidates; confirm each one against the input before reporting it.

### 3. Run the passes in order

Earlier passes find the expensive problems: **structure, commands, controls, presentation, visuals, states, accessibility and input, archetype specifics.** These category names are shared with the platform skills' checklists and impact ladders. For a large app, split the passes across subagents, each started with a fresh context window and given the inputs plus its checklist sections; merge and de-duplicate their findings yourself.

### 4. Judge severity

Use `references/severity-rubric.md`: S1 blocker, S2 major, S3 minor, with boundary cases, questions versus findings, and confidence. Use the platform's `review-notes.md` for concrete examples per area.

### 5. Write the report

One finding per distinct problem; merge repeats into one finding that lists every location.

```markdown
# <Platform> UI review: <subject>

**Scope:** <what was reviewed, inputs, stack, archetype, OS target>
**Verdict:** <2-3 sentences: overall nativeness, the biggest risk, counts by severity>

## S1 Blockers
1. **<Short title>**
   - Where: <file:line / screenshot + region / screen name>
   - Rule: <the guideline in one line> (HIG: <page>)
   - Why it matters: <the consequence for people on this platform>
   - Fix: <concrete change; code for code inputs>

## S2 Major
## S3 Minor
## Questions
<deliberate-looking departures to confirm, including those from the decisions file>
## What already works
<3-6 patterns to keep, so fixes don't regress them>
## Not verified
<checklist areas the inputs couldn't show, and the evidence that would settle each>
## Fix plan
<ordered steps, grouping findings that share a fix>
```

Write the report in the user's language; keep API names, menu titles and guideline page names in English.

### 6. Offer the fix, then apply it if asked

A review request is not a request to change code. End by offering to apply the fix plan. If the user asked for both ("check and rewrite"), apply the fixes after the report following the platform skill, save rewritten files next to the originals unless told otherwise, and update the decisions file.

## Calibration

- **Report only what you can see.** If the menu bar isn't in the screenshots, don't claim it is missing: list it under "Not verified" with the evidence that would settle it.
- **Cite the rule, not your taste.** A finding without a guideline or a concrete usability consequence is a suggestion at most; label it so or drop it.
- **One finding, one problem.** "Settings uses a sheet, has OK/Apply and uses switches" is three findings with three fixes.
- **Prefer the system fix:** the standard component (Settings scene, system toolbar, `Table`, semantic colors) over a custom imitation.
- **Respect the OS minimum:** don't recommend newer APIs without an availability fallback.
