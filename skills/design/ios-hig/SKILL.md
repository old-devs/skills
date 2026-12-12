---
name: ios-hig
description: Design and build native iPhone and iPad app interfaces that follow Apple's Human Interface Guidelines (iOS and iPadOS 26 and later, Liquid Glass), with SwiftUI and UIKit first and React Native/Expo, Flutter or HTML/PWA as secondary paths. Covers tab bars, navigation stacks, iPad sidebars and split views, sheets and alerts, controls, Dynamic Type, safe areas and touch targets, color and Dark Mode, gestures and haptics, widgets, Live Activities, notifications, permissions and accessibility. Use it whenever the user wants to create, design, mock up or extend the UI of an iOS or iPadOS app or screen, even without mentioning the HIG, e.g. "make an iPhone app for X", "SwiftUI app for iOS", "add a settings screen", "make it feel native on iPhone", "adapt it for iPad". Requests in any language count. To critique or audit an existing UI, use ui-review instead.
---

# iOS and iPadOS Human Interface Guidelines

Build iPhone and iPad apps that feel like they belong on the device: content first, a few clear destinations in a tab bar, hierarchy in navigation stacks, controls within reach of a thumb, text that grows with Dynamic Type, and system components that pick up Liquid Glass, Dark Mode and accessibility for free. An iPhone app is not a shrunken website or an Android app with different icons, and an iPad app is not a stretched iPhone app.

The guidance is condensed from Apple's HIG (December 2026 edition: iOS and iPadOS 26 and later). Native SwiftUI/UIKit is the primary path. Reference files hold the detail; open the one a step points to, and search for single items instead of reading whole files: `rg -n '<name>' references/`. Apple-wide rules (writing UI text, SF Symbols, Liquid Glass concepts, privacy principles, feedback and loading principles, sharing) live in apple-hig-core: call the Skill tool with "apple-hig-core" when you need them.

## What iPhone and iPad are for

- **Medium display held in the hand (iPhone):** one task per screen, content first, few controls on screen, secondary actions one tap away (menus, context menus, swipe actions).
- **Ergonomics:** controls people use often sit in the middle and bottom of the screen; swipe back and swipe actions must keep working.
- **Large display, multitasking, keyboard, pointer and Pencil (iPad):** sidebars and split views, resizable windows, a menu bar and keyboard shortcuts on iPadOS 26, hover effects, Scribble.
- **Adaptivity:** orientation, size classes, Dark Mode, Dynamic Type up to accessibility sizes, Increase Contrast, Reduce Motion, right-to-left languages.
- **Short sessions and interruptions:** launch fast, restore state, save continuously, never lose input.
- **Personal data with permission:** use AutoFill, Sign in with Apple, Apple Pay, location and photos to save typing, and ask for access only when the feature needs it.

## Workflow

### 0. Read the decisions file

If the project has `docs/ios-ui.md`, read it first: archetype, navigation map, iPad adaptation, actions table, settings and deliberate departures from the HIG decided in earlier sessions. Follow it unless the user changes course. At the end, create or update it from `references/decisions-template.md`.

### 1. Pin down the stack, devices and archetype

**Stack:** SwiftUI for new native apps, UIKit through `UIViewRepresentable`/`UIViewControllerRepresentable` where SwiftUI falls short; keep UIKit in UIKit codebases. React Native/Expo, Flutter or HTML/PWA: read `references/cross-platform.md` before writing UI code. **Devices:** iPhone only, or universal (iPhone and iPad); universal is the default for new apps.

**Archetype** decides the navigation structure:

| Archetype | Examples | Structure |
|---|---|---|
| Tab-based | Music, Photos, App Store | `TabView` with a small set of top-level destinations (usually 3-5; extra tabs spill into a More tab, which the HIG advises avoiding), each with its own `NavigationStack`; on iPad `.sidebarAdaptable` turns tabs into a sidebar |
| Hierarchical | Settings, Mail, Notes | `NavigationStack` list → detail on iPhone; `NavigationSplitView` with two or three columns on iPad |
| Document-based | Files, Pages, Keynote | `DocumentGroup` with the system document browser, autosave, toolbar for document actions |
| Single-screen utility | Calculator, Weather, Timer | One primary view, secondary info in sheets, settings in a sheet or the Settings app |
| Immersive | Camera, games, video players | Full screen, minimal chrome that hides and reappears, status bar hidden only while immersed |

