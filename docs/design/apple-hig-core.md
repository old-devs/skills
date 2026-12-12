## What it does

`apple-hig-core` holds the design guidance that is the same on every Apple platform: writing and capitalization for interface text, inclusion, privacy and permission principles, SF Symbols, Liquid Glass and materials concepts, state and feedback principles (feedback, loading, onboarding, entering data, undo), sharing, iCloud, App Intents and Siri, and charts.

It is a reference skill. The platform skills (`macos-hig`, `ios-hig`) keep everything that differs per platform (sizes, APIs, placements) and load this skill for the shared rules, so a rule about writing button titles or asking for permission lives in one place instead of two.

## When to reach for it

Type `/apple-hig-core`, or the agent reaches for it automatically when a task fits.

Reach for it for platform-independent questions about these topics, such as how to word an alert, which SF Symbol rendering mode to use, or when to ask for location access. To build or review a specific app, use [macos-hig](https://github.com/old-devs/skills/blob/main/docs/design/macos-hig.md), [ios-hig](https://github.com/old-devs/skills/blob/main/docs/design/ios-hig.md) or [ui-review](https://github.com/old-devs/skills/blob/main/docs/design/ui-review.md); they load this skill themselves.

## It's working if

- Interface text reads the same way on Mac and iPhone versions of an app: title case for buttons and menus, sentence case for labels and messages.
- Permission requests come with a clear purpose and at the moment of need, on every platform.

## Where it fits

The shared layer under the platform guideline skills. When the platform skill and this skill disagree, the platform skill wins.
