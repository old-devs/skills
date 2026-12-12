## What it does

`ios-hig` makes the agent design and build iPhone and iPad apps the way Apple's Human Interface Guidelines describe them: a few destinations in a tab bar, hierarchy in navigation stacks with working swipe back, sidebars and split views on iPad, sheets with detents, system controls, Dynamic Type everywhere, safe areas, 44×44 pt touch targets and semantic colors. Native SwiftUI and UIKit come first; React Native/Expo, Flutter and HTML/PWA have their own guide.

The skill maps destinations and actions before drawing screens. Top-level sections become tabs, deeper levels become navigation pushes, and every action gets one deliberate home (navigation bar, toolbar, content, context menu or swipe action) plus a keyboard shortcut on iPad. That map is what separates an iOS app from a website or an Android app wearing iOS icons.

## When to reach for it

Type `/ios-hig`, or the agent reaches for it automatically when a task fits.

Reach for it when you build or mock up an iPhone or iPad app, a screen, a settings view, a widget or a Live Activity, or when an app should "feel native on iPhone". For a critique of an interface that already exists, use [ui-review](https://github.com/old-devs/skills/blob/main/docs/design/ui-review.md) instead.

## Archetypes

| Archetype | Structure |
|---|---|
| Tab-based (Music, Photos) | Tab bar with 3-5 destinations, a navigation stack per tab, a sidebar on iPad |
| Hierarchical (Settings, Mail) | Navigation stack on iPhone, split view with two or three columns on iPad |
| Document-based (Files, Pages) | System document browser, autosave, document toolbar |
| Single-screen utility (Calculator, Weather) | One primary view, secondary info in sheets |
| Immersive (Camera, games, video) | Full screen with chrome that hides and returns |

## What's inside

A short SKILL.md with the workflow, a self-check, an impact ladder and the one list of Android, web and Mac habits to avoid. Reference files load only when a step needs them: navigation and structure (tab bars, navigation, sidebars, sheets, alerts, iPad windows and menu bar), controls, visual foundations (the Dynamic Type table, layout and safe areas, colors, Liquid Glass, app icons), input and system features (gestures, haptics, keyboard, pointer, Pencil, widgets, Live Activities, notifications), app-level patterns, a SwiftUI app-structure guide with one skeleton per archetype, a SwiftUI/UIKit API map checked against Apple's documentation, and a guide for React Native/Expo, Flutter and HTML/PWA. `scripts/audit_ios_ui.py` lints Swift, React Native, Dart and web code for the usual mistakes (fixed font sizes, disabled font scaling, small targets, custom back buttons, Mac APIs on iOS).

## Decisions file

The skill keeps the project's UI decisions in `docs/ios-ui.md`: archetype, tabs and stacks, the iPad adaptation, the actions table, presentation choices, permissions and deliberate departures from the HIG. The next session reads it instead of re-deciding, and ui-review treats the listed departures as intent.

## Common questions

**Does it cover iPad?**
Yes. Universal apps are the default: regular width gets a sidebar or split view, keyboard shortcuts appear in the iPadOS menu bar, and custom controls get pointer hover effects.

**Can I use it with React Native or Flutter?**
Yes. The cross-platform guide says which parts must come from native or Cupertino components (navigation, tab bar, sheets, alerts, date pickers) so large titles, swipe back and Liquid Glass work, and how to keep Dynamic Type on.

## It's working if

- New apps get a tab bar or a sidebar, never a hamburger drawer, and swipe back works on every pushed screen.
- Text grows with Dynamic Type and nothing important clips at the largest sizes.
- Universal apps look designed for iPad, not stretched from iPhone.
- Permissions are requested at the moment a feature needs them.

## Where it fits

A reach-for-it-anytime standalone for building iPhone and iPad UI, the sibling of [macos-hig](https://github.com/old-devs/skills/blob/main/docs/design/macos-hig.md). Both load [apple-hig-core](https://github.com/old-devs/skills/blob/main/docs/design/apple-hig-core.md) for Apple-wide rules, and [ui-review](https://github.com/old-devs/skills/blob/main/docs/design/ui-review.md) loads it to judge existing iOS interfaces.
