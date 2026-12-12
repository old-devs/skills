---
name: macos-hig
description: Design and build native macOS app interfaces that follow Apple's Human Interface Guidelines (macOS 26 and later, Liquid Glass), with SwiftUI and AppKit first and Electron, Tauri or HTML mockups as a secondary path. Covers window structure, sidebars, toolbars, the menu bar and keyboard shortcuts, Settings windows, menu bar extras, controls, typography, color, Dark Mode and accessibility. Use it whenever the user wants to create, design, mock up or extend the UI of a Mac app, menu bar utility or "native-feeling" desktop app, even without mentioning the HIG, e.g. "make a mac app for X", "SwiftUI app for macOS", "add a settings window", "make it feel native on Mac". Requests in any language count. To critique or audit an existing UI, use ui-review instead.
---

# macOS Human Interface Guidelines

Build Mac apps that feel like they belong on the Mac: a resizable window with a sidebar and toolbar, a complete menu bar, keyboard shortcuts for everything, system controls and colors, and a calm, dense, precise layout. A Mac app is neither a big iPhone app nor a website in a frame. People run several apps at once, work for hours with a keyboard and a pointer, and expect every app to behave the same way, so consistency matters more than visual flourish.

The guidance is condensed from Apple's HIG (December 2026 edition: macOS 26 and later, Liquid Glass, touch-display Macs). Native SwiftUI/AppKit is the primary path. Reference files hold the detail; open the one a step points to. To look up a single item (a menu item, a shortcut, a color, an API), search instead of reading a whole file: `rg -n '<name>' references/`.

## What the Mac is for

- **Large, often multiple displays:** show more with fewer nested levels and fewer modal steps (sidebar + content + inspector rather than drill-down). Keep Mac density: 13 pt body text, compact controls (28×28 pt default, 20×20 pt minimum hit area).
- **Windows people control:** resizable, movable, tabbable, full screen; restore their state on relaunch.
- **The menu bar is the command catalog:** every command lives in a menu; toolbars and context menus are shortcuts to a subset.
- **Keyboard first, precise pointer second, touch third:** standard shortcuts, full keyboard access, hover, right-click, drag and drop. On touch-display Macs enlarge hit targets, not controls.
- **Many apps at once:** respect key/main/inactive window states, the system appearance and the accent color; never steal focus.
- **Personalization:** customizable toolbar, hideable sidebar and inspector, remembered choices.

## Workflow

### 0. Read the decisions file

If the project has `docs/mac-ui.md`, read it first: it records the archetype, scenes, command table, Settings panes and deliberate departures from the HIG decided in earlier sessions. Follow it unless the user changes course. At the end of the task, create or update it from `references/decisions-template.md` (about 40 lines), so the next session and ui-review start from the same decisions.

### 1. Pin down the stack and the archetype

**Stack:** SwiftUI for new native apps, AppKit through `NSViewRepresentable`/`NSApplicationDelegateAdaptor` where SwiftUI falls short; keep AppKit in AppKit codebases. Electron, Tauri or HTML mockups: read `references/web-electron-tauri.md` (about 600 lines) before writing CSS.

**Archetype** decides the scene and window structure:

| Archetype | Examples | Structure |
|---|---|---|
| Library or viewer | Mail, Notes, Music | `NavigationSplitView` (sidebar, list, detail), toolbar with search, optional inspector, multiple windows |
| Document-based | Pages, TextEdit | `DocumentGroup`, one window per document, autosave and versions, document commands in File |
| Editor or pro tool | Xcode, Keynote | Document or library structure plus inspector, panels for repeated tools, customizable toolbar, many shortcuts |
| Menu bar utility | clipboard managers, timers | `MenuBarExtra` showing a menu, a Settings window, usually no Dock icon (`LSUIElement`) |
| Single-purpose utility | Calculator | One small window, no sidebar, still a full menu bar |

For SwiftUI code, open `references/swiftui-app-structure.md` and read only the skeleton for your archetype. Every archetype gets About, Settings (`Settings` scene, ⌘,) when there is anything to configure, and Help.

### 2. Inventory the commands before drawing anything

List every action the app supports, then place each one:

