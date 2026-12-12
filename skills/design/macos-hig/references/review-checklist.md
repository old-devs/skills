# macOS HIG review checklist

The pass-by-pass checklist design-review runs on a Mac UI. Each item is a yes/no question; a "no" is a candidate finding, confirmed against the evidence before it is reported. Severity comes from design-review's rubric (S1 blocker, S2 major, S3 minor), with the macOS examples in `review-notes.md`: an accessibility "no" is S1 when it blocks a core feature for keyboard or VoiceOver users, and S2 otherwise. The sections follow the review passes in order (structure, commands, controls, presentation, visuals, states, accessibility, archetype specifics). Items are one per line, so `rg -n '<topic>'` finds them.

## Contents
- [Structure and windows](#structure-and-windows)
- [Menu bar and commands](#menu-bar-and-commands)
- [Keyboard and pointer](#keyboard-and-pointer)
- [Toolbar](#toolbar)
- [Controls](#controls)
- [Presentation and modality](#presentation-and-modality)
- [Visual foundations](#visual-foundations)
- [States and feedback](#states-and-feedback)
- [Settings](#settings)
- [Documents and files](#documents-and-files)
- [Menu bar extras](#menu-bar-extras)
- [Accessibility](#accessibility)
- [Web-tech specifics](#web-tech-specifics)

## Structure and windows
- [ ] The app uses the right archetype: library (sidebar + content + optional inspector), document-based, menu bar utility, or single-purpose utility.
- [ ] Navigation lives in a leading sidebar with no more than two levels, not in a bottom tab bar, a hamburger menu or drill-down-only navigation.
- [ ] Properties of the selection appear in a trailing inspector that can be hidden.
- [ ] The window is resizable and has a minimum size that keeps the toolbar and panes usable. The default size fits the content without large empty areas.
- [ ] The sidebar collapses or hides as the window narrows, and people can show it again from the toolbar, the View menu and a shortcut.
- [ ] Split-view dividers are thin (1 pt), and panes have min/max sizes so dividers never disappear.
- [ ] The window title is the document or context name, not the app name.
- [ ] No critical controls or information sit at the bottom of the window or sidebar. A bottom bar, if any, shows only small status text.
- [ ] Full screen uses the system mechanism (green button, View > Enter Full Screen, ⌃⌘F), and the app stays fully usable while the menu bar is hidden.
- [ ] Window size, position, sidebar state and selection are restored on relaunch.
- [ ] Custom window chrome, if any, still shows the key, main and inactive appearances correctly. Traffic lights never overlap toolbar items.

## Menu bar and commands
- [ ] Standard menus appear in order: App, File, Edit, Format (if text formatting), View, app-specific menus, Window, Help.
- [ ] The App menu contains About *App* first, then Settings… (⌘,), Services, Hide *App* (⌘H), Hide Others (⌥⌘H), Show All, and Quit *App* (⌘Q).
- [ ] Every command reachable from the toolbar, context menus or buttons also exists in the menu bar.
- [ ] Standard items use their standard shortcuts (⌘N, ⌘O, ⌘W, ⌘S, ⌘Z, ⇧⌘Z, ⌘X/C/V, ⌘A, ⌘F, ⌘P…), and none of them is reassigned.
- [ ] Menu item titles are verbs or verb phrases in title case, with an ellipsis (…) when the command needs more input.
- [ ] Menu items are disabled, not hidden, when they don't apply. Show/hide items reflect the current state ("Show Sidebar" / "Hide Sidebar").
- [ ] A View menu exists, along with a Window menu (even for single-window apps) and a Help menu.
- [ ] Context menus are short, contain only commands relevant to the clicked item, and use the same titles as the menu bar.
- [ ] A Dock menu offers useful app-specific commands where they make sense.

## Keyboard and pointer
- [ ] Every frequently used command has a shortcut built on ⌘, with modifiers listed in the order ⌃ ⌥ ⇧ ⌘.
- [ ] Tab and Shift-Tab move focus through controls, with a visible focus ring. Full Keyboard Access works.
- [ ] Return activates the default button and Esc cancels a sheet, dialog or popover.
- [ ] Lists and tables support arrow keys, ⌘A, Shift/⌘-click multiple selection, type-to-select, and Delete where deletion is allowed.
- [ ] The pointer is the arrow on controls. The pointing hand appears only on real links. Resize, I-beam and drag pointers match the operation.
- [ ] Right-click (Control-click) opens context menus wherever objects can be acted on.
- [ ] Drag and drop works within the app, between apps and to and from the Finder, with drop-target highlighting and multi-item badges.
- [ ] Hover-only controls are also reachable by keyboard, through a context menu, and by tapping on touch-display Macs.

## Toolbar
- [ ] The toolbar is a system toolbar with SF Symbols and no custom borders, grouped by function, and without overcrowding.
- [ ] Navigation sits on the leading side, actions on the trailing side, search at the trailing end, and at most one prominent (tinted) item.
- [ ] Apps with many commands let people customize the toolbar.
- [ ] The toolbar contains no settings button, checkboxes, switches, radio buttons, square/gradient buttons, help button or image buttons.
- [ ] Icon-only toolbar items have tooltips and accessibility labels.

## Controls
- [ ] On/off settings use checkboxes. Switches appear only for emphasized group settings or as mini switches in grouped forms.
- [ ] 2–5 exclusive options use radio buttons or a segmented control. Six or more use a pop-up button.
- [ ] Pop-up buttons pick a value, and pull-down buttons offer a list of actions.
- [ ] Segmented controls are not used for main-area view switching (a tab view is).
- [ ] Buttons that open another window or view to collect input end with "…".
- [ ] A dialog has exactly one default button. Destructive actions are never the default and use the destructive style.
- [ ] Labels use sentence case and end with a colon. Button and menu titles use title case.
- [ ] Table columns are sortable by clicking the header and are resizable. Hierarchical data uses an outline view.
- [ ] Control sizes are consistent within a view (regular by default, small or mini for dense panels and inspectors).
- [ ] Square, gradient, help and image buttons appear only inside the window body, next to the view they act on.

## Presentation and modality
- [ ] Sheets are used for short tasks scoped to one window, and other app windows stay usable while a sheet is open.
- [ ] Popovers are used for transient, control-anchored content and close when focus moves elsewhere. Detachable popovers become panels.
- [ ] Panels (not sheets) are used for tools people use repeatedly while observing results (Find & Replace, inspectors, Fonts, Colors).
- [ ] Alerts are rare and reserved for consequential decisions. Titles are specific, buttons are verbs ("Delete", "Don't Save"), and "Cancel" is present when the action can be abandoned. The caution symbol is used only for possible unexpected data loss.
- [ ] No modal flow is stacked on top of another modal flow.

## Visual foundations
- [ ] UI text uses the system font and text styles (Body 13 pt), and nothing is smaller than 10 pt.
- [ ] Colors are semantic or system colors. No hard-coded hex is used for text, backgrounds, separators or selection.
- [ ] The appearance is correct in Light, Dark, Increase Contrast and Reduce Transparency, and in inactive windows (unemphasized selection).
- [ ] The accent color is used sparingly, and the UI still looks right when the user picks another accent color or graphite.
- [ ] Liquid Glass and materials appear only on the navigation and control layer (toolbar, sidebar, popovers, menus), never on content. Custom glass is rare.
- [ ] SF Symbols match the weight and scale of adjacent text. Color in symbols carries meaning.
- [ ] Spacing is consistent: about 20 pt window margins, 8-pt-based spacing, and aligned leading edges.
- [ ] Information density is comfortable and Mac-like, without iOS-sized rows, cards or hero headers.

## States and feedback
- [ ] Empty states explain what to do next and offer the primary action.
- [ ] Loading shows content as soon as possible, with a spinner for indeterminate background work and a progress bar for known durations. Spinners have no label.
- [ ] Errors appear inline next to their cause, and alerts are used only when the person must decide something.
- [ ] Undo and redo cover edits and deletions, so destructive confirmations stay rare.
- [ ] There is no splash screen and no blocking onboarding, and permission requests come in context.
- [ ] Notifications are reserved for timely events that happen outside the app's focus.

## Settings
- [ ] Settings open from the App menu with ⌘,. The toolbar has no settings button.
- [ ] The settings window has a non-customizable toolbar of panes (when there are several) that always highlights the active pane.
- [ ] The window title is the pane name, or "*App* Settings" when there is a single pane. Minimize and zoom are dimmed.
- [ ] The window reopens on the last viewed pane. Settings apply immediately, with no OK/Apply button.

## Documents and files
- [ ] New documents are named "Untitled", and autosave plus versions are on (with Revert To, Duplicate, Rename…, Move To…).
- [ ] When autosave is off, unsaved changes show as a dot in the close button and in the Window menu entry.
- [ ] Open and Save use the system panels. Open Recent exists. Custom options go in an accessory view.
- [ ] Dragging content to the Finder produces a file the app can open again.

## Menu bar extras
- [ ] The icon is a template image or SF Symbol sized for the 24 pt menu bar, and it looks right in light and dark menu bars and when selected.
- [ ] Clicking it opens a menu, not a popover, unless the content truly can't fit in a menu.
- [ ] People choose whether it appears (a setting, optionally offered during setup). The app doesn't depend on it being visible, and the same functions are reachable another way (a Dock menu or the main window).

## Accessibility
- [ ] Every control has an accessibility label. Icon-only controls also have tooltips.
- [ ] No control has an empty label (`Picker("")`, `TextField("")`, `Toggle("")`): keep a real label and hide it visually with `.labelsHidden()` so VoiceOver still reads it.
- [ ] The VoiceOver reading order follows the visual order. Custom controls expose the right roles, values and actions.
- [ ] Text contrast is at least 4.5:1 up to 17 pt and 3:1 for larger or bold text, in both appearances.
- [ ] Information isn't conveyed by color alone.
- [ ] Animations respect Reduce Motion, and translucency respects Reduce Transparency.
- [ ] Hit areas are at least 20×20 pt (28×28 pt default), with roughly 12 pt between bezeled controls.

## Web-tech specifics
- [ ] Electron or Tauri apps set a real application menu and use native context menus, dialogs, notifications and a native tray or menu bar extra.
- [ ] The window uses the native frame or `hiddenInset`/overlay title bar with correctly positioned traffic lights and a draggable title region.
- [ ] Chrome text is not selectable (`user-select: none`). Buttons use `cursor: default`. There are no web focus outlines, only a macOS-style focus ring.
- [ ] Shortcuts use ⌘ (Meta), not Ctrl, and the browser's own shortcuts don't leak through (⌘R reload, ⌘W closing the wrong thing).
- [ ] Light and dark tokens follow `prefers-color-scheme`. `prefers-contrast` and `prefers-reduced-motion` are honored.
