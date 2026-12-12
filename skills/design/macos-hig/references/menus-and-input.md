# Menu bar, menus, keyboard and pointer on macOS

Exact reference for everything a Mac app exposes through menus and input devices: the standard menu bar
(every menu, every item, in order, with shortcuts), how to write and organize menu items, menu bar extras,
context and Dock menus, pop-up vs pull-down buttons, the standard keyboard shortcut table and modifier
conventions, focus and Full Keyboard Access, pointer styles, trackpad and touch-display gestures, undo/redo,
and drag and drop. Use it when building `.commands`, an `NSMenu`, shortcuts, cursors, or drag behavior.

Tables are one item per row; search with rg (for example `rg -n 'Save As' references/` or `rg -n '⌘,'`).

Notation: ⌃ Control, ⌥ Option, ⇧ Shift, ⌘ Command, ⌫ Delete. Shortcuts without a mark come from the HIG
standard shortcut table. **†** = standard AppKit/system default that the HIG table does not list (verify
against the running system before relying on it). "none" = no standard shortcut.

## Contents

- [Menu bar structure](#menu-bar-structure)
- [App menu](#app-menu)
- [File menu](#file-menu)
- [Edit menu](#edit-menu)
- [Format menu](#format-menu)
- [View menu](#view-menu)
- [App-specific menus](#app-specific-menus)
- [Window menu](#window-menu)
- [Help menu](#help-menu)
- [SwiftUI / AppKit mapping for menu bar commands](#swiftui--appkit-mapping-for-menu-bar-commands)
- [Writing and organizing menu items](#writing-and-organizing-menu-items)
- [Dynamic (alternate) menu items](#dynamic-alternate-menu-items)
- [Menu bar extras](#menu-bar-extras)
- [Context menus](#context-menus)
- [Dock menus](#dock-menus)
- [Pop-up vs pull-down buttons](#pop-up-vs-pull-down-buttons)
- [Toolbar and menu bar parity](#toolbar-and-menu-bar-parity)
- [Keyboard: principles and custom shortcuts](#keyboard-principles-and-custom-shortcuts)
- [Standard keyboard shortcuts (full table)](#standard-keyboard-shortcuts-full-table)
- [Focus, Full Keyboard Access, Tab navigation](#focus-full-keyboard-access-tab-navigation)
- [Pointer styles](#pointer-styles)
- [Mouse and trackpad gestures](#mouse-and-trackpad-gestures)
- [Touch-display Macs](#touch-display-macs)
- [Undo and redo](#undo-and-redo)
- [Drag and drop](#drag-and-drop)
- [Siri, Shortcuts and App Intents on Mac](#siri-shortcuts-and-app-intents-on-mac)

## Menu bar structure
<!-- HIG: the-menu-bar -->

The macOS menu bar is always visible (except in full screen, where it slides in when the pointer hits the
top edge), aligned to the leading side. Left to right:

1. Apple menu: system-owned, always first, cannot be modified or removed.
2. **App menu**: title is your short app name, drawn in bold.
3. **File**
4. **Edit**
5. **Format**
6. **View**
7. App-specific menus (zero or more)
8. **Window**
9. **Help**: always the last app menu.
10. Menu bar extras: trailing side, system and third-party.

Rules:
- Keep the system menus and their order. The system implements many standard items for free (e.g. Edit >
  Copy enables itself when text is selected in a standard field).
- Always show the same set of items. When an item can't act right now, **disable (dim) it, don't hide it**;
  people learn what the app can do by browsing menus. If every item in a menu is disabled, the menu itself
  still opens.
- Prefer one-word menu titles; if more than one word, use title case. Under space pressure the system
  tightens spacing and truncates titles, and hides menu bar extras before app menus.
- Support the standard shortcut of every standard item you include; add custom shortcuts sparingly.
- Use the system's standard icons for common actions (Copy, Share, Delete…) wherever they appear.

## App menu
<!-- HIG: the-menu-bar -->

Items that apply to the whole app, not a document or window. In order:

| Item | Shortcut | Notes |
|---|---|---|
| About *AppName* | none | Alone in the first group (separator after it). Short name ≤ 16 chars; no version number in the title. |
| Settings… | ⌘, | App-level settings only; document settings go in File. |
| *App-specific config items* | none | Same group as Settings, after it. |
| Services | none | System submenu (macOS only). |
| Hide *AppName* | ⌘H | Same short name as About. Hides app, activates previously used app. |
| Hide Others | ⌥⌘H | |
| Show All | none | |
| Quit *AppName* | ⌘Q | ⌥ turns it into Quit and Keep Windows (⌥⌘Q †). |

## File menu
<!-- HIG: the-menu-bar, keyboards -->

Managing documents/files. If the app handles no files, rename or remove this menu. In order:

| Item | Shortcut | Notes |
|---|---|---|
| New *Item* | ⌘N | Name the thing created: New Event, New Calendar, New Window. |
| Open… | ⌘O | Ellipsis when it opens a chooser; no ellipsis if it opens the selected item directly. |
| Open Recent ▸ | none | Display names, never paths; most recent first; end with Clear Menu. |
| Close | ⌘W | ⌥ → Close All (⌥⌘W). In tabbed windows Close Tab replaces Close. |
| Close All | ⌥⌘W | ⌥ alternate of Close. |
| Close Tab | ⌘W | ⌥ → Close Other Tabs. In tabbed windows consider also a Close Window item (⇧⌘W †). |
| Close File | ⇧⌘W | Closes a file and all its windows; add if one file can have several views. |
| Save | ⌘S | Autosave periodically. For a new doc, ask for name + location. Multiple formats → format pop-up inside the Save sheet. |
| Save All | ⌥⌘S † | |
| Duplicate | ⇧⌘S | ⌥ → Save As (⌥⇧⌘S †). Prefer Duplicate over Save As / Export / Copy To / Save To, which is clearer about which file is which. |
| Save As… | ⌥⇧⌘S † | ⌥ alternate of Duplicate (see above). |
| Rename… | none | |
| Move To… | none | |
| Export As… | none | Only for formats the app doesn't normally handle; current doc stays open, exported file doesn't open. |
| Revert To ▸ | none | With autosave: recent versions + Browse All Versions; chosen version replaces current doc. |
| Page Setup… | ⇧⌘P | Only for per-document print parameters (paper size, orientation). Global/often-changed params (printer, copies) belong in the Print panel. |
| Print… | ⌘P | Opens the standard Print panel (print, fax, save PDF). |

## Edit menu
<!-- HIG: the-menu-bar, edit-menus, keyboards, undo-and-redo -->

Editing content and the Clipboard; useful even in non-document apps. If Find searches for files/objects
rather than text in the current document, Find may belong in File instead. In order:

| Item | Shortcut | Notes |
|---|---|---|
| Undo *Action* | ⌘Z | Name the target: Undo Typing, Undo Paste and Match Style. |
| Redo *Action* | ⇧⌘Z | Redo Typing, Redo Bold. |
| Cut | ⌘X | Removes selection to Clipboard. |
| Copy | ⌘C | |
| Paste | ⌘V | Clipboard unchanged; repeatable. |
| Paste and Match Style | ⌥⇧⌘V | Keep in the same group as Paste even though less used. |
| Delete | ⌫ | Removes without touching Clipboard. Call it Delete, never Erase or Clear (matches the Delete key). |
| Select All | ⌘A | (Deselect All, if offered: ⇧⌘A.) |
| Find ▸ | none | Submenu; its items follow, in order. |
| Find… | ⌘F | Find submenu |
| Find and Replace… | ⌥⌘F † | Find submenu |
| Find Next | ⌘G | Find submenu |
| Find Previous | ⇧⌘G | Find submenu |
| Use Selection for Find | ⌘E | Find submenu |
| Jump to Selection | ⌘J | Find submenu |
| Spelling and Grammar ▸ | none | Submenu; its items follow, in order. |
| Show Spelling and Grammar | ⌘: | Spelling and Grammar submenu |
| Check Document Now | ⌘; | Spelling and Grammar submenu |
| Check Spelling While Typing | none | Spelling and Grammar submenu |
| Check Grammar With Spelling | none | Spelling and Grammar submenu |
| Correct Spelling Automatically | none | Spelling and Grammar submenu |
| Substitutions ▸ | none | Submenu; its items follow, in order. |
| Show Substitutions | none | Substitutions submenu |
| Smart Copy/Paste | none | Substitutions submenu |
| Smart Quotes | none | Substitutions submenu |
| Smart Dashes | none | Substitutions submenu |
| Smart Links | none | Substitutions submenu |
| Data Detectors | none | Substitutions submenu |
| Text Replacement | none | Substitutions submenu |
| Transformations ▸ | none | Submenu; its items follow, in order. |
| Make Uppercase | none | Transformations submenu |
| Make Lowercase | none | Transformations submenu |
| Capitalize | none | Transformations submenu |
| Speech ▸ | none | Submenu; its items follow, in order. |
| Start Speaking | none | Speech submenu |
| Stop Speaking | none | Speech submenu |
| Start Dictation | system | Added automatically by the system at the bottom. |
| Emoji & Symbols | ⌃⌘Space | Added automatically by the system at the bottom (Character Viewer). |

Edit-menu behavior rules:
- Use the system-provided edit commands; don't build a custom menu that duplicates them, and don't add
  separate on-screen buttons for Cut/Copy/Paste, since they crowd the UI.
- Show only commands that apply: no Copy/Cut without a selection, no Paste with an empty Clipboard (in the
  menu bar, dim them; in context menus, see below).
- Put custom editing commands next to the related system ones (e.g. custom formatting after system
  formatting); keep their labels short verbs.
- Let people select and copy non-editable content text (captions, statuses) but not control labels.
- Distinguish deletion types: Delete = Delete key; Cut = copy to Clipboard then delete.

## Format menu
<!-- HIG: the-menu-bar, keyboards -->

Only for apps with formatted-text editing; otherwise omit. In order:

| Item | Shortcut | Notes |
|---|---|---|
| Font ▸ | none | Submenu; its items follow, in order. |
| Show Fonts | ⌘T | Font submenu |
| Bold | ⌘B | Font submenu |
| Italic | ⌘I | Font submenu |
| Underline | ⌘U | Font submenu |
| Bigger | ⌘+ (⇧⌘=) | Font submenu |
| Smaller | ⌘− | Font submenu |
| Show Colors | ⇧⌘C | Font submenu |
| Copy Style | ⌥⌘C | Font submenu |
| Paste Style | ⌥⌘V | Font submenu |
| Text ▸ | none | Submenu; its items follow, in order. |
| Align Left | ⌘{ | Text submenu |
| Align Center | ⌘\| | Text submenu |
| Justify | none | Text submenu |
| Align Right | ⌘} | Text submenu |
| Writing Direction ▸ | none | Text submenu |
| Show Ruler | none | Text submenu |
| Copy Ruler | ⌃⌘C | Text submenu |
| Paste Ruler | ⌃⌘V | Text submenu |

Use checkmarks in Font to show which styles apply to the selection; consider a Plain item that clears all
styles at once.

## View menu
<!-- HIG: the-menu-bar, keyboards -->

Customizes the appearance of all windows. Never put window navigation/management here (that's Window).
Provide a View menu even if the only item is Enter/Exit Full Screen. In order:

| Item | Shortcut | Notes |
|---|---|---|
| Show/Hide Tab Bar | none | Tab-based windows. |
| Show All Tabs / Exit Tab Overview | ⇧⌘\ † | Mission-Control-like tab overview. |
| Show/Hide Toolbar | ⌥⌘T | |
| Customize Toolbar… | none | |
| Show/Hide Sidebar | ⌃⌘S † | |
| Enter/Exit Full Screen | ⌃⌘F | Only real way into full screen besides the window button; never via Zoom. |

The show/hide titles must reflect current state: toolbar hidden → "Show Toolbar"; visible → "Hide Toolbar".

## App-specific menus
<!-- HIG: the-menu-bar -->

Go between View and Window (e.g. Safari: History, Bookmarks; Mail: Mailbox, Message, Format).
- **Put every custom command in the menu bar**, even if it's also in a toolbar, context menu or button, and
  even if it's advanced or rare. The menu bar is where people search for commands, it enables keyboard
  shortcuts, and it makes commands reachable through Full Keyboard Access.
- Mirror the app's object hierarchy in menu order (Mailbox → Message → Format).
- Order from most general / most used to most specialized.

## Window menu
<!-- HIG: the-menu-bar, keyboards -->

Navigate and arrange windows. Not for customizing appearance (View) or closing (File > Close).
Provide it even for single-window apps: Minimize and Zoom must be reachable by keyboard. In order:

| Item | Shortcut | Notes |
|---|---|---|
| Minimize | ⌘M | ⌥ → Minimize All (⌥⌘M). |
| Minimize All | ⌥⌘M | ⌥ alternate of Minimize. |
| Zoom | none | Toggles content-fit size vs user size. ⌥ → Zoom All. Never use Zoom for full screen. |
| Show Previous Tab | ⌃⇧Tab † | Tabbed windows. |
| Show Next Tab | ⌃Tab † | Tabbed windows. |
| Move Tab to New Window | none | |
| Merge All Windows | none | |
| Enter/Exit Full Screen | ⌃⌘F | Only if the app has **no** View menu; still keep Minimize and Zoom. |
| Bring All to Front | none | ⌥ → Arrange in Front (tiled). Same as clicking the Dock icon. |
| *Open window names* | none | Alphabetical. Don't list panels or modal views. |

Consider items to show/hide your panels here; Fonts and Colors panels are already in Format. Cycling windows
of the frontmost app: ⌘\` next, ⇧⌘\` previous.

## Help menu
<!-- HIG: the-menu-bar, keyboards -->

Trailing end of the menu bar. With Help Book–format docs macOS adds a search field at the top automatically.
⌘? opens the Help menu.

| Item | Notes |
|---|---|
| Send *AppName* Feedback to Apple | Opens Feedback Assistant. |
| *AppName* Help | Opens Help Book content in Help Viewer. |
| *Additional items* | After a separator (release notes, registration). Keep the list short; link from the docs instead if many. |

AppKit: `NSHelpManager`.

## SwiftUI / AppKit mapping for menu bar commands

- SwiftUI: add `.commands { … }` to a `Scene`. `CommandMenu("Name")` creates an app-specific menu (placed
  between View and Window). `CommandGroup(before:/after:/replacing:)` with `CommandGroupPlacement`
  (`.appInfo`, `.appSettings`, `.systemServices`, `.appVisibility`, `.appTermination`, `.newItem`,
  `.saveItem`, `.importExport`, `.printItem`, `.undoRedo`, `.pasteboard`, `.textEditing`,
  `.textFormatting`, `.toolbar`, `.sidebar`, `.windowSize`, `.windowArrangement`, `.help`) edits standard
  menus. Built-in sets: `SidebarCommands()`, `ToolbarCommands()`, `TextEditingCommands()`,
  `TextFormattingCommands()`. A `Settings { }` scene creates App menu > Settings… with ⌘, automatically.
  Shortcuts: `.keyboardShortcut("n", modifiers: [.command, .shift])`.
- AppKit: `NSApplication.mainMenu`, `NSMenu`, `NSMenuItem` (`keyEquivalent`,
  `keyEquivalentModifierMask`, `isAlternate`, `state` for checkmarks). Standard items work through the
  responder chain (`copy(_:)`, `undo:`…); validate with `validateMenuItem(_:)` / `NSMenuItemValidation`
  to dim rather than remove.

## Writing and organizing menu items
<!-- HIG: menus -->

Labels:
- Action items: a verb or verb phrase (View, Close, Select, Sort by Date).
- **Title case**: capitalize every word except articles, coordinating conjunctions and short prepositions;
  always capitalize the last word.
- Drop articles: "View Settings", not "View the Settings".
- **Ellipsis (…, the single character)** when the command needs more input before completing (opens a
  dialog, sheet, chooser): Settings…, Print…, Save As…, Rename…, Export As…. No ellipsis for commands that
  act immediately or just show a window/panel that needs no further input to complete the command.
- Unavailable → dimmed and inert (in menu bar menus). Menus and submenus stay openable even when all their
  items are disabled.
- Keyboard shortcuts are shown in menu bar menus (not in context menus).

Icons:
- Use icons sparingly and only when one clearly fits: key actions, file-system locations, devices, visual
  concepts (rotate, flip), user content (folders, documents). Use the system's standard symbols for common
  actions.
- All items in a group get icons, or none do.

Organization:
- Most important / frequent items first: people scan from the top.
- Group related items, separate groups with separators. Keep logically related commands together even if
  usage differs (Paste and Match Style stays with Copy/Cut/Paste).
- Watch length: split an overlong menu into separate menus or use a submenu. Exception: user-generated or
  dynamic menus (History, Bookmarks) may be long and scroll.

Submenus (indicated by a trailing chevron):
- Use sparingly; consider one when a term repeats in more than two items of a group ("Sort by ▸ Date,
  Score, Time"), and reuse the repeated term as the parent label.
- **One level deep**; if a submenu exceeds ~5 items, consider a separate menu.
- The parent item stays enabled even if all children are disabled.
- Use a submenu, never indentation, to show hierarchy.

Toggled items:
- Either a changeable label (Show Map ↔ Hide Map), adding a verb if the label could read as state
  (Turn HDR On / Turn HDR Off), or a checkmark for attributes in effect (Font styles).
- Or list both states as separate items when seeing both helps (only the applicable one enabled).
- Offer a "clear all" item (Plain) when several toggles can stack.

Avoid: hiding unavailable menu bar items; articles in labels; sentence case; indented pseudo-hierarchy;
multi-level submenus; random decorative icons; icons on only some items of a group.

## Dynamic (alternate) menu items
<!-- HIG: the-menu-bar -->

An item that changes when a modifier is held while the menu is open (Minimize → Minimize All with ⌥).
- Never the only way to do something, since they're invisible by default.
- Use mainly in menu bar menus, not in context or Dock menus (even less discoverable there).
- Require exactly one modifier key.
- macOS sizes the menu to the widest item, alternates included. AppKit: `NSMenuItem.isAlternate`.

## Menu bar extras
<!-- HIG: the-menu-bar -->

An icon on the trailing side of the menu bar exposing app functionality while the app runs, even when not
frontmost. SwiftUI `MenuBarExtra`; AppKit `NSStatusBar` / `NSStatusItem`.
- **Menu bar height is 24 pt.** Use an SF Symbol or a template icon (black + clear); the system recolors it
  for light/dark menu bars and the selected state.
- **Clicking shows a menu, not a popover** (`.menuBarExtraStyle(.menu)`). Use the popover-like
  `.window` style only when the functionality is too complex for a menu.
- **The user decides whether it appears**: provide a setting in the app's Settings window (optionally offer
  it during setup).
- Don't rely on it being visible: the system hides extras when space is tight, and you can't predict
  position or neighbors.
- Expose the same functions elsewhere too, e.g. a Dock menu, which is always available while running.

## Context menus
<!-- HIG: context-menus, edit-menus -->

Opened with secondary click (two-finger click / Control-click), or touch-and-hold on a touch display.
On Mac often called "contextual menus". SwiftUI `.contextMenu { }`; AppKit `NSView.menu`,
`NSMenu.popUpContextMenu(_:with:for:)`.
- Only the most relevant, frequent commands for the clicked item, not advanced or rare ones (Mail message:
  reply, move; not mailbox management).
- Keep it short; at most ~3 groups separated by separators.
- **Every context-menu command must also exist in the menu bar** (and ideally in the main UI).
- Offer context menus consistently on all similar objects across the app.
- **Hide unavailable items, don't dim them**. Exception on macOS: Cut, Copy, Paste may appear dimmed.
- **Don't show keyboard shortcuts** in context menus; show them in the menu bar.
- Most frequent items nearest the pointer at open; if the menu opens upward, consider reversing order.
- Submenus: one level max, with a predictable title.
- Title only when it clarifies scope (e.g. "3 Messages").
- Use standard system icons for Copy, Share, Delete, etc.

Avoid: context-menu-only commands; dimmed irrelevant items; long menus; nested submenus; shortcuts shown.

## Dock menus
<!-- HIG: dock-menus -->

Secondary-click (or Control-click) on the Dock icon shows system items plus yours.
AppKit: `NSApplicationDelegate.applicationDockMenu(_:)`.
- Add a few high-value items: open/recent windows, and actions useful when the app isn't frontmost or has
  no windows (Mail: Get New Mail, New Message).
- Every Dock-menu command must also exist in the menu bar or UI.
- Label and group like any menu; avoid dynamic (modifier) items here.

## Pop-up vs pull-down buttons
<!-- HIG: pop-up-buttons, pull-down-buttons -->

| | Pop-up button | Pull-down button |
|---|---|---|
| Content | Flat list of **mutually exclusive options/states** | **Commands or items** related to the button's purpose |
| After choice | Menu closes; button shows the selection | Menu closes; action runs; button label unchanged |
| Multiple selection / submenus | No | Yes |
| SwiftUI | `Picker` with `.pickerStyle(.menu)` | `Menu` |
| AppKit | `NSPopUpButton` | `NSPopUpButton` with `pullsDown = true` |

Pop-up rules: provide a sensible default selection; make options predictable via a label or descriptive
title; good when space is tight; add a "Custom…" item for occasional extra choices rather than cluttering.

Pull-down rules: aim for ≥ 3 items (for 1–2 use buttons/toggles); don't hide a view's primary actions in
one pull-down; menu title only if it adds meaning; mark destructive items (red) and confirm them; symbols
after labels only when they clarify. Examples: Add ▸ (what to add), Sort ▸ (attribute), Back ▸ (history).

## Toolbar and menu bar parity
<!-- HIG: toolbars -->

- **Every toolbar item must also be a menu bar command**, since people can hide or customize the toolbar.
  Not every menu command needs a toolbar item.
- The system adds an overflow menu automatically when items don't fit; never add one manually, and don't
  design layouts that overflow at default size. Define which items move to overflow first.
- A More menu (trailing) holds lower-priority actions; add only if needed.
- Leading-edge document menu can hold Duplicate, Rename, Move, Export (mirror of File menu items).
- Provide View > Customize Toolbar when you allow customization.

## Keyboard: principles and custom shortcuts
<!-- HIG: keyboards -->

- Mac users keep a keyboard at hand; support Full Keyboard Access (AppKit
  `NSApplication.isFullKeyboardAccessEnabled`) and test with it on.
- **Don't repurpose standard shortcuts.** Only when the standard action can't exist in your app (no text
  styling → ⌘I may become Get Info).
- Custom shortcuts only for the most frequent app-specific commands; too many makes the app feel hard.
- Don't build a new shortcut by adding a modifier to an existing one for an unrelated command (⇧⌘Z for
  something that isn't undo/redo confuses people).
- Expected modifier behaviors: ⌘-drag moves items as a group; ⇧ during drag-resize keeps aspect ratio;
  holding an arrow key nudges the selection by the smallest app unit; ⌥-drag copies.

Modifiers:

| Key | Symbol | Use |
|---|---|---|
| Command | ⌘ | Primary modifier for custom shortcuts. |
| Shift | ⇧ | Secondary modifier, for a variant of a related shortcut. |
| Option | ⌥ | Sparingly: less common commands, power features. |
| Control | ⌃ | Avoid: the system uses it for focus movement, screenshots, etc. |

- **Display order: Control, Option, Shift, Command** (⌃⌥⇧⌘K).
- Don't write ⇧ for the upper character of a two-character key: Help is ⌘?, not ⇧⌘/.
- Prefer ⌘ + letter. Avoid extra modifiers on punctuation not present on all layouts (French: ⌥5 types "{").
- The system localizes shortcuts for the attached keyboard and mirrors them in RTL layouts; don't
  hand-localize.
- SwiftUI `KeyboardShortcut` / `.keyboardShortcut(_:modifiers:)`; AppKit `NSMenuItem.keyEquivalent`.

Avoid: overriding ⌘Q/⌘W/⌘Z/⌘C/⌘V/⌘S/⌘P/⌘H/⌘M/⌘, or any ⌃/⌘Space, ⌘Tab, ⌥⌘Esc, ⌃F1–F7, ⇧⌘3/4
system chords; Control-based app shortcuts.

## Standard keyboard shortcuts (full table)
<!-- HIG: keyboards -->

| Shortcut | Expected action |
|---|---|
| ⌘Space | Show/hide Spotlight |
| ⌥⌘Space | Spotlight results window |
| ⌃⌘Space | Special Characters (Emoji & Symbols) |
| ⇧⌘Space | Varies (reserved) |
| [modifier]-⌘Space | Varies (reserved) |
| ⌃Space | Previous input source |
| ⌃⌥Space | Next input source |
| ⇧Tab | Move focus backward through controls |
| ⌘Tab | Next app in recently used order |
| ⇧⌘Tab | Previous app in recently used order |
| ⌃Tab | Focus next group of controls (or next table when Tab moves between cells) |
| ⌃⇧Tab | Focus previous group of controls (or previous table when Tab moves between cells) |
| Esc | Cancel current action or process |
| ⌘. | Cancel an operation |
| ⌥⌘Esc | Force Quit dialog |
| ⌃⌘Eject | Quit all apps and restart |
| ⌃⌥⌘Eject | Quit all apps and shut down |
| ⌃F1 | Toggle Full Keyboard Access |
| ⌃F2 | Focus menu bar |
| ⌃F3 | Focus Dock |
| ⌃F4 | Focus active (next) window |
| ⌃⇧F4 | Focus previous window |
| ⌃F5 | Focus toolbar |
| ⌘F5 | VoiceOver on/off |
| ⌃F6 | Focus first (next) panel |
| ⌃⇧F6 | Focus previous panel |
| ⌃F7 | Temporarily override keyboard access mode |
| F8 | Varies |
| F9 | Varies |
| F10 | Varies |
| F11 | Show desktop |
| F12 | Dashboard (legacy) |
| ⌘\` | Next window of frontmost app |
| ⇧⌘\` | Previous window of frontmost app |
| ⌥⌘\` | Focus the window drawer (legacy) |
| ⌘− | Decrease size of selection |
| ⌘+ (⇧⌘=) | Increase size of selection |
| ⌥⌘− | Screen zoom out (when zoom on) |
| ⌥⌘= | Screen zoom in (when zoom on) |
| ⌥⌘8 | Screen zoom on/off |
| ⌃⌥⌘8 | Invert screen colors |
| ⌃⌥⌘, | Decrease screen contrast |
| ⌃⌥⌘. | Increase screen contrast |
| ⌥⌘/ | Font smoothing on/off |
| ⌘{ | Align left |
| ⌘\| | Align center |
| ⌘} | Align right |
| ⌘: | Spelling window |
| ⌘; | Find misspelled words |
| ⌘, | App settings |
| ⌘? | Help menu |
| ⇧⌘3 | Screenshot to file |
| ⌃⇧⌘3 | Screenshot to Clipboard |
| ⇧⌘4 | Selection screenshot to file |
| ⌃⇧⌘4 | Selection screenshot to Clipboard |
| ⌘A | Select all |
| ⇧⌘A | Deselect all |
| ⌘B | Bold |
| ⌘C | Copy |
| ⇧⌘C | Colors window |
| ⌥⌘C | Copy style |
| ⌃⌘C | Copy formatting settings |
| ⌥⌘D | Show/hide Dock |
| ⌃⌘D | Dictionary definition of selected word |
| ⌘E | Use selection for Find |
| ⌘F | Find window |
| ⌥⌘F | Jump to search field (apps with in-document Find typically use it for Find and Replace †) |
| ⌃⌘F | Enter full screen |
| ⌘G | Find next |
| ⇧⌘G | Find previous |
| ⌘H | Hide app |
| ⌥⌘H | Hide others |
| ⌘I | Italic, or Get Info in apps without text styling |
| ⌥⌘I | Inspector window |
| ⌘J | Scroll to selection |
| ⌘M | Minimize window |
| ⌥⌘M | Minimize all windows of app |
| ⌘N | New document |
| ⌘O | Open dialog |
| ⌘P | Print |
| ⇧⌘P | Page Setup |
| ⌘Q | Quit app |
| ⇧⌘Q | Log out |
| ⌥⇧⌘Q | Log out without confirmation |
| ⌘S | Save |
| ⇧⌘S | Duplicate (or Save As) |
| ⌘T | Fonts window |
| ⌥⌘T | Show/hide toolbar |
| ⌘U | Underline |
| ⌘V | Paste |
| ⇧⌘V | Paste as… (e.g. Paste as Quotation) |
| ⌥⌘V | Paste style (apply style of one object to selection) |
| ⌥⇧⌘V | Paste and Match Style |
| ⌃⌘V | Apply formatting settings |
| ⌘W | Close window |
| ⇧⌘W | Close file and its windows |
| ⌥⌘W | Close all windows |
| ⌘X | Cut |
| ⌘Z | Undo |
| ⇧⌘Z | Redo |
| ⌘→ | Keyboard layout: Roman script |
| ⌘← | Keyboard layout: system script |
| ⇧→ | Extend selection one character to the right |
| ⇧← | Extend selection one character to the left |
| ⌥⇧→ | Extend selection to end of word, then next word |
| ⌥⇧← | Extend selection to start of word, then previous word |
| ⇧⌘→ | Extend selection to end of line (next semantic unit) |
| ⇧⌘← | Extend selection to start of line (previous semantic unit) |
| ⇧↑ | Extend selection one line up at same x |
| ⇧↓ | Extend selection one line down at same x |
| ⌥⇧↑ | Extend selection to start of paragraph, then next |
| ⌥⇧↓ | Extend selection to end of paragraph, then next |
| ⇧⌘↑ | Extend selection to start of document |
| ⇧⌘↓ | Extend selection to end of document |
| ⌃ + arrow | Move focus to another value/cell within a view (table) |

## Focus, Full Keyboard Access, Tab navigation
<!-- HIG: focus-and-selection, keyboards -->

- macOS shows keyboard focus with a **focus ring** (color: `NSColor.keyboardFocusIndicatorColor`) or a
  **highlight**. Use the system effects; custom focus visuals only if unavoidable.
- **Focus ring for text and search fields; row highlight for lists, tables, collections.** Focused list
  selection = accent-color background with white text; when the list isn't focused, selection turns gray
  with standard text color (`NSTableView`/`List` do this automatically).
- Tab / ⇧Tab move through the key-view loop; ⌃Tab / ⌃⇧Tab jump between groups (or out of a table where
  Tab moves between cells). With Full Keyboard Access on, Tab reaches every control, so you only need to
  make **content** focusable (list items, text fields, search fields, custom canvases), not buttons,
  sliders, toggles.
- Keep a logical order: leading→trailing, top→bottom. SwiftUI: `.focusable()`, `@FocusState` +
  `.focused(_:)`, `.focusSection()`, `.focusEffectDisabled()`. AppKit: `nextKeyView`,
  `acceptsFirstResponder`, `canBecomeKeyView`, `focusRingType`.
- Don't move focus on your own. Exception: during discrete keyboard navigation, if the focused item
  disappears, move focus to an adjacent item; otherwise just hide the indicator.
- Menu bar commands are the keyboard path to all features (⌃F2 focuses the menu bar), which is why every
  command must live there.

## Pointer styles
<!-- HIG: pointing-devices -->

Use standard pointers to signal interactivity or drag result. SwiftUI `.pointerStyle(_:)` with
`PointerStyle`; AppKit `NSCursor`.

| Pointer | Meaning | SwiftUI `PointerStyle` | AppKit `NSCursor` |
|---|---|---|---|
| Arrow | Default selecting/interacting | `.default` | `.arrow` |
| Open hand | Content can be dragged to reposition | `.grabIdle` | `.openHand` |
| Closed hand | Dragging to reposition | `.grabActive` | `.closedHand` |
| Context menu | Context menu available (usually only while ⌃ held) | none | `.contextualMenu` |
| Crosshair | Precise rectangular selection | `.rectSelection` | `.crosshair` |
| Disappearing item | Dragged item will vanish on drop (original reference unaffected) | none | `.disappearingItem` |
| Drag copy (+) | Drop duplicates; shown while ⌥ held during drag | none | `.dragCopy` |
| Drag link | Drop creates an alias; ⌥⌘ held during drag | none | `.dragLink` |
| I-beam | Text selection/insertion, horizontal | `.horizontalText` | `.iBeam` |
| Vertical I-beam | Text in vertical layout | `.verticalText` | `.iBeamCursorForVerticalLayout` |
| Operation not allowed | Can't drop here | none | `.operationNotAllowed` |
| Pointing hand | Link (URL, document) | `.link` | `.pointingHand` |
| Column resize (left/right/both) | Move a vertical divider | `.columnResize`, `.columnResize(directions:)` | `.columnResize`, `columnResize(directions:)` |
| Row resize (up/down/both) | Move a horizontal divider | `.rowResize`, `.rowResize(directions:)` | `.rowResize`, `rowResize(directions:)` |
| Frame resize (N, S, E, W, NE, NW, SE, SW, and two-way pairs) | Resize window/frame edge or corner; one-way variant when at min/max size | `.frameResize(position:directions:)` | `frameResize(position:directions:)` |
| Zoom in / out | Magnify / reduce canvas | `.zoomIn` / `.zoomOut` | `.zoomIn` / `.zoomOut` |

Custom pointer rules: keep shapes simple and instantly readable; use them consistently across similar
areas; no decorative effects; no instructional text attached to the pointer; useful annotations (x/y,
width × height during resize) are fine. Let the pointer reveal controls that auto-hide (e.g. playback
controls), and keep modifier-key behavior identical whether dragging with pointer or touch.

## Mouse and trackpad gestures
<!-- HIG: pointing-devices, gestures -->

Don't redefine system gestures (people customize them; Dock, Mission Control must keep working). Respond
the same way the system does, e.g. "swipe between pages" must behave alike for pages, web pages, images.

| Gesture | Expected behavior | Mouse | Trackpad |
|---|---|---|---|
| Primary click | Select/activate | ✓ | ✓ |
| Secondary click | Context menu | ✓ | ✓ |
| Scroll | Move content in any direction | ✓ | ✓ |
| Smart zoom | Zoom content (page, PDF) | ✓ | ✓ |
| Swipe between pages | Back/forward between pages | ✓ | ✓ |
| Swipe between full-screen apps | Switch spaces | ✓ | ✓ |
| Mission Control | Two-finger double-tap (mouse) / 3–4-finger swipe up | ✓ | ✓ |
| Lookup & data detectors | Force click or three-finger tap | | ✓ |
| Tap to click | Primary click by tap | | ✓ |
| Force click | Quick Look / lookup; variable pressure controls | | ✓ |
| Pinch | Zoom in/out | | ✓ |
| Two-finger rotate | Rotate content | | ✓ |
| Swipe from edge | Notification Center | | ✓ |
| 3–4-finger swipe down | App Exposé | | ✓ |
| Thumb + 3 fingers pinch / spread | Apps list / Show Desktop | | ✓ |

Support in your content where relevant: scroll, pinch-zoom, smart zoom, rotate, swipe between pages, force
click. Custom gestures only for frequent specialized tasks; they must be discoverable, easy, distinct, and
never the only way to do something. Show when a gesture is unavailable (e.g. locked object) rather than
silently ignoring it.

## Touch-display Macs
<!-- HIG: gestures, pointing-devices -->

Touch is a **secondary** input on Mac (touch displays, Sidecar). Keyboard and pointer stay primary.

| Action | Trackpad | Touch display |
|---|---|---|
| Select | Primary click | Tap |
| Open | Double click | Double tap |
| Scroll | Two fingers slide | One finger slide |
| Zoom | Pinch | Pinch |
| Rotate | Two fingers around each other | Same |
| Context menu | Secondary click | Touch and hold |
| Drag | Click and drag | Touch and hold, then drag |

- **Keep layout and control sizes identical** for touch; people switch inputs constantly.
- **Enlarge tap targets, not controls**: targets should extend beyond visual bounds. Standard controls
  already do this.
- For small/dense controls consider an expandable touch variant that appears on tap and lingers briefly
  after lift; standard steppers, sliders and dials do this automatically.
- Every feature must work with keyboard + pointer; conversely give touch equivalents for pointer-only
  interactions (⇧-drag, hover menus).
- Custom gestures must work on both touch and trackpad; reuse gestures already known from iPhone/iPad/
  trackpad; test for conflicts with system gestures.
- **Hover-revealed controls:** add touch support only for essential ones (not tooltips, not things already
  doable by touch like swipe-scrolling a carousel). Don't make them permanently visible.
  - Tap the control's general area to reveal it; show only controls relevant to that content; hide again
    when done or after a few seconds of no use.
  - Keep the current selection when revealing and using the control.
  - Also put essential hidden controls in a short **context menu** (touch-and-hold opens it).
  - Sidebar: tapping a section header/row reveals its hidden controls (and performs the normal click
    action, e.g. collapse); keep them until touch leaves the sidebar or a pointer is used; a tap on the
    hidden control's spot reveals it without activating; a second tap activates.
  - Tabbed window: any tap in the window reveals the selected tab's close button until pointer use
    resumes; after closing a tab by touch, show the close button on the newly selected tab.

## Undo and redo
<!-- HIG: undo-and-redo, edit-menus -->

- Undo/Redo at the **top of the Edit menu**, ⌘Z / ⇧⌘Z.
- Name the action in the title (Undo Typing, Redo Bold): `UndoManager.setActionName(_:)`; SwiftUI
  `@Environment(\.undoManager)`.
- Show the result: if the change is offscreen, scroll/select to reveal it so people don't undo repeatedly.
- Unlimited depth back to a logical checkpoint (open/save); don't cap needlessly.
- Consider batching related micro-changes (slider drags of one property) into one undo step, and a way to
  revert all changes since open/save (File > Revert To).
- Menus don't confirm actions, so undo is the safety net, so make menu, edit and drag-and-drop actions
  undoable.
- Dedicated undo/redo buttons only if really needed: standard symbols, in the toolbar.

## Drag and drop
<!-- HIG: drag-and-drop, pointing-devices -->

SwiftUI `.draggable(_:)`, `.dropDestination(for:action:isTargeted:)`, `.onDrag`, `.onDrop`,
`.springLoadingBehavior(_:)`; AppKit `NSDraggingSource`, `NSDraggingDestination`, `NSDraggingItem`,
`NSSpringLoadingDestination`. On Mac, drag also works via Full Keyboard Access, VoiceOver, touch, and
Universal Control (Mac ↔ iPad).

Semantics:
- Same container → **move**; different container → **copy**; between apps → always copy.
- **⌥ held at drop time** forces a copy within the same container (check at drop, not at drag start).
- Prefer the default least likely to lose data. Support undo of drops; confirm only irreversible drops
  (Finder confirms dropping into a write-only folder).
- Support multi-item drags; macOS also allows gathering items from several apps into one drag.
- Always offer a non-drag alternative (menu commands like Copy / Move To).

Source side:
- Show a translucent drag image after ~**3 pt** of movement; keep it until drop. Optionally morph it to
  preview the result (e.g. final size) or flock multiple items, but no constant radical changes.
- Provide multiple representations, richest first (native object → PDF → PNG → JPEG).
- **Background selections:** let people drag selected content from an inactive window without activating
  it; let them drag an unselected item from an inactive window without disturbing its selection.
- Select-and-drag in one motion (no pause needed) for single items.
- Support dragging to the **Finder** in a format your app can reopen (Calendar → `.ics`); otherwise
  produce a **clipping** (e.g. text clipping; unrelated to the Clipboard).

Destination side:
- Highlight / show an insertion point only while hovering a destination that can accept; no feedback or a
  not-allowed indicator otherwise; remove highlight when the drag leaves. One destination highlighted at a
  time.
- **Pointer feedback:** `dragCopy` for copy, `dragLink` for alias, `disappearingItem` when the drop removes
  the item from a list, `operationNotAllowed` when the drop is invalid.
- **Badge**: a small filled oval with the item count during multi-item drags; update it if the destination
  accepts only some items.
- Auto-scroll a scrolling destination while dragging inside it; stop once the drag leaves.
- Take the richest representation you support; extract only the relevant part (contact → name + email).
- Show progress (and a placeholder at the drop spot in lists/tables) for slow transfers; show progress
  when a drop starts a task (e.g. printing).
- Text: keep source styling if the destination supports it, else adopt destination style.
- After drop: dropped content stays selected in the destination; deselect in the source (different
  container), remove selection from the remaining original after an in-container copy.
- Failed/invalid drop: animate the item back to its source, or scale up and fade out.
- **Spring loading:** let buttons/segmented controls activate when content is dragged over them and the
  user force-clicks (Magic Trackpad) while holding, e.g. Calendar's Day/Week/Month segments.

Avoid: drag as the only path; drops that silently lose data; highlight on non-accepting targets; forcing
window activation to drag a background selection.

## Siri, Shortcuts and App Intents on Mac
<!-- HIG: siri, app-shortcuts -->

- **App Shortcuts (the prebuilt, phrase-activated kind) aren't supported on macOS**, but App Intents
  actions are: people combine them in the Shortcuts app on Mac, and Siri/Spotlight can surface them.
- Expose the app's most common actions as `AppIntent`s and content as `AppEntity`s; adopt app schemas if
  your domain (mail, photos, music…) has them. Use familiar terms for intents and entities.
- Intents complement (never replace) menu commands: every action reachable by Siri still needs a menu
  bar item and, if frequent, a keyboard shortcut.
- Siri dialog: concise, device-independent, no app name (system attributes it), no ads, specific errors.
  Refer to "Siri" by name; capitalize "Shortcuts" (the app) and "App Shortcuts"; lowercase "a shortcut".