1. **Menu bar, all of them:** standard menus in standard order (App, File, Edit, Format, View, app menus, Window, Help), title-case verb titles, "…" when more input follows.
2. **Shortcuts** for frequent commands: standard shortcuts for standard commands, never reassigned; ⌘-based; modifiers shown as ⌃⌥⇧⌘.
3. **Toolbar:** only the few most-used commands of that window.
4. **Context menus:** the commands for the clicked object, short, same titles as the menu bar.

The complete standard menus with item order and shortcuts are in `references/menus-and-input.md` (about 750 lines; search it). Implementation: `references/swiftui-api-map.md`, section Commands. The command table is the spec of the app: put it in the decisions file.

### 3. Lay out the window

Regions: frame (title bar and toolbar), leading sidebar for navigation, content, trailing inspector for the selection. Title the window with the document or context name, not the app name. Use a system toolbar with SF Symbols: navigation leading, actions trailing, search at the trailing end, at most one prominent item, customizable when commands are many. Choose a default size that fits the content, a minimum size that keeps panes and toolbar usable, and collapse the sidebar when the window narrows. Pick the presentation by job: sheet for a short task tied to one window, popover for transient options anchored to a control, panel for tools used repeatedly, alert only for consequential decisions, a new window for independent content. Details and the decision table: `references/windows-and-navigation.md` (about 530 lines).

### 4. Choose controls by meaning

Use system controls; they adapt to appearance, accent, accessibility, window state and Liquid Glass. The decision table "need → control" opens `references/controls.md` (about 520 lines). The usual traps: checkboxes for settings (switches only for emphasized group settings, mini switches in grouped forms), pop-up buttons beyond five options, a tab view (not a segmented control) to switch the main view, sortable resizable tables, labels in sentence case with a colon, buttons and menus in title case.

### 5. Apply the visual foundations

System text styles (Body 13 pt, nothing under 10 pt, no Dynamic Type on Mac), semantic colors only, Dark Mode always, Liquid Glass only on the navigation and control layer (never on content), SF Symbols matched to text weight, monospaced digits for values that update or align. Type scale, color values, Mac materials, app icons and motion: `references/foundations.md` (about 380 lines). Apple-wide rules (writing, SF Symbols, Liquid Glass concepts, privacy) come from calling the Skill tool with "apple-hig-core".

### 6. Design states and feedback

Plan empty, loading, error, selection and inactive-window states from the start. No splash screens; show content fast and keep the main thread free. Validate inline; errors name the cause and the fix. Undo for every edit and deletion instead of "Are you sure?" alerts. Restore state on relaunch. Settings, documents, notifications, help, printing and Mac sharing: `references/patterns.md` (about 490 lines). Apple-wide rules (states and feedback, onboarding, entering data, undo, sharing) come from calling the Skill tool with "apple-hig-core".

### 7. Accessibility and keyboard

Every control is reachable by Tab with a visible focus ring; Return triggers the default button and Esc cancels; icon-only controls carry an accessibility label and a `.help` tooltip; honor Reduce Motion, Reduce Transparency, Increase Contrast and Differentiate Without Color; contrast at least 4.5:1 for text up to 17 pt.

### 8. Self-check before presenting

Confirm each line, or say why it doesn't apply:

