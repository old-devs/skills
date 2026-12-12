# SwiftUI and AppKit API map for macOS HIG controls

Purpose: lookup tables and snippets that map HIG concepts to SwiftUI and AppKit APIs on macOS 26 Tahoe (Liquid Glass), with availability notes for macOS 14/15 targets: Commands, toolbars, controls, materials, colors, fonts, symbols, accessibility, keyboard, pitfalls.

Read when: you know which HIG control or behavior you need and want the API name, its availability, or the AppKit fallback. For app skeletons, scene types and windows see `swiftui-app-structure.md`.

## Contents

- [Menu bar via Commands](#menu-bar-via-commands)
- [Toolbars](#toolbars)
- [Controls mapping](#controls-mapping)
- [Materials and Liquid Glass](#materials-and-liquid-glass)
- [Colors, fonts, symbols](#colors-fonts-symbols)
- [Accessibility and keyboard](#accessibility-and-keyboard)
- [Pitfalls: stack-specific iOS-isms](#pitfalls-stack-specific-ios-isms)

## Menu bar via Commands
<!-- HIG: the-menu-bar, keyboards, undo-and-redo, offering-help -->

SwiftUI builds App, File, Edit, View, Window, Help automatically. Your job: extend in the right place, never
re-create, and wire enablement to the focused window.

| Placement (`CommandGroupPlacement`) | Menu / position | Typical use |
|---|---|---|
| `.appInfo` | App > About | custom About window (`openWindow(id: "about")`) |
| `.appSettings`, `.appVisibility`, `.appTermination`, `.systemServices` | App > Settings…/Hide/Quit/Services | leave alone (`Settings` scene supplies Settings…) |
| `.newItem` | File > New… | `after:` for "New Folder", "New from Clipboard" |
| `.saveItem` | File > Save group | replace in non-document apps (to remove Save) |
| `.importExport` | File > Import/Export | Export As…, Import… |
| `.printItem` | File > Page Setup…/Print… | printing |
| `.undoRedo`, `.pasteboard`, `.textEditing` | Edit menu groups | Paste and Match Style, Find (`TextEditingCommands()`) |
| `.textFormatting` | Format menu | `TextFormattingCommands()` |
| `.toolbar`, `.sidebar` | View menu groups | toolbar/sidebar toggles; your view options after them |
| `.windowSize`, `.windowArrangement`, `.windowList`, `.singleWindowList` | Window menu | custom window commands |
| `.help` | Help menu | replace when you have no Help Book |

```swift
extension FocusedValues {
    @Entry var selectedItems: Binding<Set<Item.ID>>?     // Xcode 16+; older: FocusedValueKey struct
    @Entry var libraryStore: Store?
}

struct LibraryCommands: Commands {
    @FocusedValue(\.selectedItems) private var selection
    @FocusedValue(\.libraryStore) private var store
    @Environment(\.openWindow) private var openWindow

    var body: some Commands {
        CommandGroup(after: .newItem) {
            Button("New Folder") { store?.addFolder() }
                .keyboardShortcut("n", modifiers: [.command, .shift])
                .disabled(store == nil)
        }
        CommandMenu("Item") {                           // custom menus land between View and Window
            Button("Mark as Favorite") { store?.favorite(selection?.wrappedValue ?? []) }
                .keyboardShortcut("l", modifiers: .command)
                .disabled(selection?.wrappedValue.isEmpty ?? true)
            Divider()
            Button("Show Activity") { openWindow(id: "activity") }
                .keyboardShortcut("0", modifiers: [.command, .option])
        }
        CommandGroup(replacing: .help) {
            Button("Library Help") { NSWorkspace.shared.open(URL(string: "https://example.com/help")!) }
        }
    }
}

// In the window's root view:
ItemTable(...)
    .focusedSceneValue(\.selectedItems, $selection)   // value of the key window's scene
    .focusedSceneValue(\.libraryStore, store)
```

- `focusedSceneValue` publishes per window (key window wins); `focusedValue` publishes only while that view has
  keyboard focus (use for field-specific commands). Disable, don't hide, unavailable items.
- Every toolbar item and context-menu command must also exist in the menu bar. Shortcuts: reuse standard ones (Command-N/O/W/S/Z, Shift-Command-Z, Command-F/G, Command-comma, Option-Command-I
  inspector, Option-Command-T toolbar, Control-Command-F full screen, Command-M minimize, Command-? Help).
  Never repurpose them. Prefer Command + letter; add Shift/Option for related variants.
- Help: with a Help Book (`CFBundleHelpBookName`), the default Help item works; otherwise replace `.help`.
  `HelpLink { … }` (macOS 14) gives the standard round "?" button for in-view help (one per window, lower corner).
- Strip the File menu in a non-document single-window app: `CommandGroup(replacing: .newItem) { }`; keep the
  View and Window menus even if nearly empty (Minimize/Zoom must stay for Full Keyboard Access).
- Hard reset: `.commandsRemoved()` / `.commandsReplaced { … }` on a scene (macOS 13), for auxiliary windows only.
- AppKit: `NSMenu`/`NSMenuItem` in `NSApp.mainMenu`; validate via `NSMenuItemValidation.validateMenuItem(_:)`;
  dynamic alternates with `NSMenuItem.isAlternate`.

## Toolbars
<!-- HIG: toolbars, search-fields, windows -->

| `ToolbarItemPlacement` | macOS location |
|---|---|
| `.navigation` | leading edge, before the inline title (back/forward, view switchers) |
| `.primaryAction` | **leading** edge on macOS (per Apple docs), not trailing as on iOS |
| `.principal` | center (replaces title area content: a segmented view picker, a path/status) |
| `.automatic` | flows leading→trailing after the title in the current section; overflow menu when narrow |
| `.secondaryAction` | customizable/overflow area for frequent-but-optional actions |
| `.status` | status area (sync state, progress) |
| `.confirmationAction` / `.cancellationAction` | sheet/dialog buttons, not window toolbars |

```swift
.toolbar(id: "main") {                              // id ⇒ user-customizable (Customize Toolbar…)
    ToolbarItem(id: "back", placement: .navigation) { BackForward() }
    ToolbarItem(id: "view", placement: .principal) {
        Picker("View", selection: $mode) { ... }.pickerStyle(.segmented)
    }
    ToolbarItem(id: "new") { Button("New", systemImage: "square.and.pencil", action: new) }
    ToolbarItem(id: "share", showsByDefault: false) { ShareLink(item: url) }
    ToolbarItem(id: "inspector") { Button("Inspector", systemImage: "sidebar.trailing", action: toggle) }
        .customizationBehavior(.disabled)          // pinned item people can't remove
}
.toolbarRole(.editor)                               // editing-focused toolbar (layout effect on macOS: verify)
```

- Groups: `ToolbarItemGroup { }` shares one glass capsule on macOS 26. Separate groups with
  `ToolbarSpacer(.fixed)`; push groups apart with `ToolbarSpacer(.flexible)` (macOS 26). Aim for ≤ 3 groups.
- `.sharedBackgroundVisibility(.hidden)` (macOS 26) gives an item its own unbacked slot (e.g., a status view). Primary
  action like Done: `.buttonStyle(.glassProminent)` on macOS 26, `.borderedProminent` earlier.
- Toolbar items show symbols, but always give a text label (`Button("New", systemImage:)`): it becomes the
  accessibility label, the name in Customize Toolbar, and the text in "Icon and Text" mode. Add `.help("…")` tooltips.
- Title: `navigationTitle` (keep under ~15 characters; never the app name), `navigationSubtitle` for secondary
  context (item count, folder). Hide the title: `.toolbar(removing: .title)` (macOS 14).
- Toolbar style (scene): `.windowToolbarStyle(.unified)` default; `.unifiedCompact` for utility/inspector-heavy
  windows; `.expanded` puts the title above the toolbar (classic Settings/Mail look).
- Search: `.searchable(text:placement:prompt:)`. `.toolbar` (default) puts the field at the trailing edge;
  `.sidebar` places it at top of the sidebar column (Mail/Notes pattern); `.toolbarPrincipal` centers it.
  `.searchToolbarBehavior(_:)` (macOS 26) controls collapsing to a button. Add scopes with `.searchScopes`,
  suggestions with `.searchSuggestions`. Command-F should focus the field (automatic for `.searchable`).
- Don't tint toolbar backgrounds or add custom bar backgrounds on 26; use `.scrollEdgeEffectStyle` if content needs
  separation (see Materials and Liquid Glass). `.toolbarBackgroundVisibility(.hidden, for: .windowToolbar)` (macOS 15) for full-bleed media.
- AppKit: `NSToolbar` + `NSToolbarItem`/`NSToolbarItemGroup`, `allowsUserCustomization`, `autosavesConfiguration`,
  `NSWindow.toolbarStyle`, `NSToolbarItem.Identifier.flexibleSpace`, `.sidebarTrackingSeparator`, `.inspectorTrackingSeparator`.

**Avoid:** a Settings or Help button in the toolbar; checkboxes/switches/radio buttons/square buttons in the
toolbar; a manual overflow "More" menu (the system adds one); toolbar-only commands; colored item labels over
colorful content.

## Controls mapping
<!-- HIG: buttons, toggles, pickers, pop-up-buttons, pull-down-buttons, segmented-controls, sliders, steppers, text-fields, lists-and-tables, outline-views, disclosure-controls, progress-indicators, gauges, alerts, sheets, popovers, color-wells, drag-and-drop, pointing-devices, offering-help -->

| HIG control | SwiftUI | AppKit |
|---|---|---|
| Push button | `Button("Title") { }` (default `.automatic` = bordered on Mac) | `NSButton` `.push` / `.flexiblePush` |
| Default / Cancel buttons | `.keyboardShortcut(.defaultAction)` (Return, accent fill) / `.keyboardShortcut(.cancelAction)` (Esc) | `keyEquivalent = "\r"` / `"\u{1b}"` |
| Prominent / glass button | `.buttonStyle(.borderedProminent)`; macOS 26: `.glass`, `.glassProminent` (floating controls only) | `NSButton.BezelStyle.glass` (26) |
| Size | `.controlSize(.mini/.small/.regular/.large/.extraLarge)` (`.extraLarge` macOS 14) | `controlSize` |
| Toolbar-ish accessory buttons | `.buttonStyle(.accessoryBar)` (macOS 14), `.borderless` | `.recessed`, `isBordered = false` |
| Square (+/−) buttons under a list | `.buttonStyle(.borderless)` + symbol, in an `HStack` below the `List` | `.smallSquare` |
| Help button | `HelpLink { }` (macOS 14) | `NSButton` `.helpButton` |
| Checkbox | `Toggle(...).toggleStyle(.checkbox)` (Mac default, except grouped forms which show switches) | `NSButton` `.switch` type, `allowsMixedState` |
| Mixed-state checkbox | `Toggle(sources: $items, isOn: \.isOn) { }` shows the dash automatically | `allowsMixedState = true` |
| Switch | `.toggleStyle(.switch)`; `.controlSize(.mini)` in grouped forms | `NSSwitch` |
| Radio group (2–5 options) | `Picker(...).pickerStyle(.radioGroup)`; `.horizontalRadioGroupLayout()` | `NSButton` `.radio` |
| Pop-up button | `Picker(...)` with `.pickerStyle(.menu)` (default on Mac) | `NSPopUpButton` |
| Pull-down button | `Menu("Actions") { }`; `Menu { } primaryAction: { }` for split; `.menuIndicator(.hidden)` | `NSPopUpButton` `pullsDown = true` |
| Segmented control | `Picker(...).pickerStyle(.segmented)`; `.palette` (macOS 14) for multi-select in menus | `NSSegmentedControl` |
| Slider | `Slider(value:in:step:) { label } minimumValueLabel: maximumValueLabel:`; ticks: `Slider(value:, in:) { } ticks: { SliderTick(0); … }` (macOS 26) | `NSSlider` `numberOfTickMarks`, `allowsTickMarkValuesOnly`, circular via `sliderType` |
| Stepper | `Stepper(value:in:step:)`; pair with a `TextField(value:format:)` | `NSStepper` |
| Text field | `TextField("Name", text:)`, `TextField("Port", value: $n, format: .number)`; `.textFieldStyle(.roundedBorder / .squareBorder)` | `NSTextField` + `NumberFormatter` |
| Secure field | `SecureField("Password", text:)` | `NSSecureTextField` |
| Search field | `.searchable` (window) | `NSSearchField` |
| Date picker | `DatePicker(...)` + `.datePickerStyle(.field / .stepperField / .compact / .graphical)` | `NSDatePicker` (textual vs graphical) |
| Color well | `ColorPicker("Tint", selection:, supportsOpacity:)` | `NSColorWell` |
| Table | `Table(rows, selection: $sel, sortOrder: $sort, columnCustomization: $cols) { TableColumn("Name", value: \.name).customizationID("name") }` | `NSTableView` |
| List with selection | `List(items, selection: $sel)`; `.listStyle(.sidebar / .inset / .bordered)`, `.alternatingRowBackgrounds()` (macOS 14) | `NSTableView` single column |
| Outline | `List(tree, children: \.children, selection:)`, `OutlineGroup`, `DisclosureGroup` | `NSOutlineView` |
| Token field, column browser, path control, combo box | none: wrap with `NSViewRepresentable` | `NSTokenField`, `NSBrowser`, `NSPathControl`, `NSComboBox` |
| Progress | `ProgressView(value:)` (bar), `ProgressView()` (spinner); `.controlSize(.small)` inline | `NSProgressIndicator` |
| Gauge / level | `Gauge(value:in:) { }` + `.gaugeStyle(.linearCapacity / .accessoryCircular)` | `NSLevelIndicator` (capacity/rating/relevance) |
| Box / group | `GroupBox("Title") { }`; `Section` in `Form` | `NSBox` |
| Tab view (in window body) | `TabView` (tabs appear as segmented top tabs) | `NSTabView` |
| Tooltip | `.help("Explains the control")` | `toolTip` |
| Context menu | `.contextMenu { }`; on tables/lists `.contextMenu(forSelectionType: ID.self) { ids in } primaryAction: { ids in }` | `NSMenu` as `menu` / `popUpContextMenu` |
| Alert | `.alert("Delete 3 items?", isPresented:) { Button("Delete", role: .destructive) {}; Button("Cancel", role: .cancel) {} } message: { }` | `NSAlert` (`accessoryView`, `showsSuppressionButton`) |
| Confirmation | `.confirmationDialog(...)`: on Mac renders as an alert-style sheet; add `.dialogSeverity(.critical)` for data loss, `.dialogSuppressionToggle(isSuppressed:)` (macOS 14) for "Don't ask again", `.dialogIcon` | `NSAlert` `alertStyle = .critical` |
| Sheet | `.sheet(isPresented:)` / `.sheet(item:)` | `presentAsSheet`, `beginSheet` |
| Popover | `.popover(isPresented:arrowEdge:) { }` | `NSPopover` (`behavior = .transient`, detachable) |
| Inspector | `.inspector(isPresented:)` | `NSSplitViewItem(inspectorWithViewController:)` |
| Open/Save panels | `.fileImporter`, `.fileExporter`, `.fileDialogDefaultDirectory` (macOS 14) | `NSOpenPanel`, `NSSavePanel` (+ `accessoryView`) |
| Share | `ShareLink(item:)` | `NSSharingServicePicker` |
| Drag and drop | `.draggable(_:)` (macOS 13; the container-based overloads are macOS 26), `.dropDestination(for:action:isTargeted:)` with `Transferable`; table rows: `.itemProvider` / `.onInsert` | `NSDraggingSource`, `NSDraggingDestination` |
| Pointer | `.pointerStyle(.link / .grabIdle / .grabActive / .columnResize / .rectSelection / .zoomIn)` (macOS 15); `.onHover` | `NSCursor.pointingHand` etc. |

- Default/Cancel: exactly one default button per dialog, on the trailing end; Cancel to its left; destructive
  button is never the default. Use `role: .destructive`; SwiftUI won't make it the Return button unless you do.
- Button titles that open another window/sheet end with "…" ("Export…", "Edit…").
- Hierarchy of settings → indented checkboxes; emphasized on/off for a group → switch. Don't swap existing
  checkboxes for switches. More than ~5 exclusive options → pop-up, not radio buttons.
- `Table`: sort by clicking headers (`sortOrder` + `.onChange(of: sortOrder) { _, new in items.sort(using: new) }`);
  columns resizable by default; persist `TableColumnCustomization` in `@SceneStorage`/`@AppStorage` (it is
  `Codable`) so hide/reorder survives relaunch. Use outline view, not nested tables, for hierarchy.
- Stepper with a big range: support Shift-click ×10 manually (check `NSEvent.modifierFlags`).
- Spinner: unlabeled, `.controlSize(.small)` next to its control. Truncated text: `.help(fullText)` as expansion tooltip.
- Touch-capable Macs: keep standard control sizes; enlarge only the hit area (`.contentShape(Rectangle())` + padding),
  never the visual control. Hover-revealed controls also need a context-menu path.

**Avoid:** iOS-style full-width buttons in forms; switches for every boolean; segmented control as the main view
switcher of a window body (use `TabView`, or segmented in a toolbar/inspector); custom-drawn checkboxes; alerts for
non-actionable info; `exclamationmark.triangle` on routine Save/Empty Trash confirmations.

## Materials and Liquid Glass
<!-- HIG: materials, color, scroll-views, sidebars, layout, toolbars -->

Two layers: **Liquid Glass** = functional layer (toolbars, sidebars, popovers, floating controls) that the system
applies automatically; **standard materials** = differentiation inside the content layer.

```swift
// Custom floating control over content (macOS 26)
GlassEffectContainer(spacing: 12) {                    // nearby glass shapes blend/morph; one sampling pass
    HStack(spacing: 12) {
        Button("Zoom In", systemImage: "plus.magnifyingglass", action: zoomIn)
        Button("Zoom Out", systemImage: "minus.magnifyingglass", action: zoomOut)
    }
    .buttonStyle(.glass)
}

Text("3 selected").padding(8)
    .glassEffect(.regular.tint(.accentColor).interactive(), in: .capsule)   // default shape is capsule

// Morph: .glassEffect().glassEffectID("tools", in: ns) inside a GlassEffectContainer, change state in withAnimation;
// merge separate views into one shape: .glassEffectUnion(id: "group", namespace: ns)
```

- Variants: `Glass.regular` (default; blurs + adjusts luminosity; use for text-heavy UI), `Glass.clear` (only over
  rich media; add a ~35% dark dimming layer if the media is bright), `.identity` (no effect, for toggling).
  Modifiers: `.tint(_:)` (use sparingly, to signal meaning/primary action), `.interactive()` (press/hover response).
- `.backgroundExtensionEffect()` (macOS 26): on a hero image/background in `detail`, mirrors and blurs it under the
  floating sidebar/inspector so the content appears to extend edge to edge. Apply to the image, not the whole view.
- Scroll edge effect: automatic under toolbars on 26. Change only when needed:
  `.scrollEdgeEffectStyle(.hard, for: .top)` (opaque edge, dense toolbars/table headers) or `.soft`; prefer
  `.automatic`. One per scroll view; keep heights consistent across split panes. AppKit: `NSScrollEdgeEffectStyle` (26.1).
- Standard materials (content layer, all versions): `.background(.regularMaterial)`, `.thinMaterial`,
  `.thickMaterial`, `.ultraThinMaterial`, `.bar`; on shapes `.background(.thickMaterial, in: .rect(cornerRadius: 8))`.
  Choose by semantics, not color; put vibrant/semantic foreground styles (`.secondary`) on top.
- AppKit: `NSGlassEffectView` (`contentView`, `cornerRadius`, `tintColor`), `NSGlassEffectContainerView`,
  `NSBackgroundExtensionView` (macOS 26); pre-26 / content layer: `NSVisualEffectView` with `.material`
  (`.sidebar`, `.headerView`, `.titlebar`, `.menu`, `.popover`, `.hudWindow`, `.underWindowBackground`, …) and
  `.blendingMode` (`.behindWindow` / `.withinWindow`), `.state = .followsWindowActiveState`.
- `glassBackgroundEffect` is visionOS-only. Fallback for 14/15: `.bar`/`.regularMaterial` or bordered controls.

**Avoid:** glass on content (cards, list rows, table cells, app backgrounds); glass on glass (stacking a glass view
inside a toolbar item or sidebar); many independent glass views without a `GlassEffectContainer`; tinting every
glass element; custom toolbar backgrounds fighting the system effect; `.clear` glass over plain backgrounds.

## Colors, fonts, symbols
<!-- HIG: color, dark-mode, typography, sf-symbols, icons -->

| Purpose | SwiftUI | AppKit `NSColor` |
|---|---|---|
| Primary text | `.foregroundStyle(.primary)` | `labelColor` |
| Secondary / tertiary / quaternary text | `.secondary`, `.tertiary`, `.quaternary` | `secondaryLabelColor`, `tertiaryLabelColor`, `quaternaryLabelColor` |
| Separator | `.foregroundStyle(.separator)` / `Divider()` | `separatorColor` |
| Window background | `Color(nsColor: .windowBackgroundColor)` / `.background(.background)` | `windowBackgroundColor` |
| Table/browser background | `Color(nsColor: .controlBackgroundColor)` | `controlBackgroundColor` |
| Text editing / behind a page | `Color(nsColor: .textBackgroundColor)` / `.underPageBackgroundColor` | `textBackgroundColor`, `textColor`, `underPageBackgroundColor` |
| Selection fill | `.selection` ShapeStyle | `selectedContentBackgroundColor`; inactive: `unemphasizedSelectedContentBackgroundColor` |
| Links | `Link` (colored automatically) | `linkColor` |
| Accent | `.tint` / `Color.accentColor` | `controlAccentColor` |
| Alternating rows | `.alternatingRowBackgrounds()` | `alternatingContentBackgroundColors` |
| Focus ring / grid lines | automatic | `keyboardFocusIndicatorColor`, `gridColor` |

- Never hard-code light/dark hex values for UI chrome; use semantic colors or asset-catalog colors with Any/Dark
  (and High Contrast) variants. System hues: `Color.red/.orange/.yellow/.green/.mint/.teal/.cyan/.blue/.indigo/.purple/.pink/.brown/.gray`.
- Accent color: set `AccentColor` in the asset catalog (Xcode setting "Global Accent Color Name"). It applies only
  when the user's accent is Multicolor; otherwise their choice wins, so don't rely on it for meaning.
  Fixed-color sidebar icons: `Label { } icon: { Image(systemName:).foregroundStyle(.orange) }`.
- Custom component backgrounds in a neutral state may be slightly translucent so graphite-accent desktop tinting
  shows through; never translucent in colored states.
- Fonts: SF Pro via text styles. macOS has **no Dynamic Type**: text styles map to fixed sizes:
  `.largeTitle` 26, `.title` 22, `.title2` 17, `.title3` 15, `.headline` 13 bold, `.body` 13, `.callout` 12,
  `.subheadline` 11, `.footnote` 10, `.caption` 10, `.caption2` 10 pt. HIG: default 13 pt, minimum 10 pt.
  Use `.monospacedDigit()` for changing numbers, `.body.monospaced()` for code, `.textSelection(.enabled)` for copyable values.
  AppKit: `NSFont.systemFont(ofSize: NSFont.systemFontSize)`, `.preferredFont(forTextStyle:)`,
  `labelFont`, `menuFont`, `controlContentFont`, `toolTipsFont`, `userFixedPitchFont`.
- SF Symbols: `Image(systemName:)` / `Label(_, systemImage:)`; size with `.font` or `.imageScale(.small/.medium/.large)`,
  not `.resizable()`. Rendering: `.symbolRenderingMode(.hierarchical / .palette / .multicolor / .monochrome)`;
  variants `.symbolVariant(.fill)` (sidebars/toolbars pick variants automatically). Effects (macOS 14):
  `.symbolEffect(.bounce, value: count)`, `.symbolEffect(.pulse)` for in-progress, `.contentTransition(.symbolEffect(.replace))`.
  AppKit: `NSImage(systemSymbolName:accessibilityDescription:)` + `NSImage.SymbolConfiguration`.

**Avoid:** `Color.white`/`.black` backgrounds; gray text made by opacity on black; app-colored toolbars; custom fonts
in controls and menus; `.font(.system(size: 17))` everywhere (iOS body size).

## Accessibility and keyboard
<!-- HIG: accessibility, keyboards, focus-and-selection, voiceover, motion -->

```swift
struct ItemRow: View {
    let item: Item
    @FocusState private var focused: Bool
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    var body: some View {
        HStack { Image(systemName: item.icon); Text(item.name); Spacer(); RatingView(item.rating) }
            .accessibilityElement(children: .combine)
            .accessibilityLabel("\(item.name), \(item.rating) stars")
            .accessibilityAction(named: "Mark as Favorite") { item.favorite() }
            .focusable(interactions: .activate)          // macOS 14: focusable for Full Keyboard Access
            .focused($focused)
            .onKeyPress(.space) { quickLook(item); return .handled }   // macOS 14
            .onKeyPress(.return) { open(item); return .handled }
            .animation(reduceMotion ? nil : .snappy, value: item.rating)
    }
}
```

- Label every icon-only control: prefer `Button("Delete", systemImage: "trash")` over an `Image` label plus
  `.accessibilityLabel`. `.help()` is a tooltip, not a substitute for a label.
- Keyboard: every action reachable by keyboard; Tab/Shift-Tab between controls, Control-Tab between groups,
  arrow keys within lists/tables, Return for default button, Esc to cancel/close popovers/sheets
  (`.onExitCommand { }`), Delete key in lists (`.onDeleteCommand { }`), Copy (`.onCopyCommand`, `.copyable`).
- Focus: `@FocusState` + `.focused(_:equals:)`; `.defaultFocus($field, .name)` for the first field in sheets;
  `.focusSection()` to group directional focus; `.focusEffectDisabled()` only when you draw your own focus ring.
- Full Keyboard Access (System Settings > Keyboard > Keyboard navigation): standard controls handle it; custom views
  need `.focusable()`. Check `NSApp.isFullKeyboardAccessEnabled` if behavior must differ.
- Environment values to honor: `accessibilityReduceMotion` (replace slides/zooms with fades or none),
  `accessibilityReduceTransparency` (glass/materials become opaque automatically for system UI; mirror that in
  custom views), `accessibilityDifferentiateWithoutColor`, `colorSchemeContrast == .increased`,
  `accessibilityShowButtonShapes`.
- VoiceOver: custom rotors `.accessibilityRotor("Unread") { … }`; announce async results with
  `AccessibilityNotification.Announcement("Export finished").post()` (Accessibility framework, macOS 14); hide decoration `.accessibilityHidden(true)`;
  Voice Control names `.accessibilityInputLabels([...])`.
- AppKit: `setAccessibilityLabel`, `NSAccessibilityCustomRotor`, `NSAccessibility.post(element:notification:)`.

**Avoid:** keyboard traps in custom canvases; tap-only gestures with no menu/keyboard path; hover-only reveal with
no other path; animations that ignore Reduce Motion; information conveyed by color alone.

## Pitfalls: stack-specific iOS-isms
<!-- HIG: designing-for-macos, layout, sidebars, toolbars, settings, the-menu-bar, tab-bars -->

Only rows that need SwiftUI/AppKit API knowledge. For the generic iOS-isms list (tab bars, hamburger menus, cards, settings gears, bottom bars) see SKILL.md.

| iOS-ism / mistake | Do this on Mac instead |
|---|---|
| `NavigationStack` push-only UI, back buttons everywhere | `NavigationSplitView` sidebar/content/detail; selection drives detail |
| `TabView` as top-level navigation | `List` + `.listStyle(.sidebar)`, or `TabView` + `.tabViewStyle(.sidebarAdaptable)` (macOS 15) |
| `.navigationBarTitle`, `.navigationBarItems` | `.navigationTitle`, `.navigationSubtitle`, `.toolbar { }` |
| `.listStyle(.insetGrouped)` / `.grouped` | Not available on macOS; use `.inset`, `.sidebar`, `.bordered`, or `Form` + `.formStyle(.grouped)` |
| `fullScreenCover` | Not on macOS; use a sheet or a new window |
| `.font(.system(size: 17))`, 44 pt fixed touch targets | Default control sizes, `.body` = 13 pt, `.controlSize` for density |
| Swipe actions as the only way to delete | Delete key (`.onDeleteCommand`), Edit > Delete, context menu (`.swipeActions` is fine as an extra) |
| Action sheets from the bottom | `.confirmationDialog` (renders as alert) or a pull-down `Menu` |
| Shortcuts only via `.onKeyPress`, no menu commands | `CommandMenu`/`CommandGroup` with `.keyboardShortcut` |
| Single fixed-size window, no restoration | Resizable `WindowGroup` with min size, `@SceneStorage` |
| Custom glass everywhere; custom title bar/traffic lights | System glass and chrome; content stays solid/material |
| `LSUIElement` app that can't be reached after hiding its extra | `applicationShouldHandleReopen(_:hasVisibleWindows:)`, open Settings |
| Open at Login enabled silently | Opt-in Toggle in Settings via `SMAppService.mainApp` |

Pre-ship: standard App/File/Edit/View/Window/Help menus present; every toolbar/context action in a menu; commands
disable with no selection; windows resize and restore; Light/Dark/Increase Contrast/Reduce Transparency/Reduce Motion
checked; Tab reaches every control; no custom glass in content; 26-only APIs gated with a 14/15 fallback.
