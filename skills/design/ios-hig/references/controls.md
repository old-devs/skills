# Controls and content views on iOS and iPadOS

Use this file to pick the right iOS or iPadOS control for an input, action, or display need and to configure it the way iPhone and iPad users expect: buttons, switches, segmented controls, sliders, steppers, pickers, menus (pull-down, pop-up, context, edit), text entry and keyboards, lists and tables, collections, disclosure, progress, gauges, charts, images, web content, share sheets, and page controls. SwiftUI APIs come first, UIKit second.

Read when: choosing or configuring a control, building a form or settings list, adding row actions or menus, wiring text fields and keyboards, or checking an iPad-specific control behavior (pointer, popovers, hardware keyboard).

## Contents

- [Quick decision table](#quick-decision-table)
- [Sizes, spacing, and Liquid Glass](#sizes-spacing-and-liquid-glass)
- [Buttons](#buttons)
- [Switches and toggle buttons](#switches-and-toggle-buttons)
- [Segmented controls](#segmented-controls)
- [Sliders and steppers](#sliders-and-steppers)
- [Pickers and date pickers](#pickers-and-date-pickers)
- [Menus: shared rules](#menus-shared-rules)
- [Pull-down and pop-up buttons](#pull-down-and-pop-up-buttons)
- [Context menus](#context-menus)
- [Edit menus](#edit-menus)
- [Text fields and data entry](#text-fields-and-data-entry)
- [Virtual keyboards and input accessories](#virtual-keyboards-and-input-accessories)
- [Text views and labels](#text-views-and-labels)
- [Lists and tables](#lists-and-tables)
- [Swipe actions, editing, and pull to refresh](#swipe-actions-editing-and-pull-to-refresh)
- [Collections](#collections)
- [Disclosure controls](#disclosure-controls)
- [Progress indicators](#progress-indicators)
- [Gauges](#gauges)
- [Charts as controls](#charts-as-controls)
- [Image views and color wells](#image-views-and-color-wells)
- [Web views](#web-views)
- [Share sheets (activity views)](#share-sheets-activity-views)
- [Page controls](#page-controls)
- [iPad differences at a glance](#ipad-differences-at-a-glance)
- [Not on iOS](#not-on-ios)

## Quick decision table

| Need | Use | SwiftUI / UIKit |
|---|---|---|
| On/off setting in a list row | Switch | `Toggle` (switch is the iOS default) / `UISwitch` |
| On/off state outside a list (filter, favorite) | Button that toggles its appearance | `Toggle` + `.toggleStyle(.button)` / `UIButton.changesSelectionAsPrimaryAction` |
| 2–5 exclusive options that switch a view or mode (iPhone) | Segmented control | `Picker` + `.pickerStyle(.segmented)` / `UISegmentedControl` |
| Exclusive choice, short-to-medium list, little space | Pop-up button | `Picker` + `.pickerStyle(.menu)` / `UIButton` with `menu`, `showsMenuAsPrimaryAction`, `changesSelectionAsPrimaryAction` |
| Exclusive choice inside a form, options always visible | Inline picker (checkmark rows) | `Picker` + `.pickerStyle(.inline)` |
| Exclusive choice from a long list (Settings style) | Push to a selection list | `Picker` + `.pickerStyle(.navigationLink)` / pushed `UITableView` with checkmark accessory |
| Medium-to-long ordered values (sizes, units) | Wheel picker | `Picker` + `.pickerStyle(.wheel)` / `UIPickerView` |
| Very large set (contacts, countries) | Searchable list with index | `List` + `.searchable` + `sectionIndexLabel(_:)` / `UITableView` + `sectionIndexTitles(for:)` |
| Date or time, little space | Compact date picker | `DatePicker` + `.datePickerStyle(.compact)` / `UIDatePicker`, `preferredDatePickerStyle = .compact` |
| Browse a calendar; countdown timer | Inline (graphical); wheels | `.graphical` / `.inline`; `.wheel` / `.wheels` + `.countDownTimer` |
| Approximate value in a range | Slider | `Slider` / `UISlider` |
| Small whole-number increments | Stepper (value shown beside it) | `Stepper` / `UIStepper` |
| Precise number, wide range | Text field with number format (+ stepper) | `TextField(value:format:)` + `.keyboardType(.decimalPad)` / `UITextField` + `NumberFormatter` |
| Audio volume | Volume view, never a slider | `MPVolumeView` |
| Short text (name, email) | Text field, right keyboard and content type | `TextField` + `.keyboardType` + `.textContentType` / `UITextField` |
| Password, secret | Secure field | `SecureField` / `UITextField.isSecureTextEntry` |
| Long or styled text | Text view | `TextEditor` / `UITextView` |
| Primary action of a screen | One prominent button | `.buttonStyle(.borderedProminent)` or `.glassProminent` / `UIButton.Configuration.filled()` or `.prominentGlass()` |
| Set of related actions behind one button | Pull-down button (menu) | `Menu` / `UIButton` + `menu` + `showsMenuAsPrimaryAction` |
| Actions on an item | Context menu (touch and hold) plus swipe actions in lists | `contextMenu(menuItems:preview:)`, `swipeActions(edge:allowsFullSwipe:content:)` / `UIContextMenuInteraction`, `UISwipeActionsConfiguration` |
| Confirm a destructive choice | Action sheet (iPhone), popover (iPad) | `confirmationDialog` / `UIAlertController` `.actionSheet` |
| Share content | Share button opening the share sheet | `ShareLink` / `UIActivityViewController` |
| Progress, known amount | Determinate bar | `ProgressView(value:total:)` / `UIProgressView` |
| Progress, unknown amount | Spinner (activity indicator) | `ProgressView()` / `UIActivityIndicatorView` |
| Value within a range (level, capacity) | Gauge | `Gauge` / custom view |
| Show or hide advanced options; hierarchy | Disclosure group; outline list | `DisclosureGroup`, `OutlineGroup` / list + `UICellAccessory.outlineDisclosure` |
| Image-heavy or grid content | Collection | `LazyVGrid` / `UICollectionView` |
| Color choice | Color well | `ColorPicker` / `UIColorWell` |
| Flat ordered pages (onboarding, cards) | Page control | `TabView` + `.tabViewStyle(.page)` / `UIPageControl` |
| Open an external web page in context | Safari view (platform convention) | `SFSafariViewController` |
| Embed your own web content | Web view | WebKit `WebView` (iOS 26) / `WKWebView` |

<!-- HIG: toggles, segmented-controls, pickers, pull-down-buttons, pop-up-buttons, context-menus, activity-views, entering-data, sliders, steppers -->

## Sizes, spacing, and Liquid Glass

- iOS and iPadOS default control size is **44×44 pt**; the minimum is **28×28 pt**. Keep the hit region at least 44×44 pt even when the visible control is smaller (pad an icon button rather than enlarging the glyph).
- Pad about **12 pt** around controls with a bezel and about **24 pt** around the visible edges of bezel-less elements, so people don't hit the wrong control.
- Sizes: SwiftUI `.controlSize(_:)` (`.mini`, `.small`, `.regular`, `.large`, `.extraLarge`); UIKit `UIButton.Configuration.buttonSize`. Use one size per group.
- Place frequent controls in the middle or bottom of the screen on iPhone: easier to reach one-handed. Let people swipe in list rows instead of reaching for small buttons.
- Liquid Glass (iOS 26): system bars and standard controls adopt it automatically. Don't put Liquid Glass in the content layer; sliders and switches briefly take a glass look only while being dragged. Use glass on custom controls sparingly, only for the most important functional elements. Concepts: see apple-hig-core.

<!-- HIG: accessibility, materials, designing-for-ios, buttons -->

## Buttons

A button has a **style** (size, color, shape), **content** (symbol, text, or both), and a **role**. SwiftUI `Button`; UIKit `UIButton` with `UIButton.Configuration`.

### Styles on iOS

| Style | Use | SwiftUI | UIKit |
|---|---|---|---|
| Prominent (filled, accent) | The single most likely action in a view | `.buttonStyle(.borderedProminent)` | `.filled()` |
| Glass prominent (iOS 26) | Primary action floating over content or in Liquid Glass UI | `.buttonStyle(.glassProminent)` | `.prominentGlass()` |
| Glass (iOS 26) | Secondary actions over content, matching system glass | `.buttonStyle(.glass)` | `.glass()` |
| Bordered (tinted or gray fill) | Secondary actions next to a prominent one | `.buttonStyle(.bordered)` | `.tinted()`, `.gray()` |
| Borderless / plain | Tertiary actions, inline text links, buttons in list rows and bars | `.buttonStyle(.borderless)`, `.plain` | `.plain()` |

- Shape: capsule is the common iOS 26 shape for standalone buttons. `.buttonBorderShape(.capsule)` (also `.roundedRectangle`, `.circle`); UIKit `configuration.cornerStyle = .capsule`.
- Keep **one, at most two, prominent buttons per view**. More prominent buttons make people weigh options longer.
- Show preference by **style, not size**: same-size buttons read as one set of choices; mixed sizes look inconsistent.
- Under Liquid Glass, emphasize with the button background, not a colored label. If the content layer is already colorful, keep labels monochrome (the default).
- Always give custom buttons a pressed state; without it they feel broken.

### Content

- Text labels: a few words, **title-style capitalization**, start with a verb ("Add to Cart").
- Use familiar SF Symbols for familiar actions (`square.and.arrow.up` = Share). Use text when an icon would be ambiguous.
- Icon-only buttons need an accessibility label (`Label("Share", systemImage: ...)` with `.labelStyle(.iconOnly)`, or `accessibilityLabel`). iOS shows no hover tooltip except with a pointer on iPad.
- Slow actions: show an activity indicator inside the button and optionally swap the label ("Checkout" becomes "Checking out…"). UIKit: `configuration.showsActivityIndicator = true` (hides the image, keeps or replaces the title). SwiftUI: put a `ProgressView()` in the label.

### Roles

| Role | Meaning | Look | API |
|---|---|---|---|
| Normal | No special meaning | Standard | default |
| Primary | Most likely choice; Return activates it with a hardware keyboard and closes sheets and alerts | Accent color | `.keyboardShortcut(.defaultAction)`; iOS 26 `Button(role: .confirm)` |
| Cancel | Cancels the current action | Standard | `Button(role: .cancel)`; iOS 26 `.close` for dismiss-only buttons |
| Destructive | May destroy data | System red | `Button(role: .destructive)`; UIKit `UIAction` with `.destructive` attribute |

- **Never give the primary role to a destructive action**, even when it is the likely choice: people tap prominent buttons without reading.

Avoid: hit regions under 44×44 pt or tightly packed icon buttons; more than two prominent buttons, or size differences to signal preference; colored labels on colorful content; custom buttons with no pressed state.

<!-- HIG: buttons, accessibility, color -->

## Switches and toggle buttons

iOS has **no checkboxes and no radio buttons** (`.toggleStyle(.checkbox)` and `.pickerStyle(.radioGroup)` are macOS only). Use these instead:

| Situation | Control |
|---|---|
| On/off setting in a list or `Form` row | Switch: `Toggle("Label", isOn:)` / `UISwitch`. The row text names the setting; no separate label |
| On/off state outside a list (filter, bold, favorite) | Button that changes its background when on: `Toggle(isOn:) { Label(...) }.toggleStyle(.button)` / `UIButton` with `changesSelectionAsPrimaryAction = true` |
| Pick one of several options | Segmented control, inline picker (checkmarks), or pop-up button |
| Pick several options | List rows with checkmarks in edit mode or multi-selection, or toggle buttons |

- Use the switch style **only in list rows**.
- Keep the default green switch tint unless your accent color works better; ensure the on color contrasts with the off state. `.tint(_:)` / `onTintColor`.
- For toggle buttons, use a clear interface icon and don't add a text label explaining the button; the icon plus the on/off background carries the meaning (Phone's filter button).
- Make state differences obvious (fill, background, checkmark), never color alone.
- A toggle manages state. For choosing among items, use a pop-up button or picker.

<!-- HIG: toggles -->

## Segmented controls

A row of equal-width segments, each acting as a button. `Picker` + `.pickerStyle(.segmented)`; `UISegmentedControl`.

- Use for **closely related choices** affecting an object, state, or view, and on iOS to **switch between closely related subviews** (Calendar's New Event sheet switches Event / Reminder). For separate app sections use a tab bar, not a segmented control.
- Segment count: **about 5 at most on iPhone**, about 5–7 in wide layouts (iPad regular width).
- Keep segments equal width and content similar in size.
- Use **text or images, not a mix**, in one control. Text labels are nouns or noun phrases in title case; no introductory text needed.
- Don't mix behaviors: a selection control never contains action segments, and an action control (`isMomentary = true`) shows no selection.
- iPad with pointer: segmented controls get the system highlight effect automatically.

<!-- HIG: segmented-controls, pointing-devices -->

## Sliders and steppers

`Slider(value:in:step:)` with `minimumValueLabel`/`maximumValueLabel`; `UISlider` with `minimumValueImage`/`maximumValueImage`.

- Minimum on the leading side, maximum on the trailing side (bottom/top for vertical).
- Customize track, thumb, and end icons only when it adds meaning (small and large image icons for an image-size slider).
- For wide ranges or when exact values matter, pair the slider with a text field and a stepper.
- **Don't use a slider for audio volume.** Use `MPVolumeView`, which includes the output-device picker.
- The thumb takes a Liquid Glass look while dragged (iOS 26); don't fake this with custom glass.
- **Steppers:** `Stepper(value:in:step:)` (its label shows the value); `UIStepper` beside a label. A stepper shows no value itself: always make the affected value visible and adjacent.
- Use steppers for small changes that take a few taps; when large jumps are likely (copies to print), pair one with a text field.

<!-- HIG: sliders, steppers, materials -->

## Pickers and date pickers

### Choosing a picker style (SwiftUI `Picker`)

| Style | Appearance on iOS | Use |
|---|---|---|
| `.menu` | Pop-up button showing the current value | Default choice in forms and toolbars; saves space |
| `.inline` | Rows with a checkmark on the selection | Few options that should stay visible in a `Form` |
| `.navigationLink` | Row that pushes a selection list | Long lists, Settings-style drill-down |
| `.wheel` | Spinning wheel | Medium-to-long ordered values, multi-component values |
| `.segmented` | Segmented control | 2–5 short options |
| `.palette` | Row of symbols inside a menu | Choosing a tag or color inside a `Menu` |

UIKit: `UIPickerView` for wheels; a pop-up `UIButton` for menus; a pushed table with checkmarks for navigation-style selection.

- Pickers suit **medium-to-long** lists. For a short list use a pull-down or pop-up button; for a very large set use a list (with an index or search).
- Order values predictably (alphabetical countries, ascending numbers): most values are hidden until scrolled.
- **Show the picker in context**, below or near the field being edited, at the bottom of the screen or in a popover. Don't switch to a new view just to show a picker.

### Date pickers

`DatePicker(selection:displayedComponents:)` with `.datePickerStyle(_:)`; `UIDatePicker` with `preferredDatePickerStyle` and `datePickerMode`.

| Style | SwiftUI / UIKit | Behavior |
|---|---|---|
| Compact | `.compact` / `.compact` | Button showing the value in the accent color; tap opens a modal calendar and time editor; tap outside to confirm. Use when space is tight |
| Inline | `.graphical` / `.inline` | Dates and times: inline calendar. Time only: button that reveals wheels |
| Wheels | `.wheel` / `.wheels` | Scrolling wheels; also accepts keyboard entry |
| Automatic | `.automatic` / `.automatic` | System picks by platform and mode |

- Modes (UIKit `datePickerMode`; SwiftUI `displayedComponents`): `.date` (month, day, year), `.time` (hours, minutes, optional AM/PM), `.dateAndTime`, and `.countDownTimer` (hours and minutes up to **23 h 59 min**; wheels only, not inline or compact).

- Values and their order follow the device locale; never hard-code order.
- Reduce minute granularity when exact minutes don't matter: `minuteInterval` must divide 60 evenly (15 gives 0, 15, 30, 45). SwiftUI `DatePicker` has no minute-interval parameter; wrap `UIDatePicker` or constrain the bound value.
- iPad: compact pickers and pickers attached to a field open in a popover; on iPhone they open as a modal or inline.

<!-- HIG: pickers -->

## Menus: shared rules

Applies to pull-down, pop-up, context, and (on iPadOS) menu bar menus. SwiftUI `Menu`, `Section`, `Divider`; UIKit `UIMenu`, `UIAction`.

- **Labels:** verb or verb phrase for actions, title-style capitalization, drop articles ("View Settings", not "View the Settings"). Append an ellipsis (…) when the item needs more input before completing.
- **Unavailable items:** dim them in regular menus (keep the menu itself openable). In context menus, hide them instead (see below).
- **Icons:** use standard symbols for standard actions (Share, Print, Search); use icons sparingly and only when one clearly fits. Within a group, give **all items icons or none**.
- **Order:** most important or frequent first; group related items with separators (SwiftUI `Section`/`Divider`, UIKit `UIMenu(options: .displayInline)`). Keep all related commands in one group even if some are rare (Paste and Match Style with Paste).
- **Length:** long menus are slow to scan; split them or use a submenu. User-generated content (history, bookmarks) may be long and scroll.
- **Submenus:** use sparingly, one level deep, about 5 items at most; label with the repeated term ("Sort By" with Date, Score, Time). A submenu stays openable even if all its items are unavailable. Prefer a submenu to indented items.
- **Toggled items:** a changeable label ("Show Map" / "Hide Map"), a verb when the label is ambiguous ("Turn HDR On"), or a checkmark for attributes in effect. Offer a reset item (Plain) when several attributes can be on.

### iOS menu layouts

| Layout | Top row | Use | UIKit `UIMenu.preferredElementSize` |
|---|---|---|---|
| Small | 4 icon-only items above the list | Closely related actions usually grouped (Bold, Italic, Underline, Strikethrough); symbols must be recognizable without labels | `.small` |
| Medium | 3 items with icon above a short label | Three important, frequent actions (Notes: Scan, Lock, Pin) | `.medium` |
| Large (default) | None; all items in a list | Everything else | `.large` |

SwiftUI: a `ControlGroup` inside a `Menu` produces the horizontal row (verify which size it maps to).

<!-- HIG: menus -->

## Pull-down and pop-up buttons

| | Pull-down button | Pop-up button |
|---|---|---|
| Purpose | Commands or items related to the button's action | Flat list of mutually exclusive options or states |
| After choosing | Menu closes, action runs | Menu closes, button shows the new value |
| Submenus, multiple selection, actions | Allowed | Not allowed: use a pull-down instead |
| SwiftUI | `Menu` | `Picker` + `.pickerStyle(.menu)` |
| UIKit | `UIButton` + `menu` + `showsMenuAsPrimaryAction = true` | Same, plus `changesSelectionAsPrimaryAction = true` |

Pull-down rules:
- Use for actions that refine the button (Add → which item; Sort → which attribute; Back → which earlier location).
- Don't hide all of a view's primary actions in one pull-down.
- Aim for **at least 3 items**; with 1–2, use plain buttons or toggles instead. Too many items slows people down.
- Add a menu title only if it adds meaning.
- Mark destructive items (red text) and **confirm them**: action sheet on iPhone, popover on iPad (`confirmationDialog`).
- Icons go after the label when they clarify; use SF Symbols so they scale with text.
- A **More button** (ellipsis symbol) holds secondary items when space is tight, but hurts discoverability; weigh that trade-off.
- A long press on a button can also reveal a menu (Safari's Tabs button). SwiftUI `Menu` with `primaryAction:`; UIKit: set `menu` with `showsMenuAsPrimaryAction = false`.

Pop-up rules:
- Provide a useful default that most people want.
- Make options predictable without opening: introductory label or a descriptive button label.
- Add a **Custom** option for occasional needs, optionally with explanatory text below the list.
- **iPad:** inside a popover or modal, prefer a pop-up button over a disclosure-indicator row for a small, well-defined set of options, so people don't navigate to a detail view.

<!-- HIG: pull-down-buttons, pop-up-buttons -->

## Context menus

Revealed by **touch and hold** on iPhone and iPad, or secondary click / Control-click with a trackpad or mouse on iPad. SwiftUI `contextMenu(menuItems:preview:)`, `contextMenu(forSelectionType:menu:primaryAction:)` for lists and multiselection; UIKit `UIContextMenuInteraction` with `UIContextMenuConfiguration`.

- Include only the **most relevant, frequent** commands for that item; nothing advanced or rare.
- Keep it short: **about 3 groups at most**, separated by dividers; submenus one level deep with predictable titles.
- **Hide unavailable items** rather than dimming them.
- Put **destructive items (Delete, Remove) last**, marked destructive so they render red (`Button(role: .destructive)`, `UIMenuElement.Attributes.destructive`).
- Put the most frequent items nearest the finger. The menu may open above or below the content, so order can flip; control it with `menuOrder(_:)` / `preferredMenuElementOrder`.
- No keyboard shortcuts in context menus; show them in the iPadOS menu bar instead.
- Title only when it clarifies scope (Mail shows the count of selected messages).
- Use standard icons for Copy, Share, Delete.
- **Every context-menu command must also exist elsewhere** (toolbar, detail view, iPadOS menu bar): the menu is hidden by default.
- Support context menus consistently: if some items have them, similar items everywhere should too.
- Provide either a context menu or an edit menu for an item, **never both**.
- **Preview:** show a graphical preview that confirms the target (a condensed message or note). People can tap it to open or drag it. Match the preview's clipping path to its shape so rounded corners don't jump during the lift animation (`UITargetedPreview` with `UIPreviewParameters.visiblePath`; SwiftUI `preview:` closure).
- **iPad:** a context menu in empty space can create objects (Files: New Folder between items).

<!-- HIG: context-menus, menus -->

## Edit menus

The system menu for selected content: Cut, Copy, Paste, Select, Look Up, Translate, plus data-detected actions (an address adds Get Directions). Built into SwiftUI text controls and `UITextView`/`UITextField`; for custom content use `UIEditMenuInteraction`. Standard commands: `UIResponderStandardEditActions`.

| Platform and input | Appearance |
|---|---|
| iPhone, touch and hold or double-tap | Compact horizontal bar; a trailing chevron expands it into a context menu |
| iPad, touch | Compact horizontal bar |
| iPad, keyboard or pointer (secondary click) | Opens directly as a vertical context menu |

- Prefer the system edit menu; don't rebuild it or add separate buttons for Copy/Paste.
- Reveal it with the standard gestures only.
- Show only applicable commands: no Copy/Cut without a selection, no Paste with an empty pasteboard.
- Put custom commands next to related system ones (formatting after the system format items); short verb labels; don't add many.
- Support undo and redo: edit commands don't ask for confirmation.
- Distinguish deletion commands where needed (Delete vs Cut, which copies first).
- Let people select and copy useful non-editable text (captions, statuses, error messages), but not control labels. SwiftUI `.textSelection(.enabled)`.
- Make it work in both the horizontal and vertical styles; you may reposition the menu so it doesn't cover important content (the shape and pointer are fixed).

<!-- HIG: edit-menus -->

## Text fields and data entry

`TextField`, `SecureField`; `UITextField`.

- Use a text field for small pieces of text (name, email); use a text view for more.
- **Placeholder vs label:** placeholder text ("Email") disappears on typing, so add a visible label when people may forget the field's purpose. A sample value in the placeholder ("username@company.com") clarifies format.
- **Secure entry** for passwords and other sensitive data (`SecureField`, `isSecureTextEntry`). **Never prefill a password**; use AutoFill, passkeys, or biometrics.
- **Clear button** at the trailing end: UIKit `clearButtonMode = .whileEditing`; SwiftUI has no modifier, add a trailing `xmark.circle.fill` button.
- Leading end of a field shows its purpose (an image); trailing end offers extra features (bookmark button). UIKit `leftView`/`rightView`.
- Size fields to the expected amount of text; stack fields vertically with even spacing and consistent widths per kind.
- Logical focus order: move to the next field on Return. SwiftUI `@FocusState` + `focused(_:equals:)` + `onSubmit`; UIKit `becomeFirstResponder()` in `textFieldShouldReturn`. With an iPad hardware keyboard, Tab follows the same order.
- **Validate at the right time:** email when people leave the field; user names and new passwords before they leave it. Validate as people type where possible and show the problem right away.
- Numbers: use a number formatter (`TextField(value:format:)`, `NumberFormatter`) to restrict input and format decimals, percent, or currency; formatting varies by locale.
- Line breaks: clip (default), wrap by word or character, or truncate at start, middle, or end.
- **Prefer choices to typing:** offer pickers, menus, or lists when values are known. Pull data from the system (location, contacts, settings with permission) instead of asking.
- Support paste and drag and drop into fields.
- Make required fields clear: keep Next or Continue disabled until required data is entered.

Avoid: placeholder as the only label on multi-field forms, prefilled passwords, free text where a picker would do, and blocking errors on every keystroke.

<!-- HIG: text-fields, entering-data -->

## Virtual keyboards and input accessories

- **Pick the keyboard for the content**: SwiftUI `.keyboardType(_:)`, UIKit `keyboardType` (`UIKeyboardType`). Also set a semantic `textContentType` so the system offers the right keyboard, AutoFill suggestions, and corrections.

| Keyboard type | Use | Notable keys |
|---|---|---|
| `.default` / `.asciiCapable` | General text / ASCII-only text | Letters, emoji, dictation |
| `.numbersAndPunctuation` | Mixed numbers and symbols | Numbers, punctuation |
| `.URL` | Web addresses | `.`, `/`, `.com` |
| `.emailAddress` | Email | `@`, `.` |
| `.numberPad` / `.asciiCapableNumberPad` | PINs, integers | 0–9 only |
| `.decimalPad` | Amounts, measurements | 0–9 and decimal separator |
| `.phonePad` / `.namePhonePad` | Phone number / name or number | 0–9, `+ * #` / letters plus numbers |
| `.twitter` | Social text | `@`, `#` |
| `.webSearch` | Search queries | Space, `.`, Go key |

- `textContentType` examples: `.username` and `.password` (Password AutoFill), `.newPassword` (strong password suggestion), `.oneTimeCode` (code from Messages or Mail above the keyboard), `.emailAddress`, `.telephoneNumber`, `.name`, `.fullStreetAddress`, `.postalCode` (contact AutoFill).

- **Return key label:** change it when it clarifies the action: `.submitLabel(.search/.go/.next/.done/.send/.join/.route/.continue)`; UIKit `returnKeyType` (`UIReturnKeyType`). Use Search wherever people start a search.
- Related SwiftUI modifiers: `.textInputAutocapitalization(_:)`, `.autocorrectionDisabled()` (turn both off for user names, codes, URLs).
- **Never let the keyboard cover the focused field or the button people need next.** SwiftUI moves content out of the keyboard safe area automatically in scroll views; UIKit: constrain to `view.keyboardLayoutGuide` (`UIKeyboardLayoutGuide`). Let scrolling dismiss it: `.scrollDismissesKeyboard(.interactively)`.
- **Input accessory views** (controls above the keyboard): only for task-relevant controls (Numbers' calculation keys). SwiftUI `ToolbarItemGroup(placement: .keyboard)`; UIKit `inputAccessoryView`. A standard toolbar adopts Liquid Glass automatically; give custom views glass if they look out of place. Use the keyboard layout guide and standard padding.
- **Custom input view** replacing the keyboard in your app (`inputView`, `inputViewController`): only when its benefit is obvious; play the standard click with `UIDevice.current.playInputClick()`.
- **Custom keyboard extension** (system-wide): only for genuinely new input or unsupported languages. It can't be used in secure or phone-number fields. Provide an obvious switch to the next keyboard (Globe key behavior); don't duplicate the system Emoji/Globe and Dictation keys; explain setup in your app, not inside the keyboard.
- Virtual keyboards have no keyboard shortcuts. On iPad with a hardware keyboard, support shortcuts and Tab navigation (see input-and-system.md).

<!-- HIG: virtual-keyboards, text-fields -->

## Text views and labels

Text views: `TextEditor` (editable); `UITextView`. Labels: `Text`, `Label` (icon + title); `UILabel`.

- Use a text view for long, editable, or specially formatted text; a label for small static text; a text field for small editable text.
- Keep text legible: support Dynamic Type, test with Bold Text and larger sizes.
- Make useful text in text views and labels selectable (error messages, serial numbers, locations, IP addresses): `.textSelection(.enabled)` / `isSelectable`.
- Show the keyboard type that matches the content of an editable text view.
- Labels: prefer system fonts; they support Dynamic Type by default.
- Use the system label colors for hierarchy (SwiftUI `.primary`/`.secondary`/`.tertiary`/`.quaternary`; UIKit `.label`/`.secondaryLabel`/`.tertiaryLabel`/`.quaternaryLabel`): label for primary information, secondary for subheadings and supplemental text, tertiary for unavailable items, quaternary for watermark text.

<!-- HIG: text-views, labels -->

## Lists and tables

`List`, `Form`, `Section`; `UITableView` or `UICollectionView` with `UICollectionLayoutListConfiguration`. Row content: `LabeledContent`, `Label`; UIKit `UIListContentConfiguration`.

### Styles

| Style | Look | Use | SwiftUI / UIKit |
|---|---|---|---|
| Inset grouped | Rounded section cards inset from the edges, headers and footers | Settings, forms, detail screens; `Form` default | `.insetGrouped` / `UITableView.Style.insetGrouped`, list appearance `.insetGrouped` |
| Grouped | Full-width sections with extra spacing | Legacy grouped layouts | `.grouped` |
| Plain | Edge-to-edge rows, sticky headers | Content feeds, long data lists, lists with an index | `.plain` |
| Sidebar | Source-list look, collapsible sections | iPad sidebars in a split view | `.sidebar` / `.sidebar`, `.sidebarPlain` |

- Prefer lists for text; use a collection for images or items of widely varying size.
- Row height: UIKit's default row is 44 pt (framework default, not in the HIG); let rows self-size so Dynamic Type works. Choose a row layout that fits (leading image plus title and subtitle).
- Keep row text short; if items are long, show titles only and open details in a detail view. Use middle truncation when beginnings and ends both matter (`.truncationMode(.middle)`).
- **Section headers** give context; **footers** explain settings below a group. `Section { } header: { } footer: { }`.
- Multicolumn `Table` (SwiftUI) on iPad: noun column headings, title case, no ending punctuation. In compact width a `Table` shows only its first column (Apple documents this); collapse the other columns into the first for narrow widths.

### Accessories and selection

| Accessory | Meaning | UIKit |
|---|---|---|
| Disclosure indicator (chevron) | Tapping the row drills into a subview | `.disclosureIndicator` |
| Info / detail button | Shows more information about the row; **not navigation** | `.detailButton`, `.detailDisclosureButton` |
| Checkmark | Selected option in an option list | `.checkmark` |
| Switch | On/off setting | `UISwitch` as accessory view |

- Selection feedback: navigation lists keep the selected row highlighted to show the path (iPad sidebars); option lists flash the highlight, then show a checkmark.
- **Index** (A–Z along the trailing edge, `sectionIndexLabel(_:)` iOS 26 / `sectionIndexTitles(for:)`): use for long alphabetized plain lists. **Don't combine an index with trailing accessories** such as disclosure indicators: both sit on the trailing edge and get hit by mistake.

<!-- HIG: lists-and-tables -->

## Swipe actions, editing, and pull to refresh

The HIG pages only say to let people swipe to act on list rows and to support editing; the specifics below are platform conventions and API behavior.

**Swipe actions:** SwiftUI `.swipeActions(edge:allowsFullSwipe:content:)` on a row; UIKit `UISwipeActionsConfiguration` of `UIContextualAction` (style `.destructive` or `.normal`) from the leading/trailing swipe delegate methods.

- Trailing edge: the most common and destructive actions (Delete, Archive). Leading edge: state toggles (Mark as Read, Pin, Flag).
- The first action in the list is the outermost one and the one a **full swipe** performs (`allowsFullSwipe`, `performsFirstActionWithFullSwipe`, on by default). In a swipe set, Delete is conventionally the **first trailing** action, unlike context menus where destructive items go last.
- Allow a full-swipe delete only when it is undoable or obviously expected (Mail); otherwise disable full swipe or confirm.
- Keep to about 3 actions per edge, short labels or filled SF Symbols, distinct tints; mark Delete with `role: .destructive` so it is red.
- Mirror every swipe action in the row's context menu or detail view: swipes are invisible and not available to everyone.

**Editing and reordering:**
- Let people reorder when useful, even if they can't add or delete. SwiftUI `.onMove(perform:)`, `.onDelete(perform:)` (gives swipe-to-delete); UIKit `tableView(_:moveRowAt:to:)`, `trailingSwipeActionsConfigurationForRowAt`.
- On iOS and iPadOS people enter **edit mode** before selecting multiple rows: `EditButton` or `List(selection:)` with `editMode`; UIKit `setEditing(_:animated:)`, `allowsMultipleSelectionDuringEditing`.
- Animate inserts, deletes, and moves.

**Pull to refresh:** SwiftUI `.refreshable { }`; UIKit `UIRefreshControl` on the scroll view.
- Also refresh automatically on a schedule; don't make people trigger every update.
- Add a title only if it carries information (Podcasts shows the last update time); never instructions on how to refresh.

<!-- HIG: lists-and-tables, progress-indicators, designing-for-ios -->

## Collections

`LazyVGrid`, `LazyHGrid`, `ScrollView`; `UICollectionView` with a compositional layout.

- Use the standard row or grid layout; avoid novel layouts that draw attention to themselves.
- Use a list instead when content is mostly text.
- Make items easy to hit: padding around images keeps hover (iPad pointer) and selection effects visible and prevents overlap.
- Defaults: tap selects, touch and hold opens the context menu or edit, swipe scrolls. Add custom gestures only when needed.
- Animate insertion, deletion, and reordering.
- Avoid changing the layout while people are interacting with it, unless they asked for it (a layout switch).

<!-- HIG: collections -->

## Disclosure controls

On iOS and iPadOS, disclosure is available through SwiftUI `DisclosureGroup` (and `OutlineGroup` / `List(_:children:)` for hierarchies); UIKit list cells use `UICellAccessory.outlineDisclosure`.

- Hide advanced or detailed options until relevant; keep the most-used controls visible at the top.
- The disclosure triangle points toward the trailing side (inward) when collapsed and down when expanded; give it a descriptive label ("Advanced Options").
- The macOS disclosure button (push-style, expands a dialog) has no iOS equivalent.

<!-- HIG: disclosure-controls -->

## Progress indicators

| Kind | Use | SwiftUI | UIKit |
|---|---|---|---|
| Determinate bar | Known duration or amount (download, export) | `ProgressView(value:total:)` | `UIProgressView` |
| Circular determinate | Compact known progress | `ProgressView(value:)` + `.progressViewStyle(.circular)` (verify it renders determinate on your target iOS) | custom |
| Spinner (activity indicator) | Unknown duration | `ProgressView()` | `UIActivityIndicatorView` |
| Spinner in a button | Short wait after tapping | label with `ProgressView()` | `configuration.showsActivityIndicator` |
| Refresh control | Pull to reload a list | `.refreshable` | `UIRefreshControl` |

iOS has no indeterminate progress bar; unknown durations use a spinner.

- Prefer determinate; switch from indeterminate to determinate once the duration is known.
- Report progress honestly and evenly; 90% in 5 seconds then 5 minutes for the rest feels deceptive.
- Keep it moving; if the task stalls, say why and what to do.
- Don't morph a spinner into a bar (different shapes and sizes).
- Add a short, specific description if it helps; avoid vague words like "Loading".
- Show progress in a consistent place.
- Offer Cancel when interrupting is safe; add Pause when canceling would lose work, and confirm lossy cancellation with an alert.

<!-- HIG: progress-indicators, buttons -->

## Gauges

`Gauge(value:in:)` with `.gaugeStyle(_:)`: `.linearCapacity`, `.accessoryLinear`, `.accessoryLinearCapacity`, `.accessoryCircular`, `.accessoryCircularCapacity`. No UIKit equivalent; draw a custom view.

- A standard gauge shows an indicator at the value; the capacity style fills up to it. Accessory styles echo watch complications and suit Lock Screen widgets.
- Write short labels for the current value and both endpoints; VoiceOver reads the visible ones.
- Consider a gradient fill that reinforces meaning (hot red to cold blue).

<!-- HIG: gauges -->

## Charts as controls

Swift Charts (`Chart`). Visual design of data is covered elsewhere; these are the interaction and accessibility rules.

- In compact width, maximize the plot area's width: short vertical-axis labels, units in the title, long category names inside the plot if they don't hide data.
- Don't require interaction to reveal critical information; summarize the main message in a title or subtitle.
- Small marks are hard to tap: make the **whole plot area** the hit target and let people scrub to inspect values (Stocks).
- Support Full Keyboard Access and Switch Control with a logical path (along the X axis) or by moving through subsets of large datasets.
- Accessibility: accessibility labels per important mark or group, Audio Graphs via `accessibilityChartDescriptor(_:)`, and announce changes that animation alone would convey. Hide visual axis and tick labels from VoiceOver.
- Don't rely on color alone; add shapes or patterns, and separators between adjacent colored segments.
- Align the chart's leading edge with surrounding views; consider moving the Y axis to the trailing side.

<!-- HIG: charts -->

## Image views and color wells

`Image`; `UIImageView`. Color wells: `ColorPicker`; `UIColorWell` (opens `UIColorPickerViewController`).

- Use an image view only to display an image (stretch, scale, fit, or pin). Image views aren't interactive: for a tappable image, use a `Button` with the image as its label.
- For icons, use SF Symbols or template images instead of bitmaps; they take tint and accent colors.
- Overlaying text on images: ensure contrast with a shadow, scrim, or background layer.
- Animated sequences: use frames of the same size, prescaled to the view, for performance.

- Color wells: prefer the system color picker; it is familiar and people's saved colors carry across apps.

<!-- HIG: image-views, color-wells -->

## Web views

WebKit `WebView` (SwiftUI, iOS 26) or `WKWebView`.

- Use for brief, in-context web content (Mail renders HTML messages this way).
- If people can follow links to several pages, enable back and forward navigation and add controls for it.
- **Don't build a web browser** in your app; Safari is the browser.
- To show an external site without leaving your app, the platform convention is `SFSafariViewController` (Safari's UI, AutoFill, Reader, privacy); not covered by the HIG web-views page. Or open the URL in Safari with `openURL`.

<!-- HIG: web-views -->

## Share sheets (activity views)

`ShareLink`; `UIActivityViewController` with custom `UIActivity` subclasses.

- Open the share sheet from the standard **Share button** (`square.and.arrow.up`). Don't offer a second, different path to the same activities.
- It appears as a sheet on iPhone and as a **popover on iPad**. UIKit: set `popoverPresentationController.sourceItem` (or `sourceView`/`barButtonItem`) or the iPad presentation fails.
- Your app-specific actions list before system-wide ones. Don't duplicate system actions (Print); if yours differs, give it a specific title ("Print Transaction").
- Custom action titles: a single verb or short verb phrase, no company or product name. Icon: an SF Symbol, or a custom icon centered in about 70×70 px.
- Exclude irrelevant system activities (`excludedActivityTypes`).
- Share and action extensions: prefer the system compose view for sharing; include your app name in action extensions; keep the flow to a few steps; don't stack modal views above the extension (alerts are fine); continue long tasks in the background and show status in your main app; don't notify just because a task completed.

<!-- HIG: activity-views, buttons -->

## Page controls

`TabView` + `.tabViewStyle(.page)` (`PageTabViewStyle`); `UIPageControl`.

- Use only for a **flat, ordered** set of peer pages; not for hierarchy.
- Center it horizontally near the bottom of the view.
- About **10 dots** at most are countable; beyond that use a grid or list. Extra dots shrink at the ends.
- Custom indicator images: simple symbols, no text or inner detail; at most **2 distinct images** (Weather uses `location.fill` for the current location); don't color them. `preferredIndicatorImage`, `setIndicatorImage(_:forPage:)`.
- Interaction: tap leading or trailing side of the current dot for previous/next; **scrub** (drag along the control) to move through pages and past an end to jump to first or last. iPad pointer can target a specific dot.
- Animate page changes for taps, not during scrubbing.

- Background (`backgroundStyle`): `.automatic` shows it only while interacting (page control isn't the main navigation); `.prominent` always shows it (only when it is the screen's primary navigation); `.minimal` never shows it (position only, so disable scrubbing with `allowsContinuousInteraction = false`).

<!-- HIG: page-controls -->

## iPad differences at a glance

| Area | iPad behavior |
|---|---|
| Pointer effects | Highlight (Liquid Glass shape) on bar buttons, tab bars, segmented controls, edit menus; lift on standalone Liquid Glass controls. Custom controls that act like standard ones should use the same effects: `.hoverEffect(_:isEnabled:)`, `UIView.hoverStyle`, `UIPointerInteraction`. Make hit regions of adjacent bar buttons contiguous |
| Popovers | Pickers, compact date pickers, share sheets, and destructive confirmations appear in popovers in regular width; use sheets in compact width (`presentationCompactAdaptation(_:)`) |
| Context menus | Also secondary click and Control-click; can create objects in empty space |
| Edit menu | Keyboard or pointer opens it as a vertical context menu |
| Menu bar (iPadOS 26) | Lists all app commands, including those in context menus, with their shortcuts |
| Hardware keyboard | Return triggers the primary button, Tab moves between fields, shortcuts work |

<!-- HIG: pointing-devices, popovers, pop-up-buttons, context-menus, edit-menus, menus -->

## Not on iOS

| macOS or other control | iOS replacement |
|---|---|
| Checkbox | Switch in a list row, checkmark rows, or a toggle button |
| Radio buttons | Inline picker with checkmarks, segmented control, or pop-up button |
| Combo box | Text field plus a menu or suggestions list (search suggestions) |
| Token field | Custom tokens in a text field (verify any SwiftUI token API) |
| Rating indicator (stars) | Custom star buttons; let people change ratings inline in lists |
| Level indicator | `Gauge` |
| Digit entry view (tvOS) | `SecureField` or text field with `.numberPad` and `.oneTimeCode` |
| Disclosure (push) button, help button, square/gradient buttons, image wells | Not used; use `DisclosureGroup`, standard buttons, and `Button` with an image |

<!-- HIG: rating-indicators, combo-boxes, digit-entry-views, toggles, gauges, image-views -->