- [ ] Every command is in the menu bar with standard placement and shortcuts; toolbar and context items also exist as menu commands.
- [ ] App menu has About, Settings… (⌘,) when configurable, Hide, Quit; Window and Help menus exist.
- [ ] Navigation is a sidebar (or the archetype's structure), not tabs at the bottom or a hamburger menu.
- [ ] The window is resizable with a minimum size, titled by its content, and restores its state.
- [ ] Controls follow the decision table; default and cancel buttons respond to Return and Esc; destructive actions are never default.
- [ ] Text uses system styles (13 pt body, nothing under 10 pt); colors are semantic; Dark Mode works.
- [ ] Glass and materials sit only on bars, sidebars, popovers and menus.
- [ ] Empty, loading and error states exist; edits and deletions can be undone.
- [ ] Icon-only controls have tooltips and accessibility labels; everything works by keyboard.
- [ ] `docs/mac-ui.md` is created or updated.

For code, run `python3 scripts/audit_macos_ui.py <src>` (heuristic lint; findings are hints to verify) and `python3 scripts/audit_macos_ui.py --commands <src>` to print the scenes, menu commands, shortcuts, toolbar and context items with a parity check. A full audit is ui-review's job.

## Impact ladder

When rules compete for attention, work top-down. The category names are shared with ui-review.

| Impact | Category | Must have | Anti-pattern | Open |
|---|---|---|---|---|
| Critical | Commands | Complete menu bar, standard shortcuts, menu parity for toolbar and context items | Commands only in toolbars or hover buttons; reassigned standard shortcuts | menus-and-input |
| Critical | Accessibility | Keyboard reachability, labels, contrast, Reduce Motion | Unlabeled icon buttons; removed focus rings; color-only meaning | foundations |
| High | Structure | Archetype-fit windows, sidebar navigation, resizable with minimum size, Settings scene | iOS navigation; settings in the main window; fixed-size windows | windows-and-navigation |
| High | Controls | Right control per need, default/cancel keys, destructive roles | Switches everywhere; 8-segment controls; pull-downs to pick values | controls |
| Medium | Presentation | Sheet/popover/panel/alert/window by job | Alerts for routine info; stacked modals | windows-and-navigation |
| Medium | Visuals | System text styles, semantic colors, Dark Mode, glass only on controls | Hard-coded colors; 16 pt web text; content cards with heavy shadows | foundations |
| Medium | States | Empty, loading, error, undo, restored state | Blank screens; blocking spinners; confirmation alerts instead of undo | patterns |

## iOS-isms and web-isms to replace

This list lives only here. If a general UI/UX skill is also active, its web and mobile defaults (16 px base text, 44 px touch targets, pointer cursors on buttons, bottom navigation, toasts) are wrong for a Mac target: follow this skill.

| Instead of | Do this on the Mac |
|---|---|
| Bottom tab bar, hamburger menu, drill-down as the main structure | Sidebar (`NavigationSplitView`) plus the menu bar; a tab view only inside the window body |
| 17 pt body, 44 pt controls, large rounded cards with shadows | 13 pt body, regular or small controls, lists, tables and forms, grouping with separators or boxes |
| Floating action button, swipe-only or long-press-only actions | Toolbar item plus menu command, context menu and shortcut |
| Settings gear in the toolbar or a settings screen in the main window | `Settings` scene from the App menu with ⌘, |
| Toasts as the only feedback, alerts for routine information | Inline status, undo, notifications only for events outside the app |
| Pointer-hand cursor on buttons, custom scrollbars, a fake in-window menu bar | Arrow cursor on controls (hand only on links), system scroll bars, the real menu bar |
| Hard-coded hex colors and a custom UI font | Semantic colors, SF Pro via text styles; brand color as the accent and in content |
| Centered fixed-width page with a hero header | Edge-to-edge regions that adapt to resizing and a concise window title |
| Onboarding carousel and permission prompts at launch | Minimal, skippable onboarding; ask for permission in context |

## Output

- **Design or spec requests:** window structure (an ASCII wireframe helps), the menu bar as a table (menu, items, shortcuts), toolbar items, sidebar sections, Settings panes, key states, and the control for each input with a one-line reason. Save the decisions to `docs/mac-ui.md` when working in a project.
- **Code requests:** working code with the scenes (main window, `Settings`, `MenuBarExtra` if relevant), `.commands`, toolbar, shortcuts, accessibility labels and tooltips, light and dark support, standard components over custom drawing. When a requirement conflicts with the HIG, build what was asked and name the conflict and the HIG alternative in one sentence.
- **Audits and critiques:** call the Skill tool with "ui-review" and use its report format (S1/S2/S3 findings with `file:line` citations, Not verified section, fix plan), even when a rewrite is also requested.

## Contract with ui-review

ui-review is platform-agnostic and loads this skill for Mac reviews. This skill provides `references/review-checklist.md` (the pass-by-pass checklist) and `references/review-notes.md` (macOS severity examples and evidence recipes). Keep both files and their names stable.