For SwiftUI code, open `references/swiftui-app-structure.md` and read only the skeleton for your archetype.

### 2. Map destinations and actions

1. **Destinations:** the few top-level sections become tabs (labels plus SF Symbols, never actions, never hidden or disabled); deeper levels become navigation pushes with large titles on top-level screens.
2. **Actions:** the primary action of a screen goes in the navigation bar or toolbar trailing position or as a prominent button in content; item actions go in context menus and swipe actions, with a visible path too (edit mode, buttons, menus). Destructive actions use the destructive role and prefer undo over confirmation.
3. **iPad:** add keyboard shortcuts for frequent actions and make sure the iPadOS menu bar exposes them; support pointer hover and drag and drop between apps.

Put the navigation map and the actions table in the decisions file. Details: `references/navigation-and-structure.md` (tabs, navigation, sidebars, sheets, alerts, iPad windows) and `references/input-and-system.md` (gestures, haptics, keyboard, pointer, Pencil).

### 3. Lay out the screens

Respect safe areas (Dynamic Island, home indicator, rounded corners) and layout margins; backgrounds may extend under bars, content may not. Keep every tappable element at least 44×44 pt with spacing between targets. Adapt by size class, not device model: compact width stacks content, regular width (iPad, large iPhones in landscape) shows sidebars and multi-column layouts. Present by job: sheet with detents for a scoped task, popover on iPad (it becomes a sheet on iPhone), alert only for critical information, action sheet or confirmation dialog for a destructive choice, full screen only for immersive content. Details and the decision table: `references/navigation-and-structure.md`.

### 4. Choose controls by meaning

Use system controls: switches for on/off (iOS has no checkboxes), segmented controls for 2-5 exclusive options, menus or selection lists for longer choices, compact date pickers, steppers and sliders for numbers, text fields with the right keyboard and `textContentType`. Lists use inset grouped or plain styles with swipe actions and pull to refresh. The "need → control" table and per-control rules: `references/controls.md`.

### 5. Apply the visual foundations

