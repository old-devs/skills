---
name: apple-hig-core
description: Apple-wide design foundations shared by the Apple platform skills (macos-hig, ios-hig), condensed from Apple's Human Interface Guidelines. Covers writing and capitalization for UI text, inclusion and right-to-left layout, privacy and permission principles, SF Symbols, Liquid Glass and materials concepts, state and feedback principles (feedback, loading, onboarding, entering data, undo), sharing and collaboration, iCloud, App Intents, App Shortcuts and Siri, and charts. Loaded by macos-hig and ios-hig; use it directly for platform-independent questions about these topics on Apple platforms, e.g. "how should I word a permission purpose string", "which SF Symbol rendering mode", "when does Liquid Glass belong in an app". For building or designing a specific app, use macos-hig or ios-hig instead.
---

# Apple HIG core

Design rules that hold on every Apple platform, so the platform skills don't repeat them. This skill states the principle; the platform skill states the platform's sizes, APIs, menu or toolbar placements and behaviors.

## How platform skills use it

Platform skills call the Skill tool with "apple-hig-core" when a task touches one of the topics below, then open the one reference file that matches. When a platform skill and this skill disagree, the platform skill wins: it knows the device. Where a fact differs by platform in a single detail, the reference file carries it as a short "Mac:" or "iOS/iPadOS:" bullet.

To look up one item (a symbol, a rule, an API), search instead of reading a whole file: `rg -n '<name>' references/`.

## What is inside

| Topic | Reference file |
|---|---|
| Voice and tone, labels, errors, empty states, capitalization and ellipsis principles, alert button wording, inclusive language, right-to-left layout | `references/writing-and-inclusion.md` |
| Requesting access, purpose strings, pre-permission views, tracking, location button, protecting data | `references/privacy-and-permissions.md` |
| Interface icons, standard symbols per action, rendering modes, weights, variants, animations, custom symbols | `references/sf-symbols.md` |
| Liquid Glass versus content layer, glass variants and tint, standard materials, vibrancy | `references/materials-and-liquid-glass.md` |
| Feedback, loading and progress, onboarding, entering data, undo and redo | `references/states-and-feedback.md` |
| Sharing and collaboration, iCloud, App Intents, App Shortcuts, Siri, charts | `references/system-integration.md` |

Each file opens with a purpose line and a Contents list, and each section ends with an `<!-- HIG: page -->` comment naming the Apple page it paraphrases.

## What is not inside

Platform specifics stay in the platform skills: type scales and control sizes, window and navigation structure, menu bar and toolbar placement, app icons, Settings, notifications, help, widgets, Mac Catalyst and similar. Accessibility, color and motion values are platform-tuned and live there too.

## Rules

- Apply a principle here, then check the platform skill for the number, API or placement that implements it.
- API names are given for SwiftUI first; the platform skills add AppKit and UIKit equivalents.
- Guidance is paraphrased from the HIG. Lines marked "(not in HIG)" are conventions, not spec.
