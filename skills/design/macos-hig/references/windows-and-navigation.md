# Windows, structure and navigation on macOS

How to choose and assemble the structural pieces of a Mac app: windows, panels, toolbars, sidebars, split
views, tabs, sheets, popovers, alerts, full screen, search, and launch behavior. Use it when deciding which
container a piece of UI belongs in and when checking that container against Apple's rules. SwiftUI APIs are
named first, AppKit second.

## Contents

- [Quick decision table](#quick-decision-table)
- [Window anatomy and states](#window-anatomy-and-states)
- [Window types and when to use each](#window-types-and-when-to-use-each)
- [Panels, inspectors and HUDs](#panels-inspectors-and-huds)
- [Titles and the title bar](#titles-and-the-title-bar)
- [Toolbars](#toolbars)
- [Toolbar vs menu bar](#toolbar-vs-menu-bar)
- [Sidebars](#sidebars)
- [Split views and multi-column layouts](#split-views-and-multi-column-layouts)
- [Hierarchy views: outline, column, path](#hierarchy-views-outline-column-path)
- [Tab views vs segmented controls vs window tabs vs tab bars](#tab-views-vs-segmented-controls-vs-window-tabs-vs-tab-bars)
- [Boxes and scroll views](#boxes-and-scroll-views)
- [Modality: sheets, panels, popovers, alerts](#modality-sheets-panels-popovers-alerts)
- [Alerts](#alerts)
- [Sheets](#sheets)
- [Popovers](#popovers)
- [Full screen](#full-screen)
- [Multitasking](#multitasking)
- [Search fields and searching](#search-fields-and-searching)
- [Launch, state restoration and onboarding](#launch-state-restoration-and-onboarding)

## Quick decision table

| I need… | Use | Not |
|---|---|---|
| Top-level navigation between app areas or collections | Sidebar in a split view (`NavigationSplitView`, `NSSplitViewController`) | Tab view, toolbar segmented control |
| Navigation deeper than 2 levels | Three-column split view (sidebar → content list → detail) | Sidebar with 3+ nesting levels |
| Deep hierarchy, frequent back-and-forth, no sorting | Column view / browser (`NSBrowser`) | Outline view |
| Hierarchical rows with attribute columns, sortable | Outline view (`OutlineGroup`, `NSOutlineView`) | Table (only for flat data) |
| Details of the current selection that update live | Inspector on the trailing side (`.inspector`, split view pane) or an inspector panel | Popover, sheet |
| Fixed info about one item that doesn't follow selection | Info window (regular window, Command-I) | Panel |
| Controls the user tweaks repeatedly while watching results (Find/Replace, Fonts, Colors) | Panel (`NSPanel`) | Sheet |
| Overlay controls for media / full-screen content | HUD-style panel (`.hudWindow`) | Standard panel over dark media, popover |
| Short, scoped task that blocks one window (save location, attach file, enter required info) | Sheet (`.sheet`, `presentAsSheet`) | Alert, new window |
| Long, self-contained task (edit a document, compose) | New window | Sheet |
| A little transient info or a few related controls anchored to a control | Popover (`.popover`, `NSPopover`) | Panel, sheet |
| Critical info or confirmation of an uncommon, irreversible action | Alert (`.alert`, `NSAlert`) | Popover (can be missed), sheet |
| Purely informational status ("offline") | Inline indicator/label in context | Alert |
| Switch between 2–6 related panes inside a window body | Tab view (`TabView`, `NSTabView`) | Pop-up button (2 clicks), segmented control in body |
| Switch views from a toolbar or inspector | Segmented control | Tab view |
| Several documents in one window | System window tabs (`NSWindow` tabbing) | Custom tab strip |
| App settings | `Settings` scene with noncustomizable pane toolbar, opened via App menu / Command-Comma | Settings button in the main toolbar |
| Search across content shown in split view | Search field at trailing edge of the toolbar (`.searchable`) | Search field in body |
| Filter the sidebar itself | Search field at the top of the sidebar | Toolbar search |
| Rich search/discovery area | Search item in the sidebar | Toolbar-only field |
| Group related controls in a pane | Box (`GroupBox`, `NSBox`) or spacing alone | Nested boxes |
| Show a file's path | Path control in the window body (`NSPathControl`) | Path control in toolbar/status bar |
| Distraction-free immersion | System full screen (`toggleFullScreen(_:)`) | Programmatic window resize, custom window modes menu |

## Window anatomy and states
<!-- HIG: windows, multitasking, layout -->

**Anatomy.** A window = *frame* + *body*. The frame sits above the body and holds the window controls (close,
minimize, zoom/full screen) and the toolbar; rarely, a *bottom bar* (status bar) below the body is also part
of the frame. People move a window by dragging the frame and usually resize it by dragging edges.

**Primary vs auxiliary.** A primary window carries the app's main navigation and content. An auxiliary window
is dedicated to one task, offers no navigation to other areas, and usually has a button to close it when done.

**States**: the system styles each differently; never fake them:

| State | Meaning | Look |
|---|---|---|
| Main | The app's frontmost window; one per app | Gray window controls if not also key |
| Key (active) | Receives keyboard input; one onscreen at a time | Colored close/minimize/zoom controls |
| Inactive | Not in the foreground | Gray controls, no vibrancy → looks subdued and farther away |

- Main is usually also key, but a floating panel can be key while the document window stays main.
- Clicking a Dock icon brings all the app's windows forward; only the most recently used becomes key.
- Panels such as Fonts/Colors become key only when people click their title bar or a control needing typing
  (`NSPanel.becomesKeyOnlyIfNeeded`).
- macOS adds drop shadows to layer windows and state effects so people can tell them apart.

Rules:
- Use system window frames and controls. Custom frames that don't perfectly match look broken. If you do draw
  custom chrome, you must update backgrounds and controls for main/key/inactive yourself.
- Make windows resize fluidly; multitasking is the default on Mac. Use SwiftUI layout or Auto Layout; set
  sensible minimum sizes (`.frame(minWidth:minHeight:)`, `.windowResizability`, `NSWindow.contentMinSize`).
- Keep critical controls and information out of the bottom bar and the bottom of the window, since people drag
  windows partly off the bottom of the screen. A bottom bar may only hold a little info about the window or
  selection (Finder: item count, selection count, free space). More info → inspector.
- Don't put content behind the camera housing at the top edge of the screen
  (`NSPrefersDisplaySafeAreaCompatibilityMode`).
- Call it a *window* in UI copy, never "scene" or other terms.

**Avoid:** custom window chrome; critical actions in a bottom bar; opening new windows by default when not
useful (clutter).

## Window types and when to use each
<!-- HIG: windows, panels, settings, sheets -->

| Type | Use for | SwiftUI / AppKit |
|---|---|---|
| App window (primary) | Main navigation + content; may have multiple instances | `WindowGroup`; single-instance `Window`; `NSWindow` |
| Document window | One document per window; title = document name, "Untitled" until saved | `DocumentGroup`; `NSDocument` + `NSWindowController` |
| Auxiliary window | One self-contained task (compose, edit) with its own Close/Done | `Window`/`WindowGroup` + `openWindow`; `NSWindow` |
| Info window | Static details of one item (does not follow selection) | Regular window, Command-I |
| Panel | Supplementary controls for the active window/selection; floats | `NSPanel`; SwiftUI `UtilityWindow` |
| HUD panel | Panel for media/immersive content | `NSWindow.StyleMask.hudWindow` |
| Settings window | App preferences, opened from App menu | `Settings` scene |

- **Open a new window at the right moment.** Separate windows help multitask/keep context (Mail opens Compose
  in a new window so the original message stays visible). Don't make new windows the default otherwise.
- **Offer "Open in New Window"** via a context menu or the File menu (`OpenWindowAction` / `openWindow`).
- Prefer a new window (or full screen) over a sheet for complex or prolonged tasks.
- **Settings window rules:** Settings item lives in the App menu (Command-Comma), document-level options in the
  File menu; don't add a settings button to a main toolbar. Dim the minimize and zoom buttons. Use a
  noncustomizable, always-visible toolbar of pane buttons that always shows the selected pane. Title = the
  current pane's name; with a single pane, title it "*AppName* Settings". Reopen on the last-viewed pane.

## Panels, inspectors and HUDs
<!-- HIG: panels, popovers, sheets -->

A panel floats above the app's windows, is visually quieter than the main window, and supplements the
active window or selection.

- Use panels for quick access to controls affecting the current selection, and for repeated input with
  visible results (find and replace).
- **Inspector vs Info window:** an inspector follows the selection and updates live → panel or split-view
  pane; an Info window keeps fixed contents → regular window.
- Prefer direct-manipulation controls (sliders, steppers) over text entry or selection-heavy controls,
  since those need multiple steps.
- Give every panel a title bar (people position it) with a short noun title in title case: "Fonts", "Colors",
  "Inspector".
- When the app activates, bring all its open panels forward; when it deactivates, hide them
  (`NSWindow.hidesOnDeactivate`).
- Don't list panels in the Window menu's window list (Show/Hide commands for them are fine). Format menu
  already covers the Fonts and text-color panels.
- Generally disable the panel's minimize button.
- Naming: menus say "Show Fonts", "Show Colors", "Show Inspector", never "panel". In help, use the title or
  append "window" ("Fonts window").
- In tight panels, small or mini scroll bars are OK, but use the same control size for every control in
  that panel (`.controlSize(.small)`).
- Shortcuts: Option-Command-I inspector, Command-I Info window, Command-T Fonts, Shift-Command-C Colors.

**HUD-style panels** (dark, translucent; QuickTime inspector):
- Prefer standard panels. Use a HUD only in media apps (movies, photos, slides), when a standard panel would
  hide essential content, and when you need almost no controls: most system controls except the disclosure
  triangle don't match HUD styling.
- Keep the same panel style across modes (HUD in full screen → HUD out of full screen).
- Minimal color, high contrast only for highlights. Keep HUDs small; never cover what they adjust.

**Avoid:** "panel" in UI text; panels in the window list; HUDs without a media reason; text-heavy panels.

## Titles and the title bar
<!-- HIG: toolbars, windows, settings, file-management -->

- In macOS the toolbar sits in the window frame, below or merged with the title bar; titles can display inline
  with controls (unified style: `.windowToolbarStyle(.unified)` / `.unifiedCompact`, `NSWindow.toolbarStyle`).
- Give every window a useful title so people can tell windows apart and know where they are. If a title is
  redundant (single Notes window), leave it empty, but title separate windows (Notes uses the first line).
- Never use the app name as a window title.
- Keep titles to a word or short phrase, under 15 characters, to leave room for controls.
- Document windows: title is the document name ("Untitled" until saved). With autosave off, show unsaved
  changes with a dot in the close button and next to the name in the Window menu.
- Subtitles: not covered by the HIG pages; the APIs are `.navigationSubtitle(_:)` / `NSWindow.subtitle`. Use for
  secondary context (count, location) and keep it shorter than the title.
- To hide the title bar for content-first windows, use system styles (`.windowStyle(.hiddenTitleBar)`) rather
  than custom chrome.

## Toolbars
<!-- HIG: toolbars, color, scroll-views, buttons -->

A toolbar holds the view title, navigation (back/forward, sidebar toggle, search) and actions (buttons,
menus). It acts on the window's content; it is not for app-area navigation (that's a sidebar).
SwiftUI `.toolbar { ToolbarItem(placement:) }`; AppKit `NSToolbar`.

**Item groupings (three regions):**

| Region | Contents | Customizable? |
|---|---|---|
| Leading | Back/previous and sidebar show/hide at the far leading edge, then the title, then an optional document menu (Duplicate, Rename, Move, Export) | No, always available |
| Center | Common, useful controls; the title if not on the leading side | Yes; collapses into the system overflow menu as the window narrows |
| Trailing | Must-stay items, inspector toggles, optional search field, More menu (holds extras + customization), the single primary action (Done) | No, visible at every width |

Placement mapping: `.navigation` (leading), `.principal` (center), `.primaryAction` / `.confirmationAction`
(trailing). Use `ToolbarSpacer` (fixed/flexible) or `NSToolbarItem.Identifier.space`/`.flexibleSpace` to
separate groups.

**Liquid Glass toolbars (macOS 26):**
- The toolbar floats on Liquid Glass above content. Items are grouped into sections; each section is a shared
  glass container, so items inside a section don't need their own borders or backgrounds.
- Use borderless system symbols (SF Symbols), with no outlined-circle symbols; hover/selection states are
  automatic. In macOS toolbar items have no bezel.
- Prefer symbols over text; use text only for actions symbols can't express (Edit).
- Only one key action gets a tinted background: give Done/Submit the prominent style, alone, on the trailing
  side (`.buttonStyle(.glassProminent)`). Color goes on the background, never on multiple controls.
- Don't add custom toolbar backgrounds or tints; let content color the glass. Symbols are monochrome by default
  (dark over light content, light over dark). Avoid label colors similar to colorful content behind them.
- Separate the toolbar from content with a scroll edge effect, not a solid fill
  (`.scrollEdgeEffectStyle(_:for:)`, `NSScrollEdgeEffectStyle`; prefer automatic).
- Custom toolbar components must use corner radii concentric with the bar.
- Extend rich content under the toolbar and sidebar edge to edge.

**Grouping rules:**
- Group by function and frequency (Keynote: presentation, playback, insertion groups).
- Put navigation and critical actions (Done, Close, Save) in their own familiar, distinct groups.
- Max ~3 groups. Keep groupings consistent with your iPad/iPhone versions.
- Never put a text-labeled button next to a symbol button or another text button in the same group, since they read
  as one control. Separate with fixed space.

**Overflow, More menu, customization:**
- Don't overcrowd; decide which items overflow first. The system adds the overflow menu; never add your own, and
  never let items overflow at the default size.
- Add a More menu only if needed, for lower-priority actions.
- Let people customize the toolbar when there are many items or long-session/pro use (`.toolbar(id:)` with
  `ToolbarItem(id:)`, `NSToolbar.allowsUserCustomization`). Provide View > Customize Toolbar. Leading and trailing
  fixed items stay non-customizable.
- Use the standard Back and Close buttons (symbols, not the words "Back"/"Close").
- You may hide the toolbar contextually for focus, but always offer a way back (View > Show Toolbar,
  Option-Command-T).

**Avoid:** custom backgrounds/tints; bordered symbols; multiple prominent items; >3 groups; manual overflow
menus; settings, help, image, square buttons, switches, checkboxes, radio buttons or path controls in the
toolbar (body only).

## Toolbar vs menu bar
<!-- HIG: toolbars, the-menu-bar -->

- Every toolbar command must also exist in the menu bar: the toolbar can be hidden or customized away.
- Not every menu command deserves a toolbar item; only frequent/important ones.
- View menu (in this order): Show/Hide Tab Bar, Show All Tabs/Exit Tab Overview, Show/Hide Toolbar, Customize
  Toolbar, Show/Hide Sidebar, Enter/Exit Full Screen. Titles reflect current state (Hide Toolbar when visible).
  Provide a View menu even if only Enter/Exit Full Screen applies. SwiftUI: `SidebarCommands()`,
  `ToolbarCommands()`, `InspectorCommands()`.
- Window menu (in this order): Minimize (Option → Minimize All), Zoom (Option → Zoom All; never use Zoom for
  full screen), Show Previous Tab, Show Next Tab, Move Tab to New Window, Merge All Windows, Enter/Exit Full Screen
  (only if no View menu), Bring All to Front (Option → Arrange in Front), then open windows alphabetically (no
  panels). Provide it even for single-window apps (Full Keyboard Access needs Minimize/Zoom).
- Window shortcuts: Command-W close, Shift-Command-W close file + its windows, Option-Command-W close all,
  Command-M minimize, Option-Command-M minimize all, Command-` / Shift-Command-` next/previous window,
  Control-Command-F full screen, Command-N new document, Control-F5 focus toolbar.

## Sidebars
<!-- HIG: sidebars, color, materials -->

A sidebar sits on the leading side and navigates app areas or top-level collections (folders, playlists).
SwiftUI: `NavigationSplitView` sidebar column with `List` + `.listStyle(.sidebar)`; AppKit: `NSSplitViewController`
with `NSSplitViewItem(sidebarWithViewController:)`.

- **Sizes:** sidebar row height, text size and symbol size follow one of three sizes (small, medium, large)
  set by the user in System Settings > General (sidebar icon size) or programmatically. The HIG page gives no
  point values; use standard rows (`NSTableView.RowSizeStyle.default`) so they follow the user's choice.
- **Hierarchy:** at most 2 levels. Deeper data → add a content-list column between sidebar and detail.
  Group with disclosure controls; title groups (sections) with short, descriptive labels, dropping filler words.
- **Icons:** use SF Symbols (custom symbols over bitmaps). Icons default to the app accent color, and when the
  user picks a system accent color all sidebar icons must follow it. Use fixed colors sparingly and only for
  meaning (Mail's yellow VIP); fixed-color icons are not overridden by the accent setting.
- **Customization:** let people choose and reorder sidebar items when possible.
- **Show/hide:** provide a toolbar toggle and View > Show/Hide Sidebar. Don't hide it by default (keeps it
  discoverable). Consider auto-collapsing it as the window narrows (Mail) and restoring it when wider
  (`NavigationSplitViewVisibility`, `NSSplitViewItem.canCollapse`).
- **Bottom edge:** no critical info or actions at the bottom of a sidebar, since window bottoms go offscreen.
- **Liquid Glass:** the sidebar floats on (more opaque) glass. Extend content beneath it via horizontal scrolling
  or `backgroundExtensionEffect()` (mirrors and blurs adjacent content under the sidebar/inspector).
- **Inspector goes on the trailing side**: sidebar = leading navigation, inspector = trailing detail
  (`.inspector(isPresented:content:)`, `NSSplitViewItem(inspectorWithViewController:)`).
- Touch-display Macs: tapping a section header or row reveals its hidden controls (e.g., disclosure button) and
  performs the same action as a click; keep them visible until touch leaves the sidebar or pointer use resumes.
- Tab views with `.sidebarAdaptable` style also produce a sidebar on Mac; use `NavigationSplitView` when you
  only want a sidebar.

**Avoid:** >2 levels; hidden-by-default sidebars; hard-coded icon colors everywhere; actions at the sidebar
bottom; bitmap icons.

## Split views and multi-column layouts
<!-- HIG: split-views, windows, scroll-views -->

- Split views show several hierarchy levels at once: primary (sidebar) → secondary (list) → optional tertiary
  (detail). Rarely, panes hold supplementary tools around a canvas (Keynote: navigator, presenter notes,
  inspector). SwiftUI `NavigationSplitView` (2 or 3 columns), `HSplitView` / `VSplitView`; AppKit
  `NSSplitViewController` / `NSSplitView`.
- macOS panes can split vertically, horizontally, or both.
- Persistently highlight the current selection in every pane leading to the detail view.
- Support drag and drop between panes.
- **Dividers:** prefer the thin style (1 pt) (`NSSplitView.DividerStyle.thin`). Use thicker only when both sides
  have strong linear elements (table rows) that would hide a thin divider.
- **Min/max sizes:** set reasonable defaults so a pane never shrinks until the divider seems to vanish
  (`.navigationSplitViewColumnWidth(min:ideal:max:)`, `NSSplitViewItem.minimumThickness`/`maximumThickness`).
- Let people hide panes that compete with an editing area; provide multiple ways to restore them: toolbar
  button and a menu command with a keyboard shortcut.
- Scroll edge effects: one per pane; keep their heights consistent across panes so they align.
- Layout order: most important content top/leading; align for scanning; indent to show subordination; group with
  space, containers or separators; use progressive disclosure (disclosure triangles, menus).

**Avoid:** thick dividers by default; panes that collapse to an invisible divider; hidden panes with only one
way back.

## Hierarchy views: outline, column, path
<!-- HIG: outline-views, column-views, path-controls -->

**Outline view** (`OutlineGroup`, `List(_:children:)`, `NSOutlineView`): hierarchical rows in columns; often in
the leading pane of a split view.
- Flat data → use a table instead. Hierarchy only in the first column; other columns show attributes.
- Always give multi-column outlines column headings: nouns, title case, no punctuation (no trailing colon).
  Single column without heading → give context another way.
- Click a heading to sort asc/desc; sorting the primary column sorts within each level; click again to reverse.
- Resizable columns. Click a disclosure triangle → expand that item; Option-click → expand all descendants.
- Remember expansion state across launches.
- Alternating row colors help wide multi-column outlines.
- Editable cells: single click edits, double click may open. Allow reorder/add/remove if useful.
- Truncate with a middle ellipsis rather than clipping. Add a toolbar search field for long outlines.

**Column view / browser** (`NSBrowser`, macOS only): deep hierarchies with frequent level-hopping and no
sorting (Finder column view). Root level in the first column; parents show a triangle. When a leaf is
selected, show a preview/info (Finder: preview, dates, type, size). Let people resize columns.

**Path control** (`NSPathControl`): Standard style (linear: disk → folders → item with icons; middle names
collapse if too long) or Pop-up style (icon + name; menu lists the path, plus Choose… if editable; drag-to-set if
editable). Place it in the window body only, never in the toolbar or status bar (Finder's path bar is at the
bottom of the body).

## Tab views vs segmented controls vs window tabs vs tab bars
<!-- HIG: tab-views, segmented-controls, tab-bars, the-menu-bar -->

| Component | Purpose on macOS | Rules |
|---|---|---|
| Tab view (`TabView`, `NSTabView`) | 2–6 mutually exclusive, closely related panes in the window body | Tabbed control on the top edge of the content area; may be hidden for programmatic switching (content area then borderless, bezeled or line-bordered). Inset with window-body margin on all sides; full-bleed is unusual. Controls in a pane affect only that pane. Labels: nouns, title case. More than 6 → use a pop-up button of views instead. Don't switch tabs with a pop-up button otherwise (2 clicks, hidden choices). |
| Segmented control | Switch views from a toolbar or inspector; pick attributes | Don't use it for view switching in the main body; use a tab view. |
| Window tabs | Multiple documents/windows merged into one tabbed window | System-provided via `NSWindow` tabbing (`tabbingMode`, `tabbingIdentifier`); supply View > Show/Hide Tab Bar, Show All Tabs, Window > Show Previous/Next Tab, Move Tab to New Window, Merge All Windows. On touch, tapping anywhere in the window reveals the selected tab's close button. |
| Tab bar (`TabView` `.tabBarOnly` / `.sidebarAdaptable`) | Top-level app-section navigation (cross-platform apps) | Navigation only, never actions (use the toolbar). Keep it visible; don't hide or disable tabs; explain empty sections. Short single-word labels, SF Symbols. Badges only for critical info. On Mac a sidebar is usually the better fit. |

## Boxes and scroll views
<!-- HIG: boxes, scroll-views -->

**Boxes** (`GroupBox`, `NSBox`): group related controls with a border/background; macOS shows the title above the
box. Keep boxes small relative to the window. Use spacing and alignment for subgroups, not nested boxes. Title
only if it clarifies (also helps VoiceOver): brief phrase, sentence case, no ending punctuation, except in a
settings pane, where the title ends with a colon.

**Scroll views** (`ScrollView`, `NSScrollView`; macOS calls the indicator a *scroll bar*):
- Support standard scroll gestures, keyboard shortcuts and elastic behavior in custom scrolling.
- Signal more content (partially visible items at the edge).
- Never nest scroll views with the same axis (horizontal inside vertical is fine).
- Consider paging with a unit of overlap (`PagingScrollTargetBehavior`).
- Auto-scroll only as much as needed: to show search hits, a hidden insertion point when typing, while
  drag-selecting past the edge, or to the selection before acting on it.
- Set sensible min/max zoom.
- Scroll edge effects are functional, not decorative: only where scroll content runs under floating UI. Prefer
  `automatic` (more opaque for busy toolbars, text outside glass controls, pinned table headers); test `soft`
  carefully; `hard` is the other option.

## Modality: sheets, panels, popovers, alerts
<!-- HIG: modality, sheets, panels, popovers, alerts -->

| | Sheet | Panel | Popover | Alert |
|---|---|---|---|---|
| Modal? | Yes, to its parent window only | No | Usually no (transient) | Yes |
| Attached to | Parent window (dims it) | Floats above app windows | A control (arrow points to it) | Window (or app) |
| Typical content | Scoped task: save location, attach, required info | Inspector, Fonts, Find/Replace, repeated adjust-and-observe | Small info or a few related controls | Critical info, confirm irreversible action |
| Dismiss | Cancel / Done / action button in the sheet | Close button; hides when app inactive | Click outside, choose an item, optional Close | Buttons, Esc, Command-Period |
| Size | Reasonable default; resizable only if useful | Small, direct controls | Just big enough; animate size changes | System |
| Stacking | One at a time from the main UI | none | One at a time; never cascades | One at a time; may sit on top of anything |

Modality rules:
- Use modality only with a clear benefit (focus, decisions about content). Keep modal tasks short and simple.
- Don't build an "app within the app": if a modal task needs subviews, one linear path and no buttons that look
  like the dismiss button.
- Always provide an obvious dismiss control: on macOS, a button in the content area (not a toolbar or a swipe).
- Confirm before closing a modal view if user content would be lost; explain and offer ways to resolve.
- Title the modal view after its task.
- Dismiss one modal view before presenting another. Only an alert may overlay other modals, and never two alerts.
- Full-window modal experiences suit media viewing and multistep editing; on Mac often prefer a new window or full
  screen instead.

## Alerts
<!-- HIG: alerts -->

`.alert(_:isPresented:actions:message:)`, `.confirmationDialog`; AppKit `NSAlert`.

**When:** rarely. Not for information only (use an inline indicator), not for common undoable actions even if
destructive (deleting a file), not at app launch (show cached/placeholder data and a quiet label instead). Do use
for uncommon destructive actions that can't be undone.

**Content (macOS):** title, optional informative text, up to 3 buttons; optional text field, icon (app icon by
default; can substitute), accessory view (`NSAlert.accessoryView`), suppression checkbox for repeating alerts
(`showsSuppressionButton`, SwiftUI `.dialogSuppressionToggle`), Help button (`showsHelp`).
- Title: specific about what happened, where and why; never "Error" or an error code; at most 2 lines. Full sentence
  → sentence case + period; fragment → title case, no punctuation.
- Informative text only if it adds value: short, complete sentences.
- Don't explain the buttons; if unavoidable say "choose" and use the exact button title without quotes.
- Text field only when input is needed to resolve the situation (e.g. secure password field).
- Tone: direct, neutral, not accusatory, don't downplay severity.
- Caution symbol (`exclamationmark.triangle`) only when extra attention is truly needed (unexpected data loss), not
  for routine overwrite/delete like Save or Empty Trash.

**Buttons:**
- 1–2 word verb titles tied to the alert text ("Delete", "Erase", "Convert", "Reply"); title case, no punctuation.
- "OK" only in purely informational alerts. Never "Yes"/"No".
- The cancel button is always titled "Cancel".
- Default button (Return) goes on the trailing side of the row; Cancel on the leading side. The most likely choice
  is trailing.
- Never make Cancel the default. To force reading, make no button default. A single-button alert that is default
  uses "Done", not "Cancel".
- Destructive style (`Button(role: .destructive)`, `NSAlert.hasDestructiveAction`) only for destructive actions
  the person did *not* deliberately choose. If they chose it (Empty Trash), the confirming button stays the normal
  default so Return works.
- Any destructive option needs a Cancel button.
- Cancel must also work via Esc and Command-Period.

**Avoid:** informational-only alerts; alerts for undoable deletes; launch alerts; "OK" for confirmations; default
Cancel; overused caution icons.

## Sheets
<!-- HIG: sheets -->

`.sheet(isPresented:)` / `.sheet(item:onDismiss:content:)`; AppKit `presentAsSheet(_:)`, `beginSheet`.

- On macOS a sheet is always modal to its parent window: a rounded card floating on the parent, which is dimmed.
- When a sheet opens, bring its parent window forward (and a document window's modeless document panels). People
  must still be able to use *other* windows of the app before dismissing it.
- Default size fitted to content; support resizing only when people benefit (expanding content).
- One sheet at a time; if a sheet leads to another, close the first, then optionally reshow it after.
- Buttons: Cancel (or Close) dismisses without saving; Done completes/saves; Back goes to a previous step and
  never dismisses. Always pair Done with Cancel or Back; never show all three. On macOS people look for these in the
  sheet's content area (HIG gives no exact position; the default action conventionally sits trailing); wire them
  with `.keyboardShortcut(.defaultAction)` / `.cancelAction` or `ToolbarItem(placement:
  .confirmationAction / .cancellationAction)` so Return and Esc work.
- Complex or long flows → new window (editing) or full screen (media), not a sheet.
- Repeated input with observed results (find/replace) → panel, not a sheet.
- Need supplementary nonmodal controls affecting the main window → panel or inspector.

## Popovers
<!-- HIG: popovers -->

`.popover(isPresented:attachmentAnchor:arrowEdge:content:)`; AppKit `NSPopover`.

- Small amount of info or a few related tasks (Calendar event edit). Good for temporary content instead of a
  permanent sidebar/panel.
- Arrow points straight at its source; don't cover the source or essential content.
- Closes on click outside or on selection; keep open for multi-select until dismissed. Add Close/Cancel/Done only
  when it clarifies save vs discard.
- Auto-closing must save work; discard only on explicit Cancel.
- One at a time; never a popover from a popover; nothing on top except an alert. One click should close one
  popover and open another (important for toolbar buttons that each open one).
- Only as big as needed; animate size changes so it doesn't look replaced.
- Never use a popover for warnings; use an alert.
- Say "Select the Show button", not "…in the popover".
- **macOS:** consider making popovers detachable into a panel (drag off) so it stays visible
  (`NSPopoverDelegate.detachableWindow(for:)`); change the appearance minimally when detached.

## Full screen
<!-- HIG: going-full-screen -->

- Offer full screen for games, media (video, slideshows), and deep focused tasks.
- Use the system implementation (`toggleFullScreen(_:)`, `NSWindow.CollectionBehavior.fullScreenPrimary`); it
  handles the camera housing. Never resize the window programmatically to fake it.
- People choose when to enter: the window's full-screen button, View > Enter Full Screen, Control-Command-F. No
  custom window-mode menus (games may add a toggle). Never exit automatically when an activity ends or people switch
  away.
- Adjust proportions subtly for the larger space without changing which items appear.
- Keep essential controls reachable (playback controls persistent or easy to reveal).
- You may hide toolbars/navigation while content is the focus; restore them on a familiar action (pointer to top of
  screen). Keep controls needed for navigation visible.
- Let people reveal the Dock (except games: `NSApplication.PresentationOptions.hideDock`).
- Pause games/slideshows when people switch away; resume where they left off.
- Games: never change the display mode on entering full screen.

## Multitasking
<!-- HIG: multitasking, windows -->

- On Mac, running many apps and windows at once is the default; your app must save and restore context at any time.
- Pause activities needing attention (games, media) when people switch away; resume seamlessly. But don't pause
  video in one window just because people work in another window.
- Pause primary audio indefinitely on interruption; duck or pause briefly for short interruptions, then resume.
- Finish user-started tasks (downloads, exports) in the background.
- Notify on completion only for important or time-sensitive tasks, not routine ones.

## Search fields and searching
<!-- HIG: search-fields, searching -->

`.searchable(text:placement:prompt:)`, `.searchScopes`, `.searchSuggestions(_:)`, tokens via
`.searchable(text:tokens:)`; AppKit `NSSearchField`, `NSTokenField` for tokens.

**Placement on macOS:**
- Default: trailing end of the toolbar, ideal for split views searching across columns (Mail, Notes); results can
  appear in the detail view (Freeform).
- Top of the sidebar when the search filters the sidebar/navigation itself (System Settings).
- A dedicated search item in the sidebar when search is a discovery area with suggestions and categories (Music,
  TV); focus the field immediately when people navigate there.
- Inline above a list when the search applies only to that list.
- Keep search consistent between your iPad and Mac versions; handle window resizing (search over the content list
  column when narrow).

**Behavior:**
- Placeholder text states what's searchable / the scope.
- Search as people type; show recent searches before typing and predictive suggestions while typing.
- Most relevant results first; categorize results.
- **Scoped search:** use a scope bar for clearly defined categories; default to the broadest scope and let people
  narrow. Always show the current scope (placeholder, scope bar, or title; Mail names the mailbox). Use tokens for
  common terms/attributes, paired with suggestions so people discover them.
- Aim for one obvious search location for the whole app; local filter fields only for clearly distinct sections.
- Respect privacy: let people clear search history.
- Find in document: Command-F opens Find.
- **Systemwide:** index content for Spotlight (Core Spotlight) with metadata; supply a Spotlight importer for
  custom file types (`CSImportExtension`) and a Quick Look generator for previews. Use system open/save panels (they
  include search). Consider a button that runs a Spotlight search from the current selection.

## Launch, state restoration and onboarding
<!-- HIG: launching, onboarding, alerts -->

**Launch:**
- Launch instantly. macOS needs no launch screen, so show the real first window.
- If you must show a splash graphic, put it at the start of onboarding (or right after launch if no onboarding),
  and keep it brief.
- No alerts at launch; surface problems inline.

**State restoration:**
- Restore the previous state on relaunch: open windows with their size, position and state, scroll positions,
  selections, sidebar and outline expansion, last settings pane. SwiftUI scenes restore automatically; persist view
  state with `@SceneStorage`; AppKit `NSWindow.isRestorable` / `restorationClass` and
  `encodeRestorableState(with:)`.

**Onboarding:**
- Ideally unnecessary. If needed: fast, fun, optional; it happens after launch, not as part of it.
- Teach by doing (interactive, safe to try) rather than slides.
- Prefer contextual tips near the relevant UI (`TipKit`) over a single up-front flow.
- Keep required flows short; don't make people memorize. Optional tutorials: skippable, never reshown
  automatically, findable later (Help menu, settings).
- Teach your app, not macOS.
- Bundle enough content that people don't wait for downloads.
- No licensing text in onboarding (App Store shows agreements).
- Postpone nonessential setup; ship good defaults.
- Ask for permissions in onboarding only if the app can't work without them, explaining why; otherwise ask when the
  feature is first used.
- Ask for ratings or purchases only after people have used the app.