Dynamic Type text styles everywhere (Body 17 pt at the default size, nothing under 11 pt, layouts that reflow at accessibility sizes), semantic system colors with Dark Mode and elevated surfaces, Liquid Glass only on the navigation and control layer (tab bars, toolbars, sheets' controls), SF Symbols that scale with text, an app icon with dark, clear and tinted appearances. Type table, layout numbers, colors, materials, icons and motion: `references/foundations.md`.

### 6. Design states, system features and permissions

Plan empty, loading, error and offline states; launch to content with a launch screen that matches the first view; save input continuously; offer undo. Ask for permissions in context, with purpose strings that explain the benefit, and handle denial gracefully. Use haptics sparingly for confirmation; notifications only for timely, personal information. Add widgets, Live Activities, App Shortcuts or Control Center controls when the app has glanceable or quick-action value. Patterns: `references/patterns.md`; system features: `references/input-and-system.md`.

### 7. Accessibility

Every control has an accessibility label (icon-only ones especially) and a sensible VoiceOver order; Dynamic Type works up to AX5 without truncating essential text; contrast is at least 4.5:1 for text up to 17 pt; meaning never depends on color alone; Reduce Motion, Reduce Transparency, Bold Text and Button Shapes are honored; custom gestures have visible alternatives.

### 8. Self-check before presenting

Confirm each line, or say why it doesn't apply:

- [ ] Top-level destinations live in a tab bar (or a sidebar on iPad), never in a hamburger drawer; tabs are never actions, hidden or disabled.
- [ ] Hierarchy uses navigation stacks with the system back button, and swipe back works everywhere.
- [ ] Layout respects safe areas, adapts to size classes and orientation, and has an iPad form if the app is universal.
- [ ] Every tappable element is at least 44×44 pt.
- [ ] Text uses Dynamic Type styles and survives accessibility sizes; colors are semantic; Dark Mode works.
- [ ] Glass sits only on bars and controls, never on content.
- [ ] Controls follow the decision table: switches, segmented controls, menus, correct keyboard types and content types.
- [ ] Item actions exist as context menus or swipe actions and also through visible UI: Delete in particular has a visible route (Edit mode with `EditButton`, or a Delete button on the detail screen); destructive actions use the destructive role and undo where possible.
- [ ] Empty, loading, error and offline states exist; permissions are requested in context.
- [ ] Icon-only controls have accessibility labels; VoiceOver order makes sense.
- [ ] iPad: keyboard shortcuts for frequent actions, pointer hover effects, multiple windows if useful.
- [ ] `docs/ios-ui.md` is created or updated.

For code, run `python3 scripts/audit_ios_ui.py <src>` (heuristic lint for Swift, React Native, Flutter and web code; findings are hints to verify). A full audit is ui-review's job.

## Impact ladder

When rules compete for attention, work top-down. The category names are shared with ui-review.

| Impact | Category | Must have | Anti-pattern | Open |
|---|---|---|---|---|
| Critical | Accessibility | Dynamic Type, VoiceOver labels, 44×44 pt targets, contrast | Fixed font sizes, unlabeled icon buttons, tiny targets | foundations |
| Critical | Structure | Tab bar or sidebar for destinations, navigation stacks, working swipe back | Hamburger drawer, custom back buttons, tabs used as actions | navigation-and-structure |
| High | Layout | Safe areas, size classes, orientation, iPad adaptation | Content under the Dynamic Island or home indicator, stretched iPhone layout on iPad | foundations |
| High | Controls | Right control per need, keyboard and content types, destructive roles | Checkboxes and radio buttons, FABs, wrong keyboards | controls |
| Medium | Presentation | Sheets with detents, popovers on iPad, alerts only for critical info | Full-screen modals for small tasks, alert chains, toasts | navigation-and-structure |
| Medium | Visuals | Text styles, semantic colors, Dark Mode, glass only on controls | Hard-coded colors, glass on content, Material-style elevation | foundations |
| Medium | States and system | Empty/loading/error/offline states, permissions in context, restrained haptics and notifications | Splash screens, onboarding carousels, permission prompts at launch | patterns, input-and-system |

## Android-isms, web-isms and Mac-isms to replace

This list lives only here. If a general UI/UX or Material skill is also active, its defaults (hamburger drawers, floating action buttons, ripples, toasts, 16 px web text without scaling) are wrong for an iOS target: follow this skill.

| Instead of | Do this on iPhone and iPad |
|---|---|
| Hamburger drawer as the main navigation | Tab bar with a few destinations; sidebar (`.sidebarAdaptable`) on iPad |
| Floating action button | Primary action in the navigation bar or toolbar, or a prominent button in content |
| Hand-drawn back arrows, gestures that block swipe back | System navigation bar back button and the edge swipe |
| Fixed font sizes, disabled font scaling | Dynamic Type text styles, `@ScaledMetric` for custom sizes |
| Toasts, snackbars, Material ripples and elevation | Inline status, banners from the system, haptics, standard highlight states |
| Checkboxes and radio buttons | Switches, segmented controls, selection lists with checkmarks |
| Hover-only affordances, targets under 44 pt | Visible controls, 44×44 pt targets; hover only as an iPad pointer enhancement |
| Splash screen and onboarding carousel, permission prompts at launch | Launch screen that matches the first view, minimal onboarding, permissions in context |
| Save buttons on settings, settings required before first use | Settings apply immediately; sensible defaults |
| Mac-style dense toolbars and window chrome on iPhone | One task per screen, few controls, secondary actions in menus |

## Output

- **Design or spec requests:** the navigation map (tabs and stacks, iPad sidebar), screen list with a short wireframe of key screens, the actions table (action, placement, gesture, keyboard shortcut on iPad), presentation choices, controls per input with a one-line reason, states, and permissions with their moment of request. Save them to `docs/ios-ui.md` when working in a project.
- **Code requests:** working code with the app structure for the archetype, navigation, toolbar items, Dynamic Type text styles, semantic colors, accessibility labels, empty and loading states, and an iPad layout for universal apps. When a requirement conflicts with the HIG, build what was asked and name the conflict and the HIG alternative in one sentence.
- **Audits and critiques:** call the Skill tool with "ui-review" and use its report format (S1/S2/S3 findings with `file:line` citations, Not verified section, fix plan), even when a rewrite is also requested.

## Contract with ui-review

ui-review is platform-agnostic and loads this skill for iOS and iPadOS reviews. This skill provides `references/review-checklist.md` (the pass-by-pass checklist) and `references/review-notes.md` (iOS severity examples and evidence recipes). Keep both files and their names stable.
