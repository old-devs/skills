# Controls and content views on macOS

Use this file to choose the right macOS control for an input or display need, and to configure it the way Mac users expect: button types and roles, toggles, segmented controls, sliders, steppers, text entry, pickers, wells, labels, disclosure controls, lists, tables and outline views, collections, progress and level indicators, charts, and text, image, and web views. SwiftUI APIs come first, AppKit second.

## Contents

- [Quick decision table](#quick-decision-table)
- [General sizing and spacing](#general-sizing-and-spacing)
- [Buttons](#buttons)
- [Toggles: switch, checkbox, radio buttons](#toggles-switch-checkbox-radio-buttons)
- [Segmented controls](#segmented-controls)
- [Sliders](#sliders)
- [Steppers](#steppers)
- [Text fields and data entry](#text-fields-and-data-entry)
- [Combo boxes](#combo-boxes)
- [Token fields](#token-fields)
- [Pickers and date pickers](#pickers-and-date-pickers)
- [Color wells](#color-wells)
- [Image wells and image views](#image-wells-and-image-views)
- [Labels](#labels)
- [Disclosure controls](#disclosure-controls)
- [Lists, tables, and outline views](#lists-tables-and-outline-views)
- [Collections](#collections)
- [Progress indicators](#progress-indicators)
- [Level indicators, rating indicators, and gauges](#level-indicators-rating-indicators-and-gauges)
- [Charts](#charts)
- [Text views](#text-views)
- [Web views](#web-views)
- [Not on macOS](#not-on-macos)

## Quick decision table

| Need | Use | SwiftUI / AppKit |
|---|---|---|
| Single on/off setting | Checkbox | `Toggle` + `.toggleStyle(.checkbox)` / `NSButton` (`.switch` button type) |
| On/off that turns a whole group of functionality on or off (emphasized) | Switch (regular size) | `.toggleStyle(.switch)` / `NSSwitch` |
| On/off row inside a grouped settings form | Mini switch | `.toggleStyle(.switch)` + `.controlSize(.mini)` in `Form` + `.formStyle(.grouped)` |
| Dependent settings (parent governs children) | Indented checkboxes; parent shows mixed state | `NSButton.allowsMixedState`; SwiftUI `Toggle(sources:isOn:)` |
| Several non-exclusive options | Checkboxes | `Toggle` (checkbox style) |
| On/off where the two states aren't obvious from a checkbox | Pair of radio buttons, each naming its state | `Picker` + `.pickerStyle(.radioGroup)` |
| 3–5 mutually exclusive options, all visible | Radio buttons | `Picker` + `.pickerStyle(.radioGroup)` / `NSButton` radio type |
| 2–~7 closely related options affecting a view or selection (toolbar, inspector) | Segmented control (select-one) | `Picker` + `.pickerStyle(.segmented)` / `NSSegmentedControl` |
| Combinable attributes (Bold/Italic/Underline) | Segmented control (select-any) | `NSSegmentedControl` with `.selectAny` tracking |
| A small set of related actions with no selection state (Reply/Reply All/Forward) | Momentary segmented control | `NSSegmentedControl.SwitchTracking.momentary` |
| More than ~5 exclusive options, short list | Pop-up button | `Picker` (`.menu` style) / `NSPopUpButton` |
| Medium-to-long ordered list of values | Picker | `Picker` |
| Very large set of items | List or table | `List`, `Table` / `NSTableView` |
| Switch between main-area views | Tab view, not a segmented control | `TabView` / `NSTabView` |
| Approximate value in a bounded range | Linear slider (tick marks for discrete steps) | `Slider` / `NSSlider` |
| Angle or value that repeats/wraps (0–360°, spins) | Circular slider | `NSSlider` (`sliderType = .circular`) |
| Precise number, wide range | Text field with number formatter (+ stepper) | `TextField(value:format:)` / `NSTextField` + `NumberFormatter` |
| Small increments of a number | Stepper next to a field showing the value | `Stepper` / `NSStepper` |
| Short text (name, email) | Text field | `TextField` / `NSTextField` |
| Password or other secret | Secure text field | `SecureField` / `NSSecureTextField` |
| Long, multiline, or styled text | Text view | `TextEditor` / `NSTextView` |
| Free text plus a list of likely values | Combo box | `NSComboBox` |
| Discrete items typed as text (recipients, tags) | Token field | `NSTokenField` |
| Specific date/time, limited space | Textual date picker | `DatePicker` + `.datePickerStyle(.field)` or `.stepperField` / `NSDatePicker` |
| Browse a calendar, pick a range, clock face | Graphical date picker | `.datePickerStyle(.graphical)` / `NSDatePicker` clock-and-calendar style |
| Color | Color well | `ColorPicker` / `NSColorWell` |
| User-replaceable image | Image well | `NSImageView` with `isEditable = true` |
| Clickable image | Image button | `Button` with image / `NSButton` image, `isBordered = false` |
| Show/hide advanced options in a view | Disclosure triangle | `DisclosureGroup` / `NSButton.BezelStyle.disclosure` |
| Expand a specific control's options (Save sheet) | Disclosure button | `NSButton.BezelStyle.pushDisclosure` |
| Text data in rows/columns | Table | `Table` / `NSTableView` |
| Hierarchical data | Outline view | `List(children:)`, `OutlineGroup` / `NSOutlineView` |
| Image-heavy or variable-size items | Collection (grid) | `LazyVGrid` / `NSCollectionView` |
| Task progress, known duration | Determinate progress bar | `ProgressView(value:total:)` / `NSProgressIndicator` |
| Task progress, unknown duration, main task | Indeterminate bar | `ProgressView()` + `.progressViewStyle(.linear)` |
| Background task or tight space | Spinner, no label | `ProgressView()` (circular) / spinning `NSProgressIndicator` |
| Value within a range (capacity, level) | Level indicator or gauge | `Gauge` / `NSLevelIndicator` |
| Star rating | Rating indicator | `NSLevelIndicator.Style.rating` |
| Add/remove rows of a table | Square (gradient) buttons under the table | `NSButton.BezelStyle.smallSquare` |
| Open help | Help button | `HelpLink` / `NSButton.BezelStyle.helpButton` |
| Display web content briefly | Web view | `WKWebView` |

<!-- HIG: toggles, segmented-controls, sliders, steppers, text-fields, pickers, entering-data -->

## General sizing and spacing

- macOS default control size is **28×28 pt**, minimum **20×20 pt** (for comparison: iOS 44×44 / 28×28). The generic "44×44 pt hit region" rule in the buttons page is cross-platform; Mac controls are denser.
- Pad about **12 pt** around controls that have a bezel and about **24 pt** around the visible edges of bezel-less elements.
- Size variants: SwiftUI `.controlSize(_:)` (`.mini`, `.small`, `.regular`, `.large`, `.extraLarge`); AppKit `NSControl.controlSize`. Use one size consistently within a group; use smaller sizes for dense inspectors and mini switches in grouped forms. (The HIG pages here give no per-size point heights for macOS.)
- Touch-display Macs: keep control size and layout the same; enlarge the tap target, not the control. Standard steppers, sliders, and dials expand on touch automatically. Never make touch the only way to reach a control.
- Liquid Glass (macOS 26): system controls adopt it automatically. Don't put Liquid Glass in the content layer; the exception is that sliders and toggles briefly take a glass look while being manipulated. Apply glass to custom controls sparingly.

<!-- HIG: accessibility, designing-for-macos, materials -->

## Buttons

A button has a **style** (size, color, shape), **content** (symbol, text, or both), and a **role**. SwiftUI `Button`; AppKit `NSButton`.

### Style and content

- Give the most likely action in a view a prominent style (accent-colored background); keep it to **one or two prominent buttons per view**. SwiftUI: `.buttonStyle(.borderedProminent)` (macOS 26 also offers `.glassProminent` / `.glass`); AppKit: default button or `bezelColor`.
- Distinguish the preferred option by **style, not size**. Buttons of equal size read as a coherent set.
- Under Liquid Glass, color the button **background** for emphasis, not the label, and don't tint many controls. If content is already colorful, keep labels monochrome.
- Labels: a few words, **title-style capitalization**, start with a verb ("Add to Cart"). Use a familiar SF Symbol for familiar actions (`square.and.arrow.up` = share).
- macOS shows a tooltip on hover; give every icon-only button one (`.help("…")` / `toolTip`).
- Every custom button needs a visible pressed state, or it feels dead.

### Roles, default and destructive buttons

| Role | Meaning | Appearance |
|---|---|---|
| Normal | No special meaning | Standard |
| Primary (default) | Most likely choice; responds to **Return** | App accent color |
| Cancel | Cancels the current action; responds to **Escape** | Standard |
| Destructive | May destroy data | System red |

- Give the primary role to the most likely button. In a sheet, alert, or editable view, Return then activates it and dismisses the view. SwiftUI: `.keyboardShortcut(.defaultAction)`; Cancel: `.keyboardShortcut(.cancelAction)`; AppKit: `keyEquivalent = "\r"`.
- **Never make a destructive action the default button**, even if it's the likely choice: people press Return or click the prominent button without reading. Mark it `Button(role: .destructive)` (AppKit `hasDestructiveAction`).

### macOS button types

| Type | Use | API |
|---|---|---|
| Push button | Standard button; text, symbol, image, or both; can be the default button; can be tinted | `.buttonStyle(.bordered)` / `NSButton.BezelStyle.push` |
| Flexible-height push button | Only for two-line text or a tall icon; same corner radius and padding as push | `NSButton.BezelStyle.flexiblePush` |
| Square (gradient) button | Action on a specific view, e.g. +/− under a table; symbol only, no text; can act as push, toggle, or pop-up | `NSButton.BezelStyle.smallSquare` |
| Help button | Circular "?" that opens app help | `HelpLink` / `NSButton.BezelStyle.helpButton` |
| Image button | Clickable image/symbol/icon in a view; can act as push, toggle, or pop-up | `NSButton` with image, `isBordered = false` |

Rules:
- **Ellipsis rule:** append "…" to a push button title when it opens another window, view, or app to collect more input (e.g. "Edit…"). No ellipsis when the action completes immediately.
- Consider **spring loading**: dragging items over a button and force-clicking activates it without dropping the items.
- Square buttons: place inside or directly beneath their view; prefer SF Symbols; don't add a label introducing them.
- Help buttons: use the system one; open the help topic for the current context (else the help top level); **at most one per window**; no introductory text. Position:
  - Dialog with dismissal buttons: lower corner opposite the dismissal buttons, vertically aligned with them.
  - Dialog without dismissal buttons: lower-left or lower-right corner.
  - Settings window or pane: lower-left or lower-right corner.
- Image buttons: about **10 px padding** between image and button edges (edges define the click area even when invisible); usually no system border; if a label is needed, put it **below** the button.

Avoid:
- Square, help, and image buttons in the toolbar or status bar: use toolbar items there.
- More than two prominent buttons in one view.
- Different-sized buttons side by side to signal preference.
- A destructive default button.

<!-- HIG: buttons -->

## Toggles: switch, checkbox, radio buttons

A toggle chooses between two opposing states. If the task is choosing from a list, use a pop-up button instead. Make state differences obvious by more than color (fill, checkmark, dot).

- Put switches, checkboxes, and radio buttons in the **window body**, never in a toolbar or status bar.

### Switch vs checkbox vs radio buttons

| Situation | Choose |
|---|---|
| One ordinary on/off setting | Checkbox |
| Setting you want to emphasize, or one that controls a group of settings | Switch |
| Single-row setting in a grouped form (`.formStyle(.grouped)`) | Mini switch: its height matches buttons and other controls, keeping rows even |
| Hierarchy in a grouped form | Regular switch for the primary setting, mini switches for subordinates |
| Hierarchy elsewhere | Checkboxes, aligned on the leading edge, children indented |
| Interface already uses checkboxes | Keep checkboxes; don't swap in switches |
| More than two mutually exclusive options | Radio buttons (2–5) |
| More than ~5 exclusive options | Pop-up button |
| Multiple choices allowed | Checkboxes |

### Checkboxes

- States: off (empty), on (checkmark), **mixed (dash)**. Title on the trailing side; in an editable checklist a checkbox can stand alone.
- When a parent checkbox turns several subordinates on/off, show **mixed** when the children differ (e.g. "Text styles" over Bold, Italic, Underline). AppKit `allowsMixedState`; SwiftUI `Toggle(sources:isOn:)`.
- If a group's relationship isn't obvious, add an introductory label aligned to the baseline of the first checkbox.

### Radio buttons

- Small circle + label; typically groups of **2–5**; selected = filled, deselected = empty. Avoid the mixed state on radios; use a checkbox if you need it.
- For a single on/off setting prefer a checkbox; use a labeled radio pair only when a checkbox can't convey the two states clearly.
- Horizontal layout: give every item the width of the longest label, so spacing stays even.
- SwiftUI: `Picker(...).pickerStyle(.radioGroup)`; AppKit: `NSButton` radio type.

Avoid:
- Toggles in the window frame.
- Long radio lists (over ~5).
- Relying on color alone to show on/off.

<!-- HIG: toggles -->

## Segmented controls

A row of equal-width segments, each acting as a button. On macOS a segmented control can be **select-one**, **select-any**, or **momentary** (actions, no selection). SwiftUI `.pickerStyle(.segmented)`; AppKit `NSSegmentedControl` (`trackingMode`).

- Use for closely related choices that affect an object, state, or view, e.g. attributes in an inspector or view options in a toolbar.
- Don't mix types: no action segments in a control that shows selection, and no selection state in an action control.
- **~5–7 segments max** in a wide interface.
- Keep segment widths equal and content similar in size. Use **text or images, not both**, in one control.
- Labels are nouns or noun phrases in title-style capitalization; a text-labeled control needs no introductory text.
- On macOS, consider introductory text when segments use symbols, or a label under each segment. **Give every segment a tooltip.**
- **View switching in the main window area: use a tab view, not a segmented control.** Segmented controls are fine for switching views in a toolbar or inspector pane.
- Consider spring loading (drag items over a segment and force-click).

Avoid:
- Mixing text and icons in one control.
- More than ~7 segments.
- A segmented control as the main-area view switcher.

<!-- HIG: segmented-controls -->

## Sliders

A track with a thumb between min and max; the track fills from the minimum to the thumb. SwiftUI `Slider`; AppKit `NSSlider`.

- Minimum on the **leading** side (horizontal) or **bottom** (vertical); maximum on trailing/top.
- Linear slider (lozenge thumb): use for a fixed start and end, e.g. opacity 0–100%. Add min/max icons when they clarify meaning (small image ↔ large image). SwiftUI: `minimumValueLabel` / `maximumValueLabel`.
- **Circular slider** (small round thumb; ticks shown as dots around the edge): use for values that repeat or continue, e.g. rotation 0–360°, or spins (4 spins = 1440°). AppKit `sliderType = .circular`.
- **Tick marks** improve accuracy and show scale (`numberOfTickMarks`; `allowsTickMarkValuesOnly` to snap; SwiftUI `step:`). Label ticks with numbers or words only where it helps: often min and max are enough; nonlinear scales (like the display-sleep slider) need periodic labels.
- Show a tooltip with the thumb's current value on hover.
- Give live feedback while dragging (Dock size slider resizes the Dock as you drag).
- Introduce a slider with a label (sentence case, ending in a colon).
- For wide ranges, pair the slider with a text field showing the exact value and a stepper.

Avoid:
- Reversed direction (max on the leading side).
- A linear slider for wrapping values.

<!-- HIG: sliders -->

## Steppers

Two-segment up/down control for incremental values. It shows no value itself. SwiftUI `Stepper`; AppKit `NSStepper`.

- Always place it next to a field showing the value it changes, so the target is obvious.
- When large changes are likely, pair it with an editable text field (e.g. number of copies in Print).
- For large ranges, support **Shift-click** to step by a larger amount (e.g. 10× the normal increment).

<!-- HIG: steppers -->

## Text fields and data entry

Single-line field for small, specific text. SwiftUI `TextField`; AppKit `NSTextField`.

### Setup

- Use a text field for small inputs (name, email); use a text view for larger text.
- Placeholder (`prompt:` / `placeholderString`) hints at purpose but disappears on typing, so also add a **separate label** for anything non-trivial. Example placeholders: "Email", "username@company.com".
- Size the field to the expected text length; the width tells people how much to enter.
- Stack multiple fields vertically, space them evenly, and use consistent widths (e.g. first/last name one width, address/city another).
- Keep Tab order logical (the system usually handles it).
- Prefill sensible defaults; get data from the system instead of asking (with permission for location, calendar, etc.).
- Prefer choices (picker, menu, pop-up) over typing whenever possible. Support paste and drag and drop into fields.

### Formatting and overflow

- Numbers: attach a **number formatter** (`TextField(value:format:)` with `.number`, `.percent`, `.currency(code:)`; AppKit `NumberFormatter`). It restricts input to numbers and controls decimals, percent, and currency. Never hard-code the presentation, since it varies by locale.
- Overflow: text is clipped by default. Alternatives are wrapping by character or word, or truncation with an ellipsis at the start, middle, or end (`lineBreakMode`).
- On macOS, show clipped content in an **expansion tooltip** on hover (AppKit `allowsExpansionToolTips`; SwiftUI `.help(_:)`).
- Wrap body text; truncate only single-line labels, with an ellipsis (SwiftUI `.lineLimit(1)` with `.truncationMode(_:)`). Use middle truncation for file names and paths (`.truncationMode(.middle)`). Why: wrapping keeps all content readable, and the ends of a path carry the meaning.

### Validation

- Validate dynamically and give feedback as soon as you detect a problem, rather than after a long form.
- Timing depends on the field. **Email**: validate when focus leaves the field. **New user name or password**: validate **before** the user leaves the field.
- Make required data obvious: keep Next/Continue disabled until required fields are filled.

### Secure fields

- Always use a secure field for passwords and sensitive data (`SecureField` / `NSSecureTextField`); it shows a dot per character.
- **Never prefill a password field**; ask for it, or use keychain or biometric auth.

Related macOS choices: a text field plus a list of choices calls for a **combo box**; discrete items call for a **token field**.

Avoid:
- A placeholder as the only label.
- Locale-specific number formats hard-coded in the UI.
- Asking for data the system already has.

<!-- HIG: text-fields, entering-data -->

## Combo boxes

Text field + pull-down list in one control; macOS only. People can type a custom value (which is **not** added to the list) or pick a predefined one. AppKit `NSComboBox`; SwiftUI has no direct equivalent.

- Default to a meaningful value from the list; it need not be the first item.
- Add an introductory label ending in a colon.
- Offer the most likely choices.
- Keep list items no wider than the field, or they truncate.

<!-- HIG: combo-boxes -->

## Token fields

Text field that turns entries into selectable, draggable tokens (Mail address fields); macOS only. AppKit `NSTokenField`.

- Text becomes a token on **comma** by default; consider adding others, such as Return (`tokenizingCharacterSet`).
- Can suggest completions while typing; suggestions appear immediately by default, so consider adding a delay so they don't distract (`completionDelay`).
- Give tokens a context menu with info and edit options (Mail: edit name, mark as VIP, show contact card).
- Tokens can be reordered by dragging and moved between fields. Tokens can also represent search terms in search fields.

<!-- HIG: token-fields -->

## Pickers and date pickers

A picker shows scrollable lists of distinct values. SwiftUI `Picker`, `DatePicker`; AppKit `NSDatePicker`.

- Short list: use a pull-down/pop-up button. Medium-to-long list: use a picker. Very large set: use a list or table, which can resize and add an index.
- Order values predictably (alphabetical countries, etc.), since most are hidden until opened.
- Show the picker in context, near the field being edited or in a popover; don't switch views for it.
- Minute granularity: the default is 60 values (0–59). Use an interval that divides 60 evenly, e.g. 15 gives 0/15/30/45.
- Value order and format follow the device language/locale.

**macOS date picker styles:**

| Style | When | SwiftUI / AppKit |
|---|---|---|
| Textual | Limited space; people enter a specific date/time | `.datePickerStyle(.field)` or `.stepperField` / `NSDatePicker` text-field (+stepper) style |
| Graphical | Browsing days in a calendar, choosing a date range, or when a clock face fits the app | `.datePickerStyle(.graphical)` / `NSDatePicker` clock-and-calendar style |

<!-- HIG: pickers -->

## Color wells

Swatch that opens a color picker. SwiftUI `ColorPicker`; AppKit `NSColorWell` (with `NSColorPanel`).

- Prefer the system color picker: it's familiar, and it keeps saved color sets across apps.
- On click the well highlights to show it's active, opens the picker, then updates to the chosen color.
- Supports drag and drop of colors between wells and from the picker to a well.

<!-- HIG: color-wells -->

## Image wells and image views

**Image view**: displays an image or animated sequence; not interactive. SwiftUI `Image`; AppKit `NSImageView`.
- For icons use an SF Symbol or template interface icon rather than an image view; these pick up accent colors.
- Overlaying text on images needs contrast help (shadow or background layer).
- In animated sequences, use the same size for all frames and prescale them.
- Clickable image: use an **image button**, not an image view with click handling.
- Editable image: use an **image well**.

**Image well**: editable image view; macOS only. AppKit `NSImageView` with `isEditable = true`.
- People can select it to copy, paste, or delete (Delete key), and can drag an image in without selecting first.
- If an image is required, show the **default image again** when the user clears it.
- When copy and paste are supported, make the standard Edit menu items and shortcuts (Command-C / Command-V) work.

<!-- HIG: image-views, image-wells -->

## Labels

Static, uneditable (often copyable) text. SwiftUI `Text`, `Label`; AppKit `NSTextField` with `isEditable = false` (`NSTextField(labelWithString:)`).

- Small, non-editable text: label. Small, editable text: text field. Large text: text view.
- **Introductory labels for controls on macOS: sentence-style capitalization, ending with a colon** ("Minimum size:"). Exceptions: column headings use title case with no colon; segment, button, and menu labels use title case with no colon.
- Prefer system fonts; keep custom styles legible.
- Show importance with the four system label colors:

| Color | Use | AppKit | SwiftUI |
|---|---|---|---|
| Label | Primary info | `labelColor` | `.primary` |
| Secondary label | Subheadings, supplemental text | `secondaryLabelColor` | `.secondary` |
| Tertiary label | Unavailable item or behavior | `tertiaryLabelColor` | `.tertiary` |
| Quaternary label | Watermark text | `quaternaryLabelColor` | `.quaternary` |

- Make useful text selectable (error messages, locations, IP addresses, serial numbers): `.textSelection(.enabled)` / `isSelectable = true`.
- Unlike iOS, macOS has no Dynamic Type.

<!-- HIG: labels -->

## Disclosure controls

Hide details until they're relevant. Keep the most-used controls always visible at the top; tuck advanced ones away by default.

| | Disclosure triangle | Disclosure button |
|---|---|---|
| Purpose | Shows/hides content of a view or list items (export "Advanced Options", Finder list-view folders) | Shows/hides options tied to one specific control (Save sheet next to the Save As field) |
| Collapsed | Points inward from the leading edge (right in LTR) | Points **down** |
| Expanded | Points down | Points **up** |
| Rules | Always give it a descriptive label ("Advanced Options") | Place next to the content it reveals; **at most one per view** |
| API | `DisclosureGroup` / `NSButton.BezelStyle.disclosure` | `NSButton.BezelStyle.pushDisclosure` |

The view grows or shrinks to fit the revealed content.

<!-- HIG: disclosure-controls -->

## Lists, tables, and outline views

SwiftUI `List`, `Table`, `OutlineGroup`; AppKit `NSTableView`, `NSOutlineView`.

### Choosing

- Text, scan-friendly data: list or table. Items of varied size or many images: collection.
- Multiple attributes in sortable columns: multicolumn table.
- Hierarchical data: **outline view** (disclosure triangles, hierarchy in the **first column only**). Non-hierarchical data uses a table.
- Outline views often sit on the leading side of a split view, with detail on the other side.

### Columns and sorting

- Column headings: nouns or short noun phrases, **title case, no ending punctuation (no colon)**. Always provide headings in multicolumn views. In a single-column view without a heading, give context with a label or header.
- **Sortable columns**: clicking a heading sorts by that column; clicking an already-sorted heading reverses the order. Secondary sorting can happen behind the scenes. In an outline view, sorting on the primary column sorts **within each hierarchy level**. SwiftUI `Table(…, sortOrder:)` with `KeyPathComparator`; AppKit `sortDescriptors`.
- **Let people resize columns** so they can reveal clipped data.
- **Alternating row colors** in multicolumn tables and outline views help track rows across wide tables. SwiftUI `.alternatingRowBackgrounds()`; AppKit `usesAlternatingRowBackgroundColors`. The macOS bordered list style uses them.

### Content and truncation

- Keep row text succinct. For long items, list titles only and show content in a detail view.
- Prefer a **middle ellipsis** for narrow or resizable columns; it keeps the start and end distinguishable (file names). SwiftUI `.truncationMode(.middle)`; AppKit `lineBreakMode = .byTruncatingMiddle`.
- Expose the full text of any truncated cell via an expansion tooltip (`allowsExpansionToolTips`) or SwiftUI `.help(_:)`. Why: truncation hides information people may need.

### Selection and editing

- Navigation tables keep the selected row **persistently highlighted** to show the path. Option lists highlight briefly, then mark the choice with a checkmark.
- Let people reorder when sensible, even if they can't add or delete.
- **Inline editing**: a single click on an editable cell edits it; a double click can do something else, like a file name where a single click renames and a double click opens. Allow add, remove, and reorder rows where useful, with square +/− buttons under the table.
- Outline views: clicking a triangle expands that item only; **Option-click expands all descendants**. **Remember expansion state** between sessions.
- For long outline views, add a search field in the toolbar.

### Empty states

These HIG pages don't cover empty tables. A common pattern is a centered message plus an optional action in place of the empty table (SwiftUI `ContentUnavailableView`); keep column headers visible if the table structure matters.

Avoid:
- Hierarchy in columns other than the first.
- Fixed-width columns that clip data.
- An outline view for flat data, or a table for hierarchical data.
- Trailing colons in column headings.

<!-- HIG: lists-and-tables, outline-views -->

## Collections

Ordered, visual layout (row or grid); best for image-based content. SwiftUI `LazyVGrid` / `LazyHGrid`; AppKit `NSCollectionView`.

- Use the standard row or grid layout; custom layouts confuse people and draw attention to themselves.
- For text, use a table instead.
- Leave padding around items so selection and hover highlights stay visible and items don't overlap.
- Animate insert, delete, and reorder (system animations are available).
- Avoid changing the layout while people are using it, except in response to an explicit action.

<!-- HIG: collections -->

## Progress indicators

Transient; shown only while work runs. SwiftUI `ProgressView`; AppKit `NSProgressIndicator`.

| Kind | macOS look | Use |
|---|---|---|
| Determinate | Bar filling leading→trailing (or circular, clockwise) | Known duration (file conversion). Preferred whenever possible |
| Indeterminate bar | Animated bar | Unknown duration for a main task; switch it to determinate once the duration becomes known |
| Spinner (activity indicator) | Small spinning circle | Background/async work (fetching mail), or tight spaces such as inside a text field or next to a button |

- Prefer determinate; it lets people decide whether to wait, do something else, or quit.
- Report progress accurately and evenly. Don't show 90% in 5 seconds and then sit on the last 10% for 5 minutes.
- Keep it moving; a stationary indicator reads as a hang. If work stalls, explain why and what to do.
- **Don't switch between spinner and bar** for the same task (different shapes and sizes disrupt the layout).
- Put progress in a consistent place.
- **Labels**: for bars, an optional short, specific description of the task (avoid vague "Loading…" or "Authenticating…"). **Don't label a spinner**; people triggered the task, so it's self-explanatory.
- Offer **Cancel** when stopping is harmless. Add **Pause** when canceling loses work (partial download). If canceling loses progress, confirm with an alert that offers to resume.

<!-- HIG: progress-indicators -->

## Level indicators, rating indicators, and gauges

**Gauge**: a value on a circular or linear path. Standard style shows a marker; capacity style fills up to the value. SwiftUI `Gauge` (`.gaugeStyle(.linearCapacity)`, `.accessoryCircular`, etc.).
- Label the current value and both endpoints succinctly; VoiceOver reads them.
- Consider a gradient fill that conveys meaning (hot red → cold blue).

**Level indicator** (macOS, AppKit `NSLevelIndicator`): styles are capacity, rating, and (rarely) relevance.

| Style | Look | Use |
|---|---|---|
| Continuous capacity (`.continuousCapacity`) | Translucent track filled by a solid bar | Large ranges |
| Discrete capacity (`.discreteCapacity`) | Row of equal rectangular segments, one per unit; segments fill fully, never partially | Small ranges (big ranges make segments too small) |
| Rating (`.rating`) | Row of stars | Ranking |
| Relevance (`.relevancy`) | Shaded horizontal bar | Rarely: relevance of search results |

- Capacity fill is **green** by default. Change the fill color at significant thresholds (very low, very high, past the middle) with `warningValue` / `criticalValue`, or use the **tiered** state to show several colors at once.

**Rating indicator** (macOS only): stars by default, whole symbols only (values are rounded), with fixed spacing that never stretches to fit the width.
- Let people change ratings **inline** in lists, not in a separate editor.
- If you replace the star, make sure the custom symbol still clearly means "rating".

<!-- HIG: gauges, rating-indicators -->

## Charts

Swift Charts (`Chart`, `BarMark`, `LineMark`, `PointMark`). No macOS-specific rules; the key points:

- Marks: **bar** for comparing categories or parts of a whole (and sums over time); **line** for trends over time; **point** for relationships, outliers, and clusters. Combine line + points to show the trend and individual values.
- Axis range: **fixed** when the bounds are meaningful (battery 0–100%); **dynamic** when values vary widely. Bar charts usually start at 0. Don't force 0 when it hides differences (heart rate).
- Ticks in familiar steps (0, 5, 10, not 1, 6, 11). Use only as many grid lines as the task needs.
- Data is most prominent. Give a title or summary that states the main message.
- Don't require interaction to reveal critical information. For small marks, make the whole plot area the scrub target.
- Make charts keyboard- and VoiceOver-navigable: give accessibility labels per mark or group, use Audio Graphs, and use real values instead of subjective words ("June 6", not "6/6"). Describe what series mean, not their colors. Hide axis and tick labels from assistive tech.
- Don't rely on color alone; add shapes, patterns or direct labels, and add separators between stacked color areas. Why: color-blind people can't match series to a legend by hue.
- Also provide the numbers as a table, or through `accessibilityChartDescriptor`/Audio Graphs. Why: VoiceOver users can't read values off marks.
- Put the legend close to the chart, give axis labels units, and format numbers and dates locale-aware (`FormatStyle`, e.g. `.number`, `.dateTime`).
- Announce data changes beyond animation (`NSAccessibility.Notification`).
- Align the chart's leading edge with surrounding views; consider putting the Y axis on the trailing side.

<!-- HIG: charts -->

## Text views

Multiline, styled, optionally editable text of any height, scrolling when needed; leading-aligned in label color by default. SwiftUI `TextEditor` (editable) / `Text`; AppKit `NSTextView`.

- Use one for long, editable, or specially formatted text; use labels or text fields for small amounts.
- Keep text legible across fonts and colors; test with accessibility settings such as bold text and increased contrast.
- Make useful text (errors, serial numbers, IP addresses) selectable.

<!-- HIG: text-views -->

## Web views

Embedded web content (Mail shows HTML messages this way). WebKit `WKWebView` (SwiftUI `WebView` on macOS 26).

- If people will visit multiple pages, enable back/forward navigation and provide controls for it; it isn't on by default.
- Use web views for brief access to web content in your app's context. **Don't build a web browser**; Safari is the browser.

<!-- HIG: web-views -->

## Not on macOS

- **Digit entry views** (full-screen PIN entry) and **lockups** (cards, caption buttons, monograms, posters) are **tvOS-only**. Don't use them in Mac designs. For PINs on Mac, use a secure text field.
- iOS-only patterns to leave out: the iOS-style switch-only-in-list-rows rule, the iOS text-field Clear button and keyboard types, refresh (pull-to-refresh) controls, and compact or wheel date pickers.

<!-- HIG: digit-entry-views, lockups -->
