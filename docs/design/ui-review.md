## What it does

`ui-review` reviews an app's interface against its platform's guidelines (Apple's Human Interface Guidelines for macOS, iOS and iPadOS today; it detects the platform and loads macos-hig or ios-hig) and returns a short, prioritized report: blockers first, each finding tied to evidence, a HIG rule, the consequence for Mac users, and a concrete fix. It reviews SwiftUI or AppKit code, screenshots, a running app, Figma frames, HTML/Electron/Tauri mockups or a written spec.

The review reports only what it can see. Anything the input can't show (the menu bar in a screenshot set, behavior in a Figma file) goes to a "Not verified" section with the evidence that would settle it, instead of turning into a guessed finding. Findings are therefore fewer than a checklist dump, and each one holds up.

## When to reach for it

Type `/ui-review`, or the agent reaches for it automatically when a task fits.

Reach for it before a release, when an app "doesn't feel like a Mac app" or "doesn't feel like an iPhone app" and you want to know why, or when you inherit a UI built for another platform. To build new UI instead, use [macos-hig](https://github.com/old-devs/skills/blob/main/docs/design/macos-hig.md) or [ios-hig](https://github.com/old-devs/skills/blob/main/docs/design/ios-hig.md).

## Severity

| Level | Meaning |
|---|---|
| S1 Blocker | Breaks a platform convention people rely on, blocks keyboard, VoiceOver or Dynamic Type users, or risks losing work |
| S2 Major | Visibly non-native or inconsistent, with a workaround |
| S3 Minor | Polish: wording, capitalization, spacing |

Deliberate departures (a game, an immersive media view, a custom canvas) are raised as questions rather than findings.

## Common questions

**Will it change my code?**
Not unless you ask. A review ends with a fix plan and an offer to apply it. If the request says "check and rewrite", it writes the fixed files next to the originals.

**Can it check things like dark mode or keyboard navigation from code alone?**
Partly. Code shows hard-coded colors and missing shortcuts. Contrast and rendering are marked "likely" until a screenshot or a run of the app confirms them.

## It's working if

- The report opens with a verdict and a handful of S1 and S2 findings, not dozens of equal-weight notes.
- Every finding names a place (file and line, screenshot region, screen) and a fix you could apply today.
- The "Not verified" section tells you exactly which screenshots or files to send next.

## Where it fits

A standalone you run on demand. It loads the platform's guideline skill, [macos-hig](https://github.com/old-devs/skills/blob/main/docs/design/macos-hig.md) or [ios-hig](https://github.com/old-devs/skills/blob/main/docs/design/ios-hig.md), for the rules, so a fix plan it produces can be handed straight back to that skill to implement.
