# SwiftUI app structure for iPhone and iPad: skeletons and scenes

Purpose: compact app skeletons per archetype and the app-level pieces (settings, state restoration, multiple windows, launch screen, icon, widgets) for universal iOS and iPadOS apps on the current SDK (iOS 26, Liquid Glass), with availability notes for iOS 17/18 targets. SwiftUI first, UIKit only where SwiftUI has no equivalent. Availability numbers were checked against Apple's documentation JSON (December 2026); all names in this file were confirmed. There is no iOS SDK in the authoring environment, so snippets are unbuilt: keep them small and type-check in Xcode.

Read when: starting a new iPhone/iPad app, choosing the navigation container, adding a document, settings, multi-window or widget target. For toolbars, sheets, lists, search, controls, glass, accessibility and keyboard APIs see `swiftui-api-map.md`.

Read only the skeleton for your archetype:

| Archetype | Section |
|---|---|
| Several top-level areas (Music, Photos, Health style) | [Tab-based app](#tab-based-app) |
| Drill-down hierarchy on iPhone, columns on iPad | [List-detail hierarchy](#list-detail-hierarchy) and [iPad form](#ipad-form-navigationsplitview) |
| Documents the user creates and saves | [Document-based app](#document-based-app) |
| One task, one screen (timer, converter, scanner) | [Utility / single-screen app](#utility--single-screen-app) |
| Preferences | [Settings](#settings) |
| Resume where the user left off | [Scene restoration](#scene-restoration) |
| Second window on iPad | [Multiple windows](#multiple-windows-ipad) |
| Widgets, Live Activities, Control Center controls | [Widgets and Live Activities](#widgets-and-live-activities) |

## Contents

- [Availability cheat sheet](#availability-cheat-sheet)
- [App skeletons](#app-skeletons)
  - [Tab-based app](#tab-based-app)
  - [List-detail hierarchy](#list-detail-hierarchy)
  - [iPad form: NavigationSplitView](#ipad-form-navigationsplitview)
  - [Document-based app](#document-based-app)
  - [Utility / single-screen app](#utility--single-screen-app)
- [App-level pieces](#app-level-pieces)
  - [Settings](#settings)
  - [Scene restoration](#scene-restoration)
  - [Multiple windows (iPad)](#multiple-windows-ipad)
  - [Launch screen](#launch-screen)
  - [App icon](#app-icon)
  - [Widgets and Live Activities](#widgets-and-live-activities)
- [Avoid](#avoid)

## Availability cheat sheet

| iOS | APIs you can rely on |
|---|---|
| 16 | `NavigationStack`, `NavigationSplitView`, `NavigationPath`, `navigationDestination(for:)`, `openWindow`, `supportsMultipleWindows`, `presentationDetents`, `ShareLink`, `Layout`/`AnyLayout`, `ViewThatFits`, `Grid`, `searchScopes` (16.4), `presentationCompactAdaptation` (16.4) |
| 17 | `@Observable`, `inspector`, `NavigationSplitView(preferredCompactColumn:)`, `ContentUnavailableView`, `sensoryFeedback`, `symbolEffect`, `scrollTargetBehavior`, `searchable(... tokens:)`, `defaultFocus`, `hoverEffect(_:isEnabled:)`, `onKeyPress`, `dismissWindow` |
| 18 | `Tab` (in `TabView`), `TabSection`, `.tabViewStyle(.sidebarAdaptable)`, `.tabViewStyle(.tabBarOnly)`, `tabViewCustomization`, `Tab(role: .search)`, `DocumentGroupLaunchScene`, `NewDocumentButton`, `navigationTransition(.zoom)`, `presentationSizing`, `toolbarVisibility`, `searchFocused` |
| 26 | `.tabBarMinimizeBehavior`, `.tabViewBottomAccessory`, `ToolbarSpacer`, `.sharedBackgroundVisibility`, `.searchToolbarBehavior`, `navigationSubtitle`, `.glassEffect`, `GlassEffectContainer`, `.buttonStyle(.glass / .glassProminent)`, `.scrollEdgeEffectStyle`, `.backgroundExtensionEffect()`; UIKit `UITabBarController.MinimizeBehavior` |
| 26.1 | `.tabViewBottomAccessory(isEnabled:content:)` |

Building with the iOS 26 SDK gives standard tab bars, navigation bars, toolbars, sheets, menus and controls the Liquid Glass look automatically. Rebuild and look at it before adding any custom glass. Gate iOS 26 modifiers with `if #available(iOS 26, *)` in a small helper, never scatter it across screens:

```swift
extension View {
    @ViewBuilder func minimizeTabBarOnScroll() -> some View {
        if #available(iOS 26, *) { tabBarMinimizeBehavior(.onScrollDown) } else { self }
    }
}
```

## App skeletons
<!-- HIG: tab-bars, sidebars, navigation-and-search, split-views, file-management, designing-for-ios, designing-for-ipados -->

### Tab-based app

Use for 2 to 5 peer top-level areas. On iPhone the tab bar shows at most 5 items (more are folded into a "More" tab in UIKit; avoid by design). Every tab keeps its own `NavigationStack` and its own state.

```swift
@main struct MediaApp: App {
    @State private var store = Store()
    var body: some Scene {
        WindowGroup { RootView().environment(store) }
    }
}

enum AppTab: Hashable { case library, playlists, settings, search }

struct RootView: View {
    @State private var tab: AppTab = .library
    var body: some View {
        TabView(selection: $tab) {                       // Tab needs iOS 18
            Tab("Library", systemImage: "square.stack", value: AppTab.library) {
                NavigationStack { LibraryView() }
            }
            Tab("Playlists", systemImage: "music.note.list", value: AppTab.playlists) {
                NavigationStack { PlaylistsView() }
            }
            Tab("Settings", systemImage: "gearshape", value: AppTab.settings) {
                NavigationStack { SettingsView() }
            }
            Tab(value: AppTab.search, role: .search) {   // trailing, separate search button
                NavigationStack { SearchView() }         // SearchView applies .searchable
            }
        }
        .tabViewStyle(.sidebarAdaptable)                 // iPad: top tab bar that converts to a sidebar
        .tabBarMinimizeBehavior(.onScrollDown)           // iOS 26: bar collapses while scrolling
    }
}
```

- `Tab(role: .search)` gets the system title, magnifying glass and trailing placement. Put the `.searchable` inside that tab's content (the field appears when the tab is selected, with the search landing page as content). It needs iOS 18; on iOS 17 fall back to `.searchable` on a regular tab.
- `.sidebarAdaptable`: on iPad the app opens with a top tab bar plus a button that converts it to a sidebar (and back); on iPhone it stays a bottom tab bar. Add `TabSection("Playlists") { Tab(...) ... }` to group extra items that show only in the sidebar. Customize the sidebar with `.tabViewSidebarHeader { }` and `.tabViewSidebarBottomBar { }` (iOS 18).
- Use `.tabViewStyle(.tabBarOnly)` (iOS 18) when the iPad tab bar must never turn into a sidebar. To show a sidebar that is not convertible to a tab bar, use `NavigationSplitView` instead of `TabView`.
- Let people choose their own tabs with `.tabViewCustomization($customization)` plus `.customizationID("id")` on each `Tab` (iOS 18). Keep the default set at 5 or fewer so compact and regular layouts match; persist the customization with `@AppStorage`/`@SceneStorage` using `TabViewCustomization` (Codable-style, verify storage form).
- Bottom accessory (Music mini player): `.tabViewBottomAccessory { MiniPlayer() }` (iOS 26; `isEnabled:` variant 26.1). The accessory sits above the bar and moves inline when the bar minimizes; read `@Environment(\.tabViewBottomAccessoryPlacement)` (iOS 26) to draw a compact variant.
- Badges: `Tab("Inbox", systemImage: "tray") { ... }.badge(unread)`. Tab labels are nouns, one word, with a filled-capable SF Symbol (see `apple-hig-core`).
- Selecting the active tab again should pop to root or scroll to top: bind a `NavigationPath` per tab and reset it when `tab` is set to the already selected value.
- Never hide the tab bar on pushed screens as a habit; hide it only for immersive content with `.toolbarVisibility(.hidden, for: .tabBar)` (iOS 18).
- UIKit: `UITabBarController` with `UITab` (iOS 18), `UITabGroup`, `.mode = .tabSidebar`, `tabBarMinimizeBehavior` (`UITabBarController.MinimizeBehavior`, iOS 26).

### List-detail hierarchy

One column on iPhone (push screens), the same code is the compact adaptation of the iPad form below. Data-driven `NavigationStack` with a typed path keeps deep links, restoration and "pop to root" easy.

```swift
struct InboxView: View {
    @State private var path = NavigationPath()          // or [Message.ID] for a single type
    @State private var query = ""
    var body: some View {
        NavigationStack(path: $path) {
            List(store.messages) { m in
                NavigationLink(value: m) { MessageRow(message: m) }
            }
            .listStyle(.plain)                           // .insetGrouped for settings-like data
            .navigationTitle("Inbox")                    // large title by default on a root screen
            .navigationDestination(for: Message.self) { m in
                MessageView(message: m)
                    .navigationBarTitleDisplayMode(.inline)   // detail screens: inline title
            }
            .searchable(text: $query)
            .refreshable { await store.reload() }
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Compose", systemImage: "square.and.pencil") { compose() }
                }
            }
        }
    }
}
```

- Large title on the root list, `.inline` on pushed screens; the title collapses on scroll only when the screen has a scroll view as primary content.
- `navigationDestination(for:)` goes on a view inside the stack (not on the stack itself, not inside lazy rows). Keep one destination per type, registered once.
- Use the system back button: it supplies the swipe-from-edge back gesture. Customizing it with `navigationBarBackButtonHidden` loses the gesture unless you restore it (see pitfalls in `swiftui-api-map.md`).
- Programmatic navigation: `path.append(value)`; pop to root: `path.removeLast(path.count)`. Hand the path to deep links with `.onOpenURL`.
- iOS 18 zoom transition from a thumbnail to its detail: `.matchedTransitionSource(id:in:)` on the source and `.navigationTransition(.zoom(sourceID:in:))` on the destination.
- Empty states: `ContentUnavailableView("No Messages", systemImage: "tray")` (iOS 17), `.search` variant for no results.
- UIKit: `UINavigationController` with `UINavigationItem.largeTitleDisplayMode`, `UITableView`/`UICollectionView` list layout (`UICollectionLayoutListConfiguration`).

### iPad form: NavigationSplitView

On iPad (and large iPhones in landscape) the same app shows two or three columns. `NavigationSplitView` collapses to a stack on compact width automatically.

```swift
struct MailRoot: View {
    @State private var mailbox: Mailbox.ID?
    @State private var message: Message.ID?
    @State private var visibility = NavigationSplitViewVisibility.all
    @State private var compactColumn = NavigationSplitViewColumn.sidebar   // iPhone starts here

    var body: some View {
        NavigationSplitView(columnVisibility: $visibility,
                            preferredCompactColumn: $compactColumn) {     // iOS 17
            List(store.mailboxes, selection: $mailbox) { Label($0.name, systemImage: $0.symbol) }
                .navigationTitle("Mailboxes")
        } content: {
            MessageList(mailbox: mailbox, selection: $message)
                .navigationSplitViewColumnWidth(min: 300, ideal: 340, max: 420)
        } detail: {
            if let message { MessageView(id: message) }
            else { ContentUnavailableView("Select a Message", systemImage: "envelope") }
        }
        .navigationSplitViewStyle(.balanced)             // or .prominentDetail
    }
}
```

- Two columns: drop `content:`. Selection-driven lists in the sidebar (`List(selection:)`) push on iPhone when the selection changes; keep `selection` optional.
- Detail always needs a placeholder for "nothing selected" on iPad.
- Choose a sidebar (`NavigationSplitView`) when the hierarchy is deep (folders, accounts, collections). Choose tabs when the sections are peers. Apps that need both: `TabView(.sidebarAdaptable)` at the top, `NavigationSplitView` inside a tab.
- Supplementary inspector: `.inspector(isPresented:) { }` with `.inspectorColumnWidth(min:ideal:max:)` (iOS 17); on iPhone it presents as a sheet.
- Column width is advisory; do not hard-code points around device models. Switch layout by size class, not by `UIDevice.current.userInterfaceIdiom`.
- UIKit: `UISplitViewController(style: .doubleColumn / .tripleColumn)`, `preferredDisplayMode`, `show(.secondary)`.

### Document-based app

```swift
import UniformTypeIdentifiers
extension UTType { static let sketch = UTType(exportedAs: "com.example.sketch") }  // declare in Info.plist

struct SketchDoc: FileDocument {
    static var readableContentTypes: [UTType] { [.sketch] }
    var model = Sketch()
    init() {}
    init(configuration: ReadConfiguration) throws {
        guard let data = configuration.file.regularFileContents else { throw CocoaError(.fileReadCorruptFile) }
        model = try JSONDecoder().decode(Sketch.self, from: data)
    }
    func fileWrapper(configuration: WriteConfiguration) throws -> FileWrapper {
        FileWrapper(regularFileWithContents: try JSONEncoder().encode(model))
    }
}

@main struct SketchApp: App {
    var body: some Scene {
        DocumentGroupLaunchScene("Sketches") {            // iOS 18: branded document launcher
            NewDocumentButton("New Sketch")
        } background: {
            LinearGradient(colors: [.indigo, .purple], startPoint: .top, endPoint: .bottom)
        }
        DocumentGroup(newDocument: SketchDoc()) { file in
            SketchEditor(doc: file.$document)             // editor shows a nav bar with title menu
        }
    }
}
```

- `DocumentGroup` gives the system document browser (Recents, Shared, Browse), the title menu (rename, duplicate, move, export), autosave and iCloud Drive for free. On iOS 18+ `DocumentGroupLaunchScene` replaces the plain browser with the launcher: app name in a title card, up to the primary and secondary `NewDocumentButton`, optional background and accessory images (`overlayAccessoryView:`). It is iOS/iPadOS only: wrap in `#if os(iOS)` in multiplatform targets.
- Use `FileDocument` for small value-type documents and `ReferenceFileDocument` for class-based models with undo; use SwiftData `DocumentGroup(editing:contentType:)` (iOS 17) for database-backed documents.
- Declare `UTExportedTypeDeclarations` and `CFBundleDocumentTypes` in Info.plist; set `UISupportsDocumentBrowser` to YES only for the UIKit path (verify, SwiftUI `DocumentGroup` handles it).
- The editor's navigation bar already shows the document title; do not add your own title. Add editor controls with `.toolbar` (`.topBarTrailing`) and undo/redo through `@Environment(\.undoManager)`.
- Do not build a custom file list for documents the user owns; open them in place and keep Files access working (see `apple-hig-core` for iCloud).
- UIKit: `UIDocumentBrowserViewController`, `UIDocument`, `UIDocumentViewController` (iOS 17).

### Utility / single-screen app

One main view, controls inside it, no tab bar and no navigation stack until you need one. Typical: converter, timer, scanner, calculator.

```swift
@main struct ConverterApp: App {
    var body: some Scene { WindowGroup { ConverterView() } }
}

struct ConverterView: View {
    @State private var amount = ""
    @State private var showSettings = false
    @FocusState private var focused: Bool

    var body: some View {
        NavigationStack {
            Form {                                         // grouped rows scale to any width
                Section("Amount") {
                    TextField("Value", text: $amount)
                        .keyboardType(.decimalPad).focused($focused)
                }
                Section("Result") { ResultRow(amount: amount) }
            }
            .navigationTitle("Converter")
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Settings", systemImage: "gearshape") { showSettings = true }
                }
                ToolbarItem(placement: .keyboard) { Button("Done") { focused = false } }
            }
            .sheet(isPresented: $showSettings) { SettingsSheet() }
            .scrollDismissesKeyboard(.interactively)
        }
    }
}
```

- Keep the nav bar even for one screen: it hosts the title, settings entry and share/export actions. Skip it only for full-bleed experiences (camera, game) and then provide your own safe-area-aware controls.
- On iPad the content must not stretch to 1000+ pt: cap reading width with `.frame(maxWidth: 640)` inside a centered container, or use `Form`/`List` which already insets on regular width.
- Allow rotation and iPad multitasking resizing; do not lock orientation unless the content demands it (camera, game, instrument). Launch in the current device orientation.
- Primary action in a bottom-aligned button: `.safeAreaInset(edge: .bottom) { Button(...).buttonStyle(.borderedProminent).controlSize(.large).padding() }`.

## App-level pieces
<!-- HIG: settings, launching, app-icons, multitasking, windows, widgets, live-activities, the-menu-bar -->

### Settings

iOS has no Settings scene (that is macOS). Choose where preferences live:

| Where | Use for | How |
|---|---|---|
| Inside the app, in a sheet | A few options for a single-screen or document app | Gear button (`.topBarTrailing`) presents `NavigationStack { Form { ... } }` in a `.sheet`; "Done" in `.confirmationAction` |
| Inside the app, as a tab or sidebar item | Account-centric apps with many settings | A `Tab("Settings", systemImage: "gearshape")` or last sidebar row, content `Form` |
| Settings.bundle (the system Settings app) | Rarely changed, advanced or admin options; things users expect next to other app permissions | Add a Settings bundle with `Root.plist`; read with `@AppStorage`/`UserDefaults`; open with `UIApplication.openSettingsURLString` |

- Put things people change while using the app (units, sort order, theme) inside the app. Put permissions in the system Settings (the system owns them); link there with a button when access is denied: `Button("Open Settings") { openURL(URL(string: UIApplication.openSettingsURLString)!) }` using `@Environment(\.openURL)`.
- A `Form` in a sheet: `Form` is `.grouped` on iOS by default; add `.formStyle(.grouped)` explicitly only when sharing code with macOS.
- Persist with `@AppStorage("key")` (UserDefaults) for simple values; sync small preferences with `NSUbiquitousKeyValueStore` only when the user expects cross-device (see `apple-hig-core`).
- Row types: `Toggle` (switch, only in a list row), `Picker` (`.menu` or `.navigationLink`), `Stepper`, `LabeledContent`, `NavigationLink` for subpages. Destructive account actions at the bottom in a separate `Section` with a `Button(role: .destructive)`.
- iPad menu bar (iPadOS 26): the app-name menu "Settings" item is reserved for the app's page in system Settings; link in-app preferences with a separate item beneath it via `CommandGroup(after: .appSettings)` (verify placement name on iOS).

### Scene restoration

Restore the user's place after the system evicts the scene.

```swift
struct RootView: View {
    @SceneStorage("selectedTab") private var tab = AppTab.library.rawValue   // String/Int/Bool/Double/URL/Data/RawRepresentable
    @SceneStorage("draft.text") private var draft = ""
    @SceneStorage("nav.path") private var pathData: Data?                    // encode NavigationPath.CodableRepresentation
    ...
}
```

- `@SceneStorage` is per scene (each iPad window restores its own); `@AppStorage` is global. Store identifiers, not models.
- Persist: selected tab, selected sidebar item, navigation path, scroll anchor id, unsent drafts, search text if it was active. Do not persist transient sheets that start side-effecting work.
- Observe `@Environment(\.scenePhase)`; save drafts on `.inactive`/`.background`, not on `.active`.
- Handoff and deep links: `.onOpenURL { url in ... }`, `.onContinueUserActivity("com.example.viewItem") { ... }`, `.userActivity(...)` to publish state for Handoff and Spotlight.

### Multiple windows (iPad)

iPadOS 26 apps run full screen or in resizable windows (user's Multitasking setting); the system remembers size and placement. SwiftUI apps get multiple windows by default from `WindowGroup`.

```swift
@main struct NotesApp: App {
    var body: some Scene {
        WindowGroup { RootView() }
        WindowGroup("Note", id: "note", for: Note.ID.self) { $id in   // a window per note
            if let id { NoteEditor(id: id) }
        }
    }
}

struct NoteRow: View {
    @Environment(\.openWindow) private var openWindow
    @Environment(\.supportsMultipleWindows) private var multiWindow
    let note: Note
    var body: some View {
        Text(note.title)
            .contextMenu {
                if multiWindow { Button("Open in New Window", systemImage: "macwindow.on.rectangle") { openWindow(id: "note", value: note.id) } }
            }
    }
}
```

- `openWindow(id:value:)`, `dismissWindow(id:)` (iOS 17); `supportsMultipleWindows` is false on iPhone, so branch on it. Set `UIApplicationSupportsMultipleScenes` to YES in the Info.plist `UIApplicationSceneManifest` (Xcode "Supports multiple windows" checkbox).
- Offer a gesture to open content in a new window (pinch-out on an item, drag an item to the screen edge) with `UICollectionViewDelegate.collectionView(_:sceneActivationConfigurationForItemAt:point:)` in UIKit lists; in SwiftUI use the context menu and `userActivity`.
- Windowed mode puts window controls at the leading edge of the top bar: do not pin buttons to the extreme leading corner; use `.topBarLeading` items, which the system shifts.
- `.handlesExternalEvents(preferring:allowing:)` (iOS 14) routes a URL or activity to an existing window instead of spawning a new one; use only when you must reuse a specific scene.
- Window size: iPad windows are freely resizable down to a small width; design for compact, regular and Slide Over/Split View widths (`horizontalSizeClass`), never for a device model. Do not request full screen unless the experience needs it (`UIRequiresFullScreen` opts out of multitasking and is discouraged).

### Launch screen

- Use the Info.plist `UILaunchScreen` dictionary (no storyboard): `UIColorName` (a named color in the asset catalog, so it adapts to Dark Mode), optional `UIImageName` (a logo, not a splash), `UINavigationBar`/`UITabBar` keys to mimic bars. Leave it nearly empty: it should look like the first screen's chrome with no content, so launch feels instant.
- No logo animations, ads, "Loading…" text or text of any kind (it cannot be localized). Do not fake an onboarding in it.
- Restore the previous state on first frame; show skeleton/placeholder content while loading, not a spinner screen (see `apple-hig-core` loading rules).
- Storyboard launch screens (`UILaunchStoryboardName`) still work but are legacy; one launch screen serves iPhone and iPad.

### App icon

- Author the icon in Icon Composer (Xcode 26): one layered file `AppIcon.icon` with foreground, middle and background layers and the Liquid Glass specular effects, added to the target's General > App Icons and Launch Screen field. The system generates light, dark, clear and tinted variants.
- Fallback for older toolchains: an asset catalog `AppIcon` set with a single 1024 x 1024 px opaque PNG (no alpha, no rounded corners; the system masks it) plus optional dark and tinted 1024 px variants (`Appearances` > Dark / Any / Tinted).
- Alternate icons: add them to Icon Composer or the catalog, enable "Include all app icon assets", switch with `UIApplication.shared.setAlternateIconName(_:)`.
- Icon details live in `apple-hig-core` and the icons reference; this file only covers wiring.

### Widgets and Live Activities

Both are separate extension targets (File > New > Target) sharing models with the app through an App Group (`UserDefaults(suiteName:)`, shared SwiftData/Core Data store, shared file container). Never put networking-heavy or interactive-app logic in them.

- **Widgets (WidgetKit).** A `Widget` with a configuration (`StaticConfiguration` with a `TimelineProvider`, or `AppIntentConfiguration` with an `AppIntentTimelineProvider` for user-configurable widgets), a `WidgetBundle` as `@main` when you ship several, and supported families via `.supportedFamilies([.systemSmall, .systemMedium, .accessoryCircular, ...])` (home, Lock Screen accessory families). Interactive controls inside a widget are `Button(intent:)`/`Toggle(isOn:intent:)` backed by `AppIntent`s. Control Center and Lock Screen controls use `ControlWidget` (iOS 18, verify). Widgets are glanceable: no scrolling, minimal tap targets, deep link with `.widgetURL` or `Link`.
- **Live Activities (ActivityKit).** Define an `ActivityAttributes` type with a nested `ContentState`, start with `Activity.request(attributes:content:pushType:)`, update with `activity.update(_:)` or push updates, end with `activity.end(_:dismissalPolicy:)`. The UI is an `ActivityConfiguration(for:)` (iOS 16.1) in the widget bundle with a Lock Screen/banner view plus a `DynamicIsland` closure (expanded, compact leading/trailing, minimal) on supported iPhones. Add `NSSupportsLiveActivities` = YES to the app's Info.plist. Use for an event with a clear start and end (delivery, game, timer), not as a notification replacement. iPad shows no Dynamic Island; the Lock Screen presentation must stand on its own.
- Test with the widget extension scheme and Xcode previews (`#Preview(as: .systemSmall) { MyWidget() } timeline: { ... }`).

## Avoid

- Building a tab bar with more than 5 items, or using tabs for actions rather than sections.
- Nesting a `NavigationStack` inside another `NavigationStack`, or sharing one stack across tabs.
- A hamburger/drawer menu on iPhone instead of a tab bar; a custom sidebar built from `HStack` on iPad instead of `NavigationSplitView` or `.sidebarAdaptable`.
- Locking to portrait on iPad, or detecting iPad by `userInterfaceIdiom` to switch layouts.
- A launch screen with branding, text or animation; an onboarding splash that blocks the first screen.
- A Settings.bundle for options people change often; in-app settings for permissions the system already manages.
- Treating an `@State` array of models as restoration; store identifiers in `@SceneStorage`.
- Using widgets or Live Activities as a launcher for the app instead of showing glanceable information.
