## What it does

`macos-hig` makes the agent design and build Mac app interfaces the way Apple's Human Interface Guidelines describe them: a resizable window with a sidebar and toolbar, a complete menu bar with standard shortcuts, a Settings window on Command-comma, system controls, semantic colors and system text styles. Native SwiftUI and AppKit come first; Electron, Tauri and HTML mockups are a secondary path with their own guide.

The skill works command-first. Before any layout, the agent lists every action the app supports and places each one in the menu bar, then decides which few also earn a toolbar button, a context-menu entry or a shortcut. That order is what separates a Mac app from an iPhone app in a window: on the Mac, the menu bar is the catalog of everything the app can do.

## When to reach for it

Type `/macos-hig`, or the agent reaches for it automatically when a task fits.

Reach for it when you build or mock up a Mac app, a menu bar utility, a settings window, or anything that should "feel native on macOS". For a critique of an interface that already exists, use [design-review](https://github.com/old-devs/skills/blob/main/docs/design/design-review.md) instead.

## Archetypes

The first decision is the app's archetype, because it fixes the window and scene structure:

| Archetype | Structure |
|---|---|
| Library or viewer (Mail, Notes) | Sidebar, content list, detail, optional inspector |
| Document-based (Pages, Preview) | One window per document, autosave and versions |
| Editor or pro tool (Xcode) | Document or library structure plus inspector and panels |
| Menu bar utility | Menu bar extra that shows a menu, a Settings window, usually no Dock icon |
| Single-purpose utility (Calculator) | One small window, still with a full menu bar |

## What's inside

A short SKILL.md with the workflow, an impact ladder and the one list of iOS and web habits to avoid. Reference files load only when a step needs them, and single items are found with `rg` instead of reading whole files: windows and navigation, the menu bar and keyboard (every standard menu item with its shortcut, one per row), controls, visual foundations (type scale, system colors, Liquid Glass, motion), app-level patterns, a SwiftUI app-structure guide with one skeleton per archetype, a SwiftUI/AppKit API map checked against the macOS 27 SDK, and a guide for Electron, Tauri and HTML mockups. `scripts/audit_macos_ui.py` lints Swift and CSS for iOS and web habits, and its `--commands` mode prints the menu commands, shortcuts and toolbar items with a parity check.

## Decisions file

The skill keeps the project's UI decisions in `docs/mac-ui.md`: archetype, scenes, the command table, Settings panes and deliberate departures from the HIG. The next session reads it instead of re-deciding, and design-review treats the listed departures as intent.

## Common questions

**Does it work for Electron or Tauri apps?**
Yes. The web guide covers which parts must stay native (application menu, context menus, dialogs, title bar style, vibrancy) and gives CSS tokens for everything drawn in the page.

**Which macOS version does it target?**
The current design (macOS 26 and later, Liquid Glass), with `#available` fallbacks for apps that still support macOS 14 and 15.

## It's working if

- The first thing the agent produces for a new app is a menu bar table, not a screen.
- Generated apps open Settings with Command-comma, and every toolbar button also exists as a menu command.
- Body text is 13 pt and colors come from the system, so Dark Mode works without extra code.
- Navigation is a sidebar rather than tabs at the bottom or a hamburger menu.

## Where it fits

A reach-for-it-anytime standalone for building Mac UI. Its sibling [design-review](https://github.com/old-devs/skills/blob/main/docs/design/design-review.md) loads it to judge existing Mac interfaces, so the two always share one set of rules. The project's decisions file, `docs/mac-ui.md`, carries choices from one session to the next and tells a review which departures are deliberate.
