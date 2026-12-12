# SwiftUI and UIKit API map for iPhone and iPad HIG controls

Purpose: lookup tables and small snippets that map HIG concepts to SwiftUI and UIKit APIs on iOS and iPadOS 26 (Liquid Glass), with availability notes for iOS 17/18 targets: navigation bars, toolbars, presentation, lists, search, controls, text input, haptics, Dynamic Type, safe areas, size classes, glass, colors, symbols, accessibility, iPad keyboard and pointer. Availability was checked against Apple's documentation JSON (December 2026); all names were confirmed.

Read when: you know which HIG control or behavior you need and want the API name, its availability, or the UIKit fallback. For app skeletons, scenes and widgets see `swiftui-app-structure.md`. General rules (Liquid Glass concepts, SF Symbols, writing) live in `apple-hig-core`.

## Contents

- [Navigation bar and titles](#navigation-bar-and-titles)
- [Toolbars](#toolbars)
- [Sheets and presentation](#sheets-and-presentation)
- [Lists](#lists)
- [Search](#search)
- [Controls mapping](#controls-mapping)
- [Text input and keyboard](#text-input-and-keyboard)
- [Haptics](#haptics)
- [Dynamic Type](#dynamic-type)
- [Safe areas and layout](#safe-areas-and-layout)
- [Size classes and iPad adaptation](#size-classes-and-ipad-adaptation)
- [Liquid Glass](#liquid-glass)
- [Colors and SF Symbols](#colors-and-sf-symbols)
- [Accessibility](#accessibility)
- [iPad keyboard and pointer](#ipad-keyboard-and-pointer)
- [Pitfalls](#pitfalls)

## Navigation bar and titles
<!-- HIG: navigation-bars, toolbars -->

| Need | SwiftUI | UIKit | Since |
|---|---|---|---|
| Title | `.navigationTitle("Inbox")` | `navigationItem.title` | iOS 16 |
| Subtitle under the title | `.navigationSubtitle("12 unread")` | `navigationItem.subtitle` | iOS 26 |
| Large vs inline title | `.navigationBarTitleDisplayMode(.large / .inline / .automatic)` | `navigationItem.largeTitleDisplayMode`, `navigationBar.prefersLargeTitles` | iOS 14 |
| Title menu (rename, duplicate) | `.toolbarTitleMenu { ... }` | `navigationItem.titleMenuProvider` | iOS 16 |
| Custom title view | `ToolbarItem(placement: .principal) { ... }` | `navigationItem.titleView` | iOS 14 |
| Hide the bar | `.toolbarVisibility(.hidden, for: .navigationBar)` | `setNavigationBarHidden(_:animated:)` | iOS 18 |
| Hide back button | `.navigationBarBackButtonHidden(true)` | `navigationItem.hidesBackButton` | iOS 13 |

- Large title on top-level screens, inline on pushed screens. The back button label takes the previous title (or "Back"); keep titles short so it does not truncate.
- Do not draw your own title above the bar. A `ScrollView`/`List` as primary content lets the large title collapse; a non-scrolling root keeps it large.
- iOS 26 note: the bar and its buttons float on glass above the content; scroll content under them with the scroll edge effect (see [Liquid Glass](#liquid-glass)). Do not add a custom bar background color.

## Toolbars
<!-- HIG: toolbars, navigation-bars, tab-bars -->

```swift
.toolbar {
    ToolbarItem(placement: .cancellationAction) { Button("Cancel") { dismiss() } }
    ToolbarItem(placement: .confirmationAction) { Button("Save") { save() } }
    ToolbarItemGroup(placement: .topBarTrailing) {
        Button("Share", systemImage: "square.and.arrow.up") { }
        Menu("More", systemImage: "ellipsis.circle") { Button("Duplicate") { } }
    }
    ToolbarSpacer(.fixed, placement: .topBarTrailing)   // iOS 26: split glass groups
    ToolbarItem(placement: .bottomBar) { Button("Filter", systemImage: "line.3.horizontal.decrease") { } }
    ToolbarItem(placement: .keyboard) { Button("Done") { focused = false } }
}
```

| Placement | Where on iPhone | iPad / notes |
|---|---|---|
| `.topBarLeading` | leading edge of nav bar (replaces deprecated `.navigationBarLeading`) | window controls may overlap in windowed mode: leave leading corner free |
| `.topBarTrailing` | trailing edge: primary actions, up to about 2 to 3 | the common place for "Add", "Share", "More" |
| `.principal` | center of nav bar | custom title or segmented control; replaces the title |
| `.bottomBar` | bottom toolbar above the home indicator | for contextual actions; alongside a tab bar they stack, so avoid both |
| `.keyboard` | accessory above the software keyboard | hidden with a hardware keyboard |
| `.confirmationAction` / `.cancellationAction` | trailing / leading in sheets | semantic: use in modals, system picks position |
| `.primaryAction` | system chooses the prominent spot | `.secondaryAction` (iOS 16) goes into overflow menu on iPad |
| `.destructiveAction` | red styling where applicable | for "Delete" in editors |

- Items are borderless bar buttons with a shared glass background per group on iOS 26. `ToolbarSpacer(.fixed)` splits groups, `.flexible` pushes items apart (iOS 26); hide the shared background on one item with `.sharedBackgroundVisibility(.hidden)` (applies to toolbar content, iOS 26).
- Use text labels for clear verbs ("Save", "Done"), SF Symbols for well-known actions; prefer `Button("Title", systemImage:)` so VoiceOver and Voice Control get a label. Keep touch targets at least 44 x 44 pt (the bar enforces it; custom views do not).
- Prominent confirmation: `Button("Save") { }.buttonStyle(.borderedProminent)` inside `.confirmationAction` renders the glass prominent style on iOS 26.
- Bottom search: `.searchable` in a `NavigationSplitView` detail or `NavigationStack` on iPhone shows at the bottom on iOS 26; reposition it with `DefaultToolbarItem(kind: .search, placement: .bottomBar)` (iOS 26). `.toolbarRole(.editor)` suits editors.
- UIKit: `UIBarButtonItem`, `navigationItem.leftBarButtonItems/rightBarButtonItems`, `UIBarButtonItem.fixedSpace()` / `.flexibleSpace()`, `toolbarItems` with `navigationController.setToolbarHidden(false, animated:)`, `inputAccessoryView` for keyboard accessories.

## Sheets and presentation
<!-- HIG: sheets, modality, popovers, alerts, action-sheets, panels -->

| HIG pattern | SwiftUI | UIKit | Since |
|---|---|---|---|
| Sheet | `.sheet(isPresented:onDismiss:content:)`, `.sheet(item:)` | `present(_:animated:)` with `.pageSheet` | iOS 13 |
| Detents | `.presentationDetents([.medium, .large])`, `.fraction(0.4)`, `.height(300)`, `.custom` | `sheetPresentationController.detents = [.medium(), .large()]` | iOS 16 |
| Grabber | `.presentationDragIndicator(.visible)` | `prefersGrabberVisible` | iOS 16 |
| Interact with content behind a non-large sheet | `.presentationBackgroundInteraction(.enabled(upThrough: .medium))` | `largestUndimmedDetentIdentifier` | iOS 16.4 |
| Size on iPad | `.presentationSizing(.form / .page / .fitted)` | `preferredContentSize` | iOS 18 |
| Full screen | `.fullScreenCover(isPresented:)` | `.fullScreen` | iOS 14 |
| Popover | `.popover(isPresented:attachmentAnchor:arrowEdge:)` | `UIPopoverPresentationController` | iOS 13 |
| Alert | `.alert(_:isPresented:actions:message:)` | `UIAlertController(.alert)` | iOS 15 |
| Action sheet | `.confirmationDialog(_:isPresented:titleVisibility:actions:message:)` | `UIAlertController(.actionSheet)` | iOS 15 |
| Block swipe-down dismiss | `.interactiveDismissDisabled(isDirty)` | `isModalInPresentation` | iOS 15 |
| Dismiss from inside | `@Environment(\.dismiss) var dismiss` | `dismiss(animated:)` | iOS 15 |
| Zoom transition into detail | `.matchedTransitionSource(id:in:)` + `.navigationTransition(.zoom(sourceID:in:))` | `preferredTransition = .zoom` | iOS 18 |

```swift
.sheet(item: $editing) { item in
    NavigationStack {
        EditForm(item: item)
            .navigationTitle("Edit")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar { /* Cancel + Save */ }
            .interactiveDismissDisabled(item.hasUnsavedChanges)   // reason: swipe-down would drop edits silently
    }
    .presentationDetents([.medium, .large])
    .presentationDragIndicator(.visible)
}
```

- Sheets inherit the Liquid Glass material at partial height and become opaque at full height; do not paint a solid `.presentationBackground` on partial detents unless required.
- Give every sheet a clear exit: Cancel/Done in the toolbar, or the grabber for resizable sheets. A modal with an editable form and `interactiveDismissDisabled` must offer Cancel plus a `confirmationDialog` for discarding changes.
- `interactiveDismissDisabled(_:)` is for unsaved edits or an in-flight operation only. Never use it to trap people; the Cancel button must still work.
- Popover on iPad is a floating bubble anchored to its source (`arrowEdge`); on compact width (iPhone, narrow Split View) it turns into a sheet by default. Keep the sheet adaptation for tall content; force a real popover on iPhone only for small menus: `.presentationCompactAdaptation(.popover)` (iOS 16.4; `.sheet`, `.fullScreenCover`, `.none` are other values).
- Alerts: short title, optional one-line message, 1 to 2 buttons (3 maximum), destructive one marked `Button(role: .destructive)`, cancel `Button(role: .cancel)`. Use `confirmationDialog` (an action sheet; anchored like a popover on iPad) for choices tied to a user action; put `Cancel` last.
- UIKit: `UISheetPresentationController` (`detents`, `selectedDetentIdentifier`, `prefersGrabberVisible`, `prefersEdgeAttachedInCompactHeight`), `UIAdaptivePresentationControllerDelegate` for dismissal checks (`presentationControllerDidAttemptToDismiss`).

## Lists
<!-- HIG: lists-and-tables, collections, scroll-views, context-menus -->

| Need | SwiftUI | UIKit |
|---|---|---|
| Content list / feed | `List { }.listStyle(.plain)` | `UITableView(.plain)` or list `UICollectionLayoutListConfiguration(.plain)` |
| Grouped sections, forms, settings | `.listStyle(.insetGrouped)` (default for `Form`) | `.insetGrouped` appearance |
| Sidebar rows | `.listStyle(.sidebar)` | `.sidebar` appearance, `UISplitViewController` |
| Swipe actions | `.swipeActions(edge: .trailing, allowsFullSwipe: true) { Button(role: .destructive) { ... } }` | `UIContextualAction`, `UISwipeActionsConfiguration` |
| Pull to refresh | `.refreshable { await load() }` | `UIRefreshControl` |
| Reorder | `ForEach { }.onMove { from, to in }` + `EditButton()` | `canMoveRowAt`, `UICollectionView` reordering |
| Delete in edit mode | `.onDelete { offsets in }` | `commit editingStyle` |
| Edit state | `@Environment(\.editMode)`, `EditButton()` | `setEditing(_:animated:)` |
| Selection | `List(selection: $ids)` (multi-selection enters edit mode) | `allowsMultipleSelection` |
| Empty state | `ContentUnavailableView` (iOS 17) | `UIContentUnavailableConfiguration` (iOS 17) |
| Context menu with preview | `.contextMenu { actions } preview: { PreviewView() }` | `UIContextMenuInteraction`, `UIContextMenuConfiguration(previewProvider:)` |
| Cell badge / accessory | `.badge(3)`, `Label`, `LabeledContent` | `UIListContentConfiguration`, accessories |

```swift
List {
    ForEach(items) { item in
        ItemRow(item: item)
            .swipeActions(edge: .trailing) { Button("Delete", systemImage: "trash", role: .destructive) { store.delete(item) } }
            .swipeActions(edge: .leading) { Button("Pin", systemImage: "pin") { store.pin(item) }.tint(.orange) }
            .contextMenu { Button("Share", systemImage: "square.and.arrow.up") { } } preview: { ItemPreview(item: item) }
    }
    .onMove { store.move(from: $0, to: $1) }
}
.toolbar { EditButton() }
.refreshable { await store.reload() }
```

- Make every swipe action available elsewhere (context menu, detail screen, VoiceOver custom actions): swipes are shortcuts, not the only path. Destructive actions on the trailing edge, full swipe only when safe or undoable.
- A context menu on an item duplicates, not replaces, visible controls; give long-press menus verbs with SF Symbols and destructive items last. Do not offer both a context menu and an edit menu on the same item.
- Use `.insetGrouped` for settings or heterogeneous data, `.plain` for homogeneous long lists; on iPad regular width, list sections inset automatically.
- Large data: `List`/`LazyVStack` inside `ScrollView`; never `VStack` for hundreds of rows. Provide stable `id`s.
- iPad: `.contextMenu` also opens by secondary click; combine with hover (`.hoverEffect`) and drag (`.draggable`, `.dropDestination` iOS 16; `onInsert` for list drops).

## Search
<!-- HIG: search-fields, searching, tab-bars -->

| Need | SwiftUI | Since |
|---|---|---|
| Search field | `.searchable(text: $q, placement: .automatic, prompt: "Search")` | iOS 15/16 |
| Placements | `.automatic`, `.navigationBarDrawer(displayMode: .always)`, `.toolbar`, `.sidebar` | iOS 15 |
| Scopes | `.searchScopes($scope) { Text("All").tag(Scope.all) }` (place after `.searchable`) | iOS 16.4 |
| Suggestions | `.searchSuggestions { Text("swift").searchCompletion("swift") }` | iOS 16 |
| Tokens | `.searchable(text:tokens:suggestedTokens:isPresented:placement:prompt:token:)` | iOS 17 |
| Submit | `.onSubmit(of: .search) { run() }` | iOS 15 |
| Is searching / dismiss | `@Environment(\.isSearching)`, `@Environment(\.dismissSearch)` (read from a child of the searchable view) | iOS 15 |
| Programmatic focus | `.searchFocused($isFocused)` | iOS 18 |
| Search in tab bar | `Tab(role: .search)` in `TabView` | iOS 18 |
| Bottom field behavior | `.searchToolbarBehavior(.minimized)` (after `.searchable`) | iOS 26 |
| UIKit | `UISearchController`, `navigationItem.searchController`, `UISearchBar.scopeButtonTitles`, `UISearchSuggestion` | |

```swift
List(results) { ResultRow(result: $0) }
    .searchable(text: $query, prompt: "Songs, Artists")
    .searchScopes($scope) { ForEach(Scope.allCases) { Text($0.title).tag($0) } }
    .searchSuggestions { ForEach(suggestions, id: \.self) { Text($0).searchCompletion($0) } }
    .onSubmit(of: .search) { await run() }
```

- On iPhone with iOS 26 the field sits at the bottom by default in many containers (reachable by thumb); on iPad it is in the top bar or sidebar. If the app has tabs and search is a top-level goal, prefer `Tab(role: .search)`.
- Show recent searches or suggestions while the field is empty and focused; show `ContentUnavailableView.search(text:)` when no results (iOS 17).
- Do not put `searchable` on the `NavigationStack` root if you want it to appear per screen; it belongs on the content view inside the stack. In a `NavigationSplitView`, put it on the column whose content it filters.

## Controls mapping
<!-- HIG: buttons, toggles, pickers, segmented-controls, sliders, steppers, menus, pull-down-buttons, progress-indicators, text-fields -->

| HIG control | SwiftUI | UIKit |
|---|---|---|
| Button | `Button("Title", systemImage:) { }`, `.buttonStyle(.bordered / .borderedProminent / .plain / .glass / .glassProminent)`, `.buttonBorderShape(.capsule)`, `.controlSize(.large)` | `UIButton` + `UIButton.Configuration` (`.filled()`, `.tinted()`, `.glass()` verify) |
| Destructive button | `Button(role: .destructive)` | `UIAction` with `.destructive` attributes |
| Toggle (switch) | `Toggle("Wi-Fi", isOn:)`, only in a list row | `UISwitch` |
| Segmented control | `Picker("", selection:) { }.pickerStyle(.segmented)` (2 to 5 segments) | `UISegmentedControl` |
| Pop-up / pull-down | `Picker` with `.pickerStyle(.menu)`; `Menu { } label: { }` for actions | `UIButton` with `menu` + `changesSelectionAsPrimaryAction` |
| Menu with primary action | `Menu("Share") { } primaryAction: { }` | `UIButton.menu` + `showsMenuAsPrimaryAction` |
| Stepper | `Stepper(value:in:step:)` | `UIStepper` |
| Slider | `Slider(value:in:step:)` (iOS 26 ticks: `Slider(value:in:step:)` with `ticks:` verify) | `UISlider` |
| Date / time | `DatePicker`, `.datePickerStyle(.compact / .graphical / .wheel)` | `UIDatePicker` (`.compact`, `.inline`, `.wheels`) |
| Color | `ColorPicker` | `UIColorWell`, `UIColorPickerViewController` |
| Progress | `ProgressView(value:)` bar, `ProgressView()` spinner, `.progressViewStyle` | `UIProgressView`, `UIActivityIndicatorView` |
| Disclosure | `DisclosureGroup`, `Section(isExpanded:)` | `UICollectionView` expandable sections |
| Text label with icon | `Label("Title", systemImage:)`, `.labelStyle(.iconOnly / .titleAndIcon)` | `UIListContentConfiguration`, `UIButton` image |
| Share | `ShareLink(item:)` | `UIActivityViewController` |
| Link | `Link("Terms", destination:)`, `@Environment(\.openURL)` | `UIApplication.open(_:)` |

- Primary action per screen: one `.borderedProminent` (or `.glassProminent` on iOS 26 when over rich content); secondary `.bordered`; tertiary `.plain`. A switch is only for an immediate on/off inside a row; elsewhere use a checkbox-like `Button` with a symbol or a segmented control.
- Segmented controls switch views of the same content; to switch sections of the app use tabs. Pickers: `.menu` for 5 or more short choices, `.navigationLink` for long lists inside forms, `.wheel` only for dates and time.
- Controls need 44 x 44 pt hit regions: for smaller visuals add `.frame(minWidth: 44, minHeight: 44)` plus `.contentShape(Rectangle())`.
- Long-running action: show a `ProgressView` in the button label and disable it (`UIButton.Configuration.showsActivityIndicator` in UIKit) instead of a modal spinner.

## Text input and keyboard
<!-- HIG: text-fields, text-views, keyboards, entering-data -->

```swift
TextField("Email", text: $email)
    .keyboardType(.emailAddress)
    .textContentType(.emailAddress)               // enables AutoFill; also .username, .password, .newPassword, .oneTimeCode, .postalCode
    .textInputAutocapitalization(.never)
    .autocorrectionDisabled()
    .submitLabel(.next)                           // .done, .go, .search, .send, .continue
    .focused($field, equals: .email)
    .onSubmit { field = .password }
SecureField("Password", text: $password).textContentType(.password).submitLabel(.go)
```

| Need | API | Notes |
|---|---|---|
| Keyboard layout | `.keyboardType(.default / .emailAddress / .numberPad / .decimalPad / .phonePad / .URL / .webSearch / .asciiCapable)` | UIKit `keyboardType`; `.numberPad` has no return key: add a `.keyboard` toolbar "Done" |
| AutoFill semantics | `.textContentType(_:)` | exists on iOS (`UITextContentType`); the docs JSON only reports a macOS overload for the page, treat as iOS 13 and verify the exact symbol you use |
| Return key | `.submitLabel(_:)` + `.onSubmit { }` | iOS 15 |
| Focus | `@FocusState` with `.focused($f)` or `.focused($f, equals:)`, `.defaultFocus` (iOS 17) | set `field = nil` to dismiss the keyboard |
| Dismiss on scroll | `.scrollDismissesKeyboard(.interactively)` | iOS 16; default for `Form`/`List` is already interactive |
| Capitalization | `.textInputAutocapitalization(.words / .sentences / .never)` | iOS 15 |
| Multi-line | `TextField(..., axis: .vertical).lineLimit(1...5)` or `TextEditor` | iOS 16 |
| Done button above keyboard | `ToolbarItem(placement: .keyboard)` | |
| Keyboard avoidance | automatic for scroll content; `.scrollDismissesKeyboard`, `.safeAreaInset(edge: .bottom)` for pinned inputs; `.ignoresSafeArea(.keyboard)` only to opt out | |

- Pick the narrowest keyboard (email, number, URL) and the right content type so AutoFill and password managers work. Prefer Sign in with Apple and passkeys; do not disable paste on password fields.
- Validate on submit or when a field loses focus, not on every keystroke; show the message next to the field.
- UIKit: `UITextField`/`UITextView` with `keyboardType`, `textContentType`, `returnKeyType`, `inputAccessoryView`, `UIKeyboardLayoutGuide` (iOS 15) for pinning views above the keyboard.

## Haptics
<!-- HIG: playing-haptics, feedback -->

```swift
Button("Add") { items.append(.new); count += 1 }
    .sensoryFeedback(.success, trigger: count)           // iOS 17: .success, .warning, .error, .selection, .impact, .increase, .decrease, .start, .stop, .alignment, .levelChange
```

- `.sensoryFeedback(_:trigger:)` fires when `trigger` changes; also `(_:trigger:condition:)` and a closure form. Pair a haptic with a visual change, never rely on it alone, and do not add haptics to standard controls (they already provide them).
- Use `.success/.warning/.error` for task outcomes, `.selection` for discrete picker changes, `.impact(flexibility:intensity:)` for physical collisions; rare and meaningful.
- UIKit/Core Haptics: `UINotificationFeedbackGenerator`, `UIImpactFeedbackGenerator(style:)`, `UISelectionFeedbackGenerator` (all iOS 10; call `prepare()` before expected use), `CHHapticEngine` for custom patterns. iPad has no Taptic Engine: haptics do nothing there, so never encode information only in them.

## Dynamic Type
<!-- HIG: typography, accessibility, layout -->

| Need | API |
|---|---|
| Semantic styles | `.font(.largeTitle / .title / .title2 / .title3 / .headline / .body / .callout / .subheadline / .footnote / .caption / .caption2)`, `.fontWeight`, `.fontDesign` |
| Scale a number | `@ScaledMetric(relativeTo: .body) var iconSize = 24` |
| Custom font that scales | `.font(.custom("Name", size: 17, relativeTo: .body))` |
| Limit scaling (rare) | `.dynamicTypeSize(...DynamicTypeSize.accessibility3)` |
| Read the size | `@Environment(\.dynamicTypeSize)`, `dynamicTypeSize.isAccessibilitySize` |
| Adapt layout | `ViewThatFits { HStack { ... } VStack { ... } }`, `AnyLayout(dynamicTypeSize.isAccessibilitySize ? VStackLayout() : HStackLayout())` |
| UIKit | `UIFont.preferredFont(forTextStyle:)`, `adjustsFontForContentSizeCategory = true`, `UIFontMetrics(forTextStyle:).scaledFont(for:)` |

- Default body size is 17 pt; the system supports 12 sizes from xSmall (body 14 pt) to AX5 (body 53 pt). Test at the largest standard size and at least AX3.
- At accessibility sizes switch horizontal rows to vertical stacks, move toolbar text actions into overflow, and let list rows grow; never clip text with a fixed `.frame(height:)`.

## Safe areas and layout
<!-- HIG: layout, scroll-views -->

| Need | API |
|---|---|
| Pin a bar or button to an edge | `.safeAreaInset(edge: .bottom) { ... }` (content scrolls clear of it) |
| Extend only a background | `.background(Color.x.ignoresSafeArea())` or `.background { Color.x.ignoresSafeArea() }` |
| Extend an image under bars | `.backgroundExtensionEffect()` (iOS 26) on the hero/detail artwork |
| Scroll content margins | `.contentMargins(.horizontal, 16, for: .scrollContent)` (iOS 17) |
| Readable width on iPad | `.frame(maxWidth: 680)` centered, or `Form`/`List` which inset; `.containerRelativeFrame(.horizontal) { w, _ in w * 0.8 }` (iOS 17) |
| Grid | `LazyVGrid(columns: [GridItem(.adaptive(minimum: 160))])`, `Grid` |
| Keyboard | `.ignoresSafeArea(.keyboard)` only to opt out |
| UIKit | `view.safeAreaLayoutGuide`, `view.layoutMarginsGuide`, `readableContentGuide`, `UIKeyboardLayoutGuide` |

- Content stays inside the safe area; only backgrounds, maps and full-bleed media extend under the bars, and the content on top still respects the safe area. Leave the status bar, Dynamic Island, home indicator and rounded corners alone.
- Never lay out with `UIScreen.main.bounds`, fixed device widths or `GeometryReader` on the whole screen for basic placement: windows resize on iPad. Read the container (`GeometryReader` locally, `containerRelativeFrame`, size classes).
- Standard margins: 16 pt on compact width (20 pt on larger phones through `.scenePadding`/system margins), more on regular width; keep controls spaced at least 8 pt apart; 44 x 44 pt minimum targets.

## Size classes and iPad adaptation
<!-- HIG: layout, designing-for-ipados, multitasking -->

```swift
@Environment(\.horizontalSizeClass) private var hSize
@Environment(\.verticalSizeClass) private var vSize

var body: some View {
    let layout = hSize == .regular ? AnyLayout(HStackLayout(alignment: .top, spacing: 24)) : AnyLayout(VStackLayout(spacing: 16))
    layout { Hero(); Details() }
}
```

| Context | Horizontal | Vertical |
|---|---|---|
| iPhone portrait | compact | regular |
| iPhone landscape (large models) | compact or regular | compact |
| iPad full screen | regular | regular |
| iPad Split View 1/3, Slide Over | compact | regular |
| iPad Split View 1/2, 2/3 | regular (wide) or compact (narrow) | regular |

- Branch on size class (or container width), not on idiom or device name. Same code must survive Split View, Slide Over and Stage Manager-style resizing.
- Prefer self-adapting containers: `NavigationSplitView`, `TabView(.sidebarAdaptable)`, `ViewThatFits`, adaptive grids, `.inspector`.
- UIKit: `traitCollection.horizontalSizeClass`, `registerForTraitChanges` (iOS 17), `UIViewControllerTransitionCoordinator` for size changes.

## Liquid Glass
<!-- HIG: materials, toolbars, tab-bars -->

Standard components adopt glass when rebuilt with the iOS 26 SDK. Add custom glass only for your own floating controls over content; see `apple-hig-core` for when.

| Need | SwiftUI (iOS 26) | UIKit (iOS 26) |
|---|---|---|
| Glass on a custom view | `.glassEffect(.regular, in: .capsule)`, `.glassEffect(.regular.tint(.blue).interactive())` | `UIVisualEffectView(effect: UIGlassEffect())` |
| Group glass shapes so they blend and morph | `GlassEffectContainer(spacing: 24) { ... }` | `UIGlassContainerEffect` |
| Morph between states | `.glassEffectID(id, in: namespace)`, `.glassEffectUnion(id:namespace:)` | |
| Buttons | `.buttonStyle(.glass)`, `.buttonStyle(.glassProminent)` | `UIButton.Configuration.glass()` / `.prominentGlass()` |
| Scroll edge under bars | `.scrollEdgeEffectStyle(.soft / .hard, for: .top)` | `UIScrollView` edge effects (`topEdgeEffect`, verify) |
| Artwork flowing under a sidebar/bar | `.backgroundExtensionEffect()` | `UIBackgroundExtensionView` |
| Tab bar behaviors | `.tabBarMinimizeBehavior(.onScrollDown)`, `.tabViewBottomAccessory { }` | `UITabBarController.tabBarMinimizeBehavior`, `bottomAccessory` |
| Toolbar groups | `ToolbarSpacer`, `.sharedBackgroundVisibility(.hidden)` | `UIBarButtonItem.hidesSharedBackground` |
| Fallback | `.background(.regularMaterial, in: .capsule)` | `UIBlurEffect(style: .systemMaterial)` |

```swift
GlassEffectContainer(spacing: 16) {
    HStack(spacing: 16) {
        Button("Edit", systemImage: "pencil") { }.buttonStyle(.glass)
        Button("Share", systemImage: "square.and.arrow.up") { }.buttonStyle(.glass)
    }
}
```

- Glass is for the navigation and control layer that floats above content, never for content itself, never stacked glass-on-glass; one `GlassEffectContainer` per cluster of neighboring effects.

## Colors and SF Symbols
<!-- HIG: color, dark-mode, sf-symbols, materials -->

| Role | SwiftUI | UIKit |
|---|---|---|
| Primary screen background | `Color(.systemBackground)` | `UIColor.systemBackground` |
| Secondary / tertiary background | `Color(.secondarySystemBackground)`, `Color(.tertiarySystemBackground)` | `.secondarySystemBackground` |
| Grouped screens (`.insetGrouped`) | `Color(.systemGroupedBackground)`, `Color(.secondarySystemGroupedBackground)` | `.systemGroupedBackground` |
| Text | `.foregroundStyle(.primary / .secondary / .tertiary / .quaternary)` | `UIColor.label`, `.secondaryLabel`, `.tertiaryLabel` |
| Separators, links, placeholder | `Color(.separator)`, `Color(.link)`, `Color(.placeholderText)` | `.separator`, `.link`, `.placeholderText` |
| System accent | `.tint(.blue)` on a view or app-wide `AccentColor` asset | `tintColor` |
| System colors | `.red`, `.orange`, `.green`, `.indigo` (adapt to Dark Mode and contrast) | `UIColor.systemRed` |
| Custom adaptive color | asset catalog color with Any/Dark and High Contrast variants; `Color("Name")` | `UIColor(named:)` |
| Materials | `.background(.regularMaterial)`; `.ultraThin / .thin / .regular / .thick` | `UIBlurEffect.Style.systemMaterial` |

- `Color(.systemBackground)` bridges from `UIColor` (iOS 15). Use the grouped set only when the screen is a grouped list; elsewhere the system set. Primary background for the whole view, secondary for grouping within, tertiary within secondary.
- Always `.foregroundStyle`, not `.foregroundColor` (deprecated style). Semantic styles (`.secondary`) keep contrast in both appearances.
- Do not hard-code hex colors for text or backgrounds; never convey state by color alone (see `accessibilityDifferentiateWithoutColor`).

SF Symbols:

```swift
Image(systemName: "wifi")
    .symbolRenderingMode(.hierarchical)               // .monochrome, .hierarchical, .palette, .multicolor
    .symbolVariant(.fill)                              // tab bars use fill automatically
    .symbolEffect(.bounce, value: tapCount)            // iOS 17: .pulse, .variableColor, .wiggle (18), .rotate (18), .breathe (18)
    .font(.title2)                                     // symbols scale with Dynamic Type
```

- Use `Label("Title", systemImage:)` so the symbol and text share weight and size. Use `.symbolEffect(_:options:isActive:)` for states and `.contentTransition(.symbolEffect(.replace))` when swapping symbols.
- `.symbolRenderingMode` needs iOS 15, `.symbolEffect` iOS 17. Custom symbols: SF Symbols app templates exported to the asset catalog. Naming and selection rules: `apple-hig-core`.

## Accessibility
<!-- HIG: accessibility, voiceover, motion -->

| Need | SwiftUI | UIKit |
|---|---|---|
| Spoken name | `.accessibilityLabel("Delete message")` (icon-only buttons) | `accessibilityLabel` |
| Extra hint | `.accessibilityHint("Removes it from the inbox")` (sparingly) | `accessibilityHint` |
| Current value | `.accessibilityValue("50 percent")` | `accessibilityValue` |
| Group children into one element | `.accessibilityElement(children: .combine / .ignore / .contain)` | `isAccessibilityElement`, `accessibilityElements` |
| Traits | `.accessibilityAddTraits(.isHeader / .isButton / .isSelected)` | `accessibilityTraits` |
| Custom actions (swipe alternatives) | `.accessibilityAction(named: "Pin") { }`, `.accessibilityActions { }` | `accessibilityCustomActions` |
| Adjustable (slider-like) | `.accessibilityAdjustableAction { direction in }` | `.adjustable` trait + `accessibilityIncrement()` |
| Rebuild a custom control as a system one | `.accessibilityRepresentation { Slider(value: $v) }` | custom `accessibilityElements` |
| Voice Control names | `.accessibilityInputLabels(["Delete", "Remove"])` | `accessibilityUserInputLabels` |

- Reduce Motion: `@Environment(\.accessibilityReduceMotion)`; replace parallax/zoom transitions with fades. Also `accessibilityReduceTransparency`, `accessibilityDifferentiateWithoutColor`, `colorSchemeContrast`, `legibilityWeight`.
- Every custom gesture (long press, drag, swipe) needs an equivalent `accessibilityAction` or visible button. Contrast: 4.5:1 for body text, 3:1 for large text and icons.
- Minimum hit area 44 x 44 pt; `.contentShape` to enlarge. Support Dark Mode via semantic colors and asset catalog; test with Bold Text, Larger Text and Button Shapes.

## iPad keyboard and pointer
<!-- HIG: keyboards, pointing-devices, the-menu-bar, drag-and-drop, designing-for-ipados -->

| Need | SwiftUI | UIKit |
|---|---|---|
| Shortcut on a control | `.keyboardShortcut("n", modifiers: .command)`; `.keyboardShortcut(.defaultAction / .cancelAction)` | `UIKeyCommand(input:modifierFlags:action:)` |
| Menu bar entries (iPadOS 26) | `.commands { CommandGroup(after: .newItem) { Button("New Note") { } .keyboardShortcut("n") } }`, `CommandMenu("View") { }`, `TextEditingCommands()` | `UIMenuBuilder` in `buildMenu(with:)` |
| Per-selection enablement | `@FocusedValue`, `.focusedSceneValue(\.note, note)` | responder chain `canPerformAction` |
| Raw key presses | `.onKeyPress(.escape) { .handled }`, `.onKeyPress(phases:action:)` (iOS 17) | `pressesBegan` |
| Focus rings, arrow-key navigation | `.focusable()`, `.focusable(interactions: .activate)`, `@FocusState` (iOS 17) | `UIFocusSystem`, `canBecomeFocused` |
| Pointer hover | `.hoverEffect(.highlight / .lift)` (iPadOS 13.4; `isEnabled:` form iOS 17), `.onHover { }` | `UIPointerInteraction` + `UIPointerStyle` |
| Right click | `.contextMenu` | `UIContextMenuInteraction` |
| Drag and drop | `.draggable(_:)`, `.dropDestination(for:action:isTargeted:)` | `UIDragInteraction`, `UIDropInteraction` |

- Add shortcuts for the common actions (new, find, close, navigate between tabs). Hold-Command overlay lists the menu items you registered, so keep names short and grouped. Menu bar items only work with a hardware keyboard; every command must also be reachable in the UI.
- Do not reuse system shortcuts (Command-H, Command-Q, Command-Tab, Command-Space). Return/Escape map to `.defaultAction`/`.cancelAction` in dialogs.
- Pointer is a precision upgrade, not a different UI: keep 44 pt touch targets, add `.hoverEffect` to custom tappable views; standard buttons, tab bars and bar items have it already. `.pointerStyle` is macOS only.
- Apple Pencil: `UIPencilInteraction` (squeeze/double tap) and `PencilKit` `PKCanvasView` are UIKit/PencilKit APIs; SwiftUI has `.onPencilDoubleTap` and `.onPencilSqueeze` (iOS 17.5).

## Pitfalls

- Custom back buttons (`navigationBarBackButtonHidden(true)` plus your own button) break the swipe-from-edge back gesture. Keep the system button; if you must hide it, restore the gesture with a `UINavigationController` extension or use a toolbar item next to a system back.
- `UIScreen.main.bounds`, `UIDevice.current.userInterfaceIdiom` and hard-coded widths for layout: break in Split View, Slide Over and window resizing. Use size classes, `ViewThatFits`, `containerRelativeFrame`.
- `.font(.system(size: 17))` or fixed `.frame(height:)` around text: no Dynamic Type. Use text styles, `@ScaledMetric` or `.font(.custom(_:size:relativeTo:))`.
- `.navigationBarHidden(true)` or `.toolbarVisibility(.hidden, for: .navigationBar)` on root screens: loses the title, back and actions; hide only for immersive content and give a visible exit.
- `.ignoresSafeArea()` on content: text and controls collide with the Dynamic Island, home indicator and corners. Use it only for backgrounds, media and maps.
- Placing `navigationDestination(for:)` inside lazy rows or after a conditional: it may not register; put it once on the stack's content view.
- `interactiveDismissDisabled(true)` unconditionally, or alerts with 4+ buttons: use the dirty-state form and `confirmationDialog`.
- Hard-coded `Color.white`/`Color.black` backgrounds, or colors without Dark Mode: use `Color(.systemBackground)` and semantic styles.
- Custom glass over glass, or glass bars behind the system bars: let the system draw them.
- Relying only on a haptic, a color change or a swipe: add text, shape or an accessibility action.
