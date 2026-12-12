# SwiftUI app structure for macOS: skeletons and windows

Purpose: compact, SDK-checked app skeletons per archetype and window handling for Mac apps on the current SDK (macOS 26 Tahoe, Liquid Glass), with availability notes for macOS 14/15 targets. SwiftUI first, AppKit where SwiftUI has no equivalent. Availability numbers were checked against Apple's documentation JSON (December 2026); anything marked "(verify)" could not be confirmed.

Read when: starting a new Mac app or scene, choosing a scene type, or sizing, restoring or customizing windows. For Commands, toolbars, controls, materials, colors and accessibility APIs see `swiftui-api-map.md`.

Read only the skeleton for your archetype:

| Archetype | Section |
|---|---|
| Library / viewer (sidebar + content + detail) | [Library/viewer app](#libraryviewer-app) |
| Document-based | [Document-based app](#document-based-app) |
| Menu bar utility (and Open at Login) | [Menu bar utility](#menu-bar-utility) |
| Settings scene (any app) | [Settings scene](#settings-scene) |
| Editor / pro tool | no separate skeleton: start from the library/viewer or document-based one, add an `.inspector`, `UtilityWindow` palettes (see Scenes) and `ToolbarCommands()` |

## Contents

- [Availability cheat sheet](#availability-cheat-sheet)
- [App skeletons](#app-skeletons)
  - [Library/viewer app](#libraryviewer-app)
  - [Document-based app](#document-based-app)
  - [Menu bar utility](#menu-bar-utility)
  - [Settings scene](#settings-scene)
- [Windows](#windows)
  - [Scenes: which window type](#scenes-which-window-type)

## Availability cheat sheet

| macOS | APIs you can rely on |
|---|---|
| 13 | `NavigationSplitView`, `Window`, `MenuBarExtra` + `.menuBarExtraStyle`, `.windowResizability`, `.defaultSize`, `openWindow`, `Table` sorting, `.contextMenu(forSelectionType:)`, `.dropDestination`, `.navigationSubtitle`, `.toolbarRole`, `.formStyle(.grouped)`, `LabeledContent`, `SMAppService` |
| 14 | `.inspector`, `SettingsLink`, `openSettings`, `HelpLink`, `TableColumnCustomization`, `.onKeyPress`, `.focusable(interactions:)`, `.symbolEffect`, `InspectorCommands`, `dismissWindow`, `.dialogSuppressionToggle`, `.containerBackground`, `.toolbar(removing:)` |
| 15 | `UtilityWindow`, `Tab` (in `TabView`), `.pointerStyle`, `.presentationSizing`, `.windowLevel`, `.defaultWindowPlacement`, `.windowIdealSize`, `.restorationBehavior`, `.defaultLaunchBehavior`, `.windowMinimizeBehavior`, `.windowResizeBehavior`, `.windowFullScreenBehavior`, `.windowBackgroundDragBehavior`, `.toolbarBackgroundVisibility`, `.toolbarVisibility`, `.containerBackground(_, for: .window)` |
| 26 | `.glassEffect`, `Glass`, `GlassEffectContainer`, `.glassEffectID`, `.glassEffectUnion`, `.buttonStyle(.glass / .glassProminent)`, `ToolbarSpacer`, `.sharedBackgroundVisibility`, `.backgroundExtensionEffect()`, `.scrollEdgeEffectStyle`, `.searchToolbarBehavior`, `.buttonSizing`, `SliderTick` / `Slider(... ticks:)`; AppKit `NSGlassEffectView`, `NSGlassEffectContainerView`, `NSBackgroundExtensionView`, `NSButton.BezelStyle.glass`; `NSScrollEdgeEffectStyle` (26.1) |

Gate Tahoe-only modifiers with a tiny helper instead of scattering `#available`:

```swift
extension View {
    @ViewBuilder func glassIfAvailable(in shape: some Shape = .capsule) -> some View {
        if #available(macOS 26, *) { glassEffect(.regular, in: shape) }
        else { background(.regularMaterial, in: shape) }
    }
}
```

Building with the macOS 26 SDK gives standard controls, toolbars, sidebars, sheets and menus the Liquid Glass look
automatically, even if you never call a glass API. Rebuild and test before adding any custom glass.

## App skeletons
<!-- HIG: windows, sidebars, split-views, toolbars, search-fields, settings, the-menu-bar, file-management -->

### Library/viewer app

Sidebar + content + detail, toolbar, search, inspector.

```swift
@main struct LibraryApp: App {
    @State private var store = Store()
    var body: some Scene {
        WindowGroup { LibraryView().environment(store) }   // multiple windows; File > New Window free
        .defaultSize(width: 1100, height: 700)
        .commands {
            SidebarCommands()                           // View > Show/Hide Sidebar (Control-Command-S)
            ToolbarCommands()                           // View > Show/Hide Toolbar, Customize Toolbar
            InspectorCommands()                         // macOS 14: View > Show/Hide Inspector
            LibraryCommands()                           // see swiftui-api-map.md, Commands
        }
        Settings { SettingsView() }                     // App menu > Settings… (Command-,)
    }
}

struct LibraryView: View {
    @Environment(Store.self) private var store
    @State private var folder: Folder.ID?
    @State private var selection = Set<Item.ID>()
    @State private var query = ""
    @State private var showInspector = true
    @State private var columns = NavigationSplitViewVisibility.all

    var body: some View {
        NavigationSplitView(columnVisibility: $columns) {
            List(store.folders, selection: $folder) { f in
                Label(f.name, systemImage: f.symbol).badge(f.count)
            }
            .navigationSplitViewColumnWidth(min: 180, ideal: 220, max: 320)
        } content: {
            ItemTable(folder: folder, query: query, selection: $selection)  // Table: see swiftui-api-map.md, Controls
                .navigationSplitViewColumnWidth(min: 300, ideal: 420)
        } detail: {
            ItemDetail(ids: selection)
        }
        .navigationTitle(store.folder(folder)?.name ?? "Library")
        .navigationSubtitle("\(store.count(folder)) items")
        .searchable(text: $query, placement: .toolbar, prompt: "Search")
        .inspector(isPresented: $showInspector) {
            InspectorView(ids: selection).inspectorColumnWidth(min: 220, ideal: 260, max: 360)
        }
        .toolbar {
            ToolbarItem { Button("New Item", systemImage: "plus") { store.add() } }
            ToolbarItem { Button("Inspector", systemImage: "sidebar.trailing") { showInspector.toggle() } }
        }
    }
}
```

- Sidebar rows: `Label` with SF Symbol; the system sizes rows by the user's sidebar-icon-size setting
  (small/medium/large): don't hard-code row height or font.
- `NavigationSplitView` automatically gives the sidebar the macOS 26 floating-glass treatment and the toggle button.
  Two columns: drop `content:`. Use `HSplitView`/`VSplitView` only for non-navigation resizable panes (editor + console).
- An inspector sits on the trailing side and is toggled from the toolbar and View menu; keep it out of `detail`.
- Everything above works on macOS 14+ (macOS 13: replace `.inspector` with a third column). Persist selection and
  inspector visibility with `@SceneStorage` (it stores only String/Int/Bool/Double/URL/Data/RawRepresentable).

### Document-based app

```swift
import UniformTypeIdentifiers
extension UTType { static let sketch = UTType(exportedAs: "com.example.sketch") } // also declare in Info.plist

struct SketchDoc: FileDocument {                       // value type; good for small docs
    static var readableContentTypes: [UTType] { [.sketch] }
    var model = Sketch()
    init() {}
    init(configuration: ReadConfiguration) throws {
        guard let data = configuration.file.regularFileContents else { throw CocoaError(.fileReadCorruptFile) }
        model = try JSONDecoder().decode(Sketch.self, from: data)
    }
    func fileWrapper(configuration: WriteConfiguration) throws -> FileWrapper { FileWrapper(regularFileWithContents: try JSONEncoder().encode(model)) }
}

@main struct SketchApp: App {
    var body: some Scene {
        DocumentGroup(newDocument: SketchDoc()) { file in
            SketchEditor(doc: file.$document)
                .navigationSubtitle(file.fileURL?.deletingLastPathComponent().lastPathComponent ?? "")
        }
        .commands { TextEditingCommands(); SketchCommands() }
        Settings { SettingsView() }
    }
}
```

- `DocumentGroup` gives for free: File > Open/Open Recent/Close/Save/Duplicate/Rename/Move To/Revert To, autosave +
  Versions, the edited dot, title-bar document menu, "Untitled" naming, window tabs. Don't rebuild these.
- `FileDocument` (value): every mutation through the binding marks the document dirty and triggers autosave.
- `ReferenceFileDocument` (class, `ObservableObject`): implement `snapshot(contentType:)` and
  `fileWrapper(snapshot:configuration:)`. Changes are detected **only through undo registration**: register every
  edit with `@Environment(\.undoManager)` or the document never autosaves.
- Export to other formats: `.fileExporter(isPresented:document:contentType:defaultFilename:onCompletion:)` behind a
  File > Export As… command (`CommandGroup(replacing: .importExport)`). Import: `.fileImporter(...)`.
- Viewer-only: `DocumentGroup(viewing: Doc.self) { … }`. `DocumentGroupLaunchScene` is not on macOS (standard Open
  panel instead). AppKit: subclass `NSDocument` (`autosavesInPlace` → `true`), `NSDocumentController`.

### Menu bar utility

```swift
@main struct UtilityApp: App {
    @AppStorage("showMenuBarExtra") private var showExtra = true
    @NSApplicationDelegateAdaptor(AppDelegate.self) private var appDelegate
    var body: some Scene {
        MenuBarExtra("Monitor", systemImage: "gauge.with.dots.needle.33percent", isInserted: $showExtra) { StatusMenu() }
            .menuBarExtraStyle(.menu)                   // default; .window for a popover-like panel
        Settings { SettingsView() }
    }
}

struct StatusMenu: View {
    @Environment(\.openSettings) private var openSettings   // macOS 14
    var body: some View {
        Text("Protected")                               // disabled status line
        Toggle("Pause Monitoring", isOn: .constant(false))
        Divider()
        Button("About Monitor") { NSApp.activate(); NSApp.orderFrontStandardAboutPanel(nil) }
        Button("Settings…") { NSApp.activate(); openSettings() }.keyboardShortcut(",")
        Button("Quit Monitor") { NSApp.terminate(nil) }.keyboardShortcut("q")
    }
}
```

- An agent app has no App menu, so its extra's menu carries the App menu's essentials: About, Settings… (⌘,) and Quit (⌘Q).
- No Dock icon / no app menu bar: set `LSUIElement` = `YES` ("Application is agent (UIElement)") in Info.plist.
  Runtime alternative: `NSApp.setActivationPolicy(.accessory)` (back to `.regular` while a window is open, if wanted).
- Agent apps are not frontmost when the user clicks your menu item: call `NSApp.activate()` (macOS 14;
  `activate(ignoringOtherApps: true)` earlier) before `openSettings()`/`openWindow` or the window opens behind.
  `SettingsLink` works inside `.menu` style but has the same activation issue.
- Prefer `.menu` (HIG: a menu, not a popover); `.window` only for content a menu can't express (sliders, charts),
  with an explicit root size. Icon: SF Symbol or template image (black + clear); the menu bar is 24 pt tall.
- `isInserted:` lets people hide the extra from Settings (HIG: the person decides). If an `LSUIElement` app's extra is
  hidden, relaunching from Finder must still reach Settings: implement
  `applicationShouldHandleReopen(_:hasVisibleWindows:)` in the delegate and open Settings there.
- Regular apps: also offer a Dock menu (`applicationDockMenu(_:)`). AppKit: `NSStatusBar.system.statusItem(withLength:
  NSStatusItem.variableLength)` + `NSMenu`, `button.image.isTemplate = true`.

Open at Login (ServiceManagement, macOS 13+):

```swift
import ServiceManagement
struct LoginItemToggle: View {
    @State private var enabled = SMAppService.mainApp.status == .enabled
    var body: some View {
        Toggle("Open at Login", isOn: $enabled)
            .onChange(of: enabled) { _, on in
                do { on ? try SMAppService.mainApp.register() : try SMAppService.mainApp.unregister() }
                catch { enabled = SMAppService.mainApp.status == .enabled }
            }
            .onAppear { enabled = SMAppService.mainApp.status == .enabled }  // user may change it in System Settings
        if SMAppService.mainApp.status == .requiresApproval {
            Button("Open Login Items Settings…") { SMAppService.openSystemSettingsLoginItems() }
        }
    }
}
```

Never register at first launch without asking; read `status` each time the pane appears instead of caching a bool.

### Settings scene

```swift
struct SettingsView: View {
    @AppStorage("settings.pane") private var pane = "general"   // restore last pane (HIG)
    var body: some View {
        TabView(selection: $pane) {
            Tab("General", systemImage: "gearshape", value: "general") { GeneralPane() }
            Tab("Accounts", systemImage: "at", value: "accounts") { AccountsPane() }
            Tab("Advanced", systemImage: "gearshape.2", value: "advanced") { AdvancedPane() }
        }
        .scenePadding()
        .frame(width: 520)                            // fixed width; height follows the pane
    }
}

struct GeneralPane: View {
    @AppStorage("refreshMinutes") private var refresh = 15
    @AppStorage("sound") private var sound = true
    @AppStorage("theme") private var theme = Theme.system
    var body: some View {
        Form {
            Section {
                Toggle("Play sounds", isOn: $sound)
                Picker("Appearance", selection: $theme) { ForEach(Theme.allCases) { Text($0.title).tag($0) } }
                LabeledContent("Version", value: "2.1 (214)")      // read-only row
            }
            Section("Updates") {
                Stepper("Check every \(refresh) min", value: $refresh, in: 5...120, step: 5)
                LoginItemToggle()
            }
        }
        .formStyle(.grouped)
    }
}
```

- `Settings` scene: adds App menu > Settings… with Command-comma, gives a non-customizable pane toolbar, titles the
  window after the selected pane, dims minimize/zoom (verify on your target). No Settings button in the main toolbar.
- macOS 14 and earlier: `Tab` isn't available; use `GeneralPane().tabItem { Label("General", systemImage: "gearshape") }.tag("general")`.
- One pane only: skip `TabView`; title the window "*AppName* Settings".
- `.formStyle(.grouped)` is the System Settings look (inset rounded sections, labels leading, controls trailing).
  Default `.columns` style is the classic centered right-aligned-label layout; either is fine, be consistent.
- Switches in grouped forms: `.toggleStyle(.switch).controlSize(.mini)` keeps row height uniform; use a regular
  switch only for a master setting.
- Apply settings immediately; no OK/Apply buttons. AppKit: `NSTabViewController` with `tabStyle = .toolbar`.

## Windows
<!-- HIG: windows, going-full-screen, layout, sheets, panels -->

```swift
WindowGroup { ContentView().frame(minWidth: 720, minHeight: 440) }   // min size lives on the root view
    .defaultSize(width: 1100, height: 700)            // first-launch size; later sizes are restored
    .windowResizability(.contentMinSize)              // honor min frame; .contentSize = exactly content; .automatic
    .windowToolbarStyle(.unified)
    .defaultWindowPlacement { content, context in     // macOS 15
        WindowPlacement(.center, size: content.sizeThatFits(.unspecified)) }

Window("About Library", id: "about") { AboutView() }
    .windowResizability(.contentSize)
    .windowStyle(.hiddenTitleBar)                    // About/splash only
    .restorationBehavior(.disabled)                  // macOS 15: don't reopen at launch
    .commandsRemoved()
```

- Restoration: SwiftUI restores open windows and `@SceneStorage` state; opt out per scene with
  `.restorationBehavior(.disabled)`. `.defaultLaunchBehavior(.presented / .suppressed)` (macOS 15) controls launch.
- Per-window chrome (macOS 15): `.windowMinimizeBehavior(.disabled)`, `.windowResizeBehavior(.disabled)`,
  `.windowFullScreenBehavior(.disabled)`, `.windowLevel(.floating)` (scene), `.windowBackgroundDragBehavior(.enabled)`.
- Window background: `.containerBackground(.thinMaterial, for: .window)` (macOS 15), not a ZStack color. Key/active: `@Environment(\.appearsActive)` dims custom selection/accents in inactive windows (older:
  `controlActiveState`); standard controls do it themselves.
- Full screen: system-provided (green button, View > Enter Full Screen, Control-Command-F). Never build a custom
  full-screen mode or a "window mode" menu. AppKit: `NSWindow.toggleFullScreen(_:)`, `collectionBehavior`.
- Sheets: `.sheet(item:)` with a sensible default size (`.frame(minWidth:idealWidth:)`, or
  `.presentationSizing(.form / .fitted)` on macOS 15). Sheets are window-modal; other app windows stay usable.
  For repeated input + observing results (find/replace), use a `UtilityWindow`/panel instead.
- Need `NSWindow` itself (tabbing mode, `isMovableByWindowBackground` pre-15, `titlebarSeparatorStyle`)? Grab it once:

```swift
struct WindowAccessor: NSViewRepresentable {
    var configure: (NSWindow) -> Void
    func makeNSView(context: Context) -> NSView {
        let v = NSView(); DispatchQueue.main.async { if let w = v.window { configure(w) } }; return v }
    func updateNSView(_ v: NSView, context: Context) {}
}   // .background(WindowAccessor { $0.tabbingMode = .preferred })
```

  Use `@NSApplicationDelegateAdaptor` only for app-level hooks SwiftUI lacks: Dock menu, reopen handling,
  `applicationShouldTerminateAfterLastWindowClosed` (return `true` only for single-window utilities), URL/Apple events.

**Avoid:** critical controls in a bottom bar (windows get dragged partly off-screen); fixed-size main windows;
opening new windows by default where a selection change would do; titling windows with the app name; content under
the camera housing (`NSPrefersDisplaySafeAreaCompatibilityMode`).


### Scenes: which window type

| Need | Scene | Notes |
|---|---|---|
| Main content, several instances | `WindowGroup { }` / `WindowGroup(for: Item.ID.self) { $id in }` | New Window in File; open a specific item with `openWindow(value: id)` |
| One unique auxiliary window (Activity, Log, About) | `Window("Activity", id: "activity") { }` | listed in Window menu; reopening focuses the existing one |
| Floating tool palette / inspector window | `UtilityWindow("Colors", id: "palette") { }` (macOS 15) | floats, hides when app inactive, auto View-menu toggle |
| Settings | `Settings { }` | see [Settings scene](#settings-scene) |
| Menu bar item | `MenuBarExtra` | see [Menu bar utility](#menu-bar-utility) |
| Documents | `DocumentGroup` | see [Document-based app](#document-based-app) |

Open with `@Environment(\.openWindow)`, close with `@Environment(\.dismissWindow)` (macOS 14) or `\.dismiss`.

**Avoid:** custom menus duplicating Edit/View items; shortcuts without a menu item; items that open windows without
a trailing "…" when more input is needed; hiding disabled items; a Window menu that lists panels.
