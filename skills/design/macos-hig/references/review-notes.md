# macOS review notes

The macOS-specific half of a UI review: severity examples per area, departures that are usually questions rather than findings, and recipes for gathering evidence from each kind of input. ui-review owns the process, the S1/S2/S3 definitions and the report format; this file supplies what changes on the Mac. Read it together with `review-checklist.md`.

## Contents
- [Severity examples by area](#severity-examples-by-area)
- [Usually questions, not findings](#usually-questions-not-findings)
- [Evidence: SwiftUI and AppKit code](#evidence-swiftui-and-appkit-code)
- [Evidence: screenshots](#evidence-screenshots)
- [Evidence: a running Mac app](#evidence-a-running-mac-app)
- [Evidence: Electron, Tauri and HTML mockups](#evidence-electron-tauri-and-html-mockups)
- [Evidence to ask for](#evidence-to-ask-for)

## Severity examples by area

| Area | S1 blocker | S2 major | S3 minor |
|---|---|---|---|
| Commands | Commands reachable only from toolbar or hover buttons. Standard shortcuts reassigned (⌘W deletes). No Quit or Settings in the App menu | Missing shortcuts for frequent commands. Context menu commands absent from the menu bar. No View or Window menu | Menu titles not in title case. Missing ellipsis. Items hidden instead of dimmed |
| Structure | Window can't be resized and content clips. Critical action only in a bottom bar that can end up off-screen. Custom chrome hides the traffic lights | iOS drill-down or bottom-tab navigation instead of a sidebar. Settings inside the main window. Window titled with the app name | Default window size leaves large empty areas. Sidebar doesn't collapse when narrow |
| Controls | Destructive button is the default (Return deletes). Icon-only controls with no tooltip or accessibility label | Switches for every setting. 8-option segmented control. Pull-down used to pick a value. OK/Apply buttons in Settings | Label without a colon. Inconsistent control sizes in one pane |
| Presentation | Modal loop with no way to cancel. A sheet that blocks every other app window | Alerts for routine information. Popover for a long task. Sheet for a tool people use repeatedly | Popover arrow pointing at the wrong control |
| Visuals | Content text under 10 pt. Body text contrast under 4.5:1. Unreadable in Dark Mode | Hard-coded colors that don't adapt. Custom font for UI chrome. Glass on content. Heavy card shadows. In-app Light/Dark toggle | Spacing drift. Symbol weight mismatched with text |
| States | Destructive action with neither undo nor confirmation. Failure with no error shown | No empty state. Blocking spinner for background work. Toasts as the only feedback | Spinner with a redundant label |
| Accessibility | No keyboard path to a feature. Focus trapped. Meaning carried only by color | Custom controls without focus rings. Large animations that ignore Reduce Motion | Tooltip that repeats the label |
| Menu bar extra | The app is unreachable once the extra is hidden | Extra opens a popover where a menu would do. Extra forced on with no setting | Non-template icon that looks wrong in a dark menu bar |

## Usually questions, not findings

Raise these as questions when the input suggests intent:

- Immersive media, games, creative canvases and kiosk-style apps that use custom chrome on purpose.
- A brand color used as the app's accent (fine) versus hard-coded on text and separators (a finding).
- Mac Catalyst apps still on the iPad idiom: ask whether "Optimize Interface for Mac" is planned.
- Anything listed under "Deliberate departures" in the project's `docs/mac-ui.md`.

## Evidence: SwiftUI and AppKit code

Code shows structure and commands precisely, and visuals only indirectly.

1. Run `python3 scripts/audit_macos_ui.py --commands <src>` from this skill's folder. It prints the scenes, the menu commands with shortcuts, toolbar and context-menu items, and a parity check. That table is the spine of the Commands pass.
2. Run `python3 scripts/audit_macos_ui.py <src>` for lint candidates (hints to confirm, not findings).
3. Read the main views: navigation container (`NavigationSplitView` versus `NavigationStack`), controls and styles, `.sheet`/`.popover`/`.alert`/`.confirmationDialog`/`.inspector`, colors and fonts, `.help`, `.accessibilityLabel`, `.keyboardShortcut`, `.focusable`, drag and drop.
4. For AppKit, also read the app delegate, `MainMenu.xib` or the code that builds `NSApp.mainMenu`, and the `NSWindow` setup (style mask, `titlebarAppearsTransparent`, toolbar style).

Mark rendering-dependent findings (contrast, density, alignment) as "likely" unless a screenshot or a run confirms them.

For hard-coded color pairs (text on a custom background), compute the WCAG contrast ratio from the RGB values and report the number (for example "white on #FF6B35 is about 2.9:1, below 4.5:1"); a measured ratio turns a "likely" contrast finding into a confirmed one.

## Evidence: screenshots

- Retina screenshots are @2x: 13 pt body text is about 26 px from ascender to descender, and the traffic-light buttons are about 12 pt (24 px) across. Rows or controls far larger than the traffic lights suggest iOS sizing.
- Note per image: which window, light or dark, key or inactive, width, and whether the menu bar or a menu is visible.
- Colors identical in light and dark screenshots are probably hard-coded.

## Evidence: a running Mac app

With computer-use tools (`request_access`, `app_screenshot`, `app_menu`, `app_key`, `app_click`, `app_ax_find`), ask for access to the app only and change nothing outside it.

1. Screenshot the main window at its default size and at its minimum size.
2. Open each menu with `app_menu` and record items, order, shortcuts and enabled states.
3. Press ⌘, and review the Settings window: pane toolbar, title, dimmed minimize and zoom, instant apply.
4. Right-click the main object types and review the context menus.
5. Press Tab repeatedly (focus ring, order), then Return and Esc in a sheet or dialog.
6. Click another app, then screenshot the inactive window: selection should turn gray.
7. Read the accessibility tree with `app_ax_find` to spot unlabeled controls.
8. Changing the system appearance, accent or accessibility display settings changes System Settings: ask the user first, or ask for screenshots instead.

## Evidence: Electron, Tauri and HTML mockups

1. Open the page in a browser tool, screenshot it with `prefers-color-scheme` light and dark and at a narrow width.
2. Read computed styles: body `font-family` and `font-size`, `cursor` on buttons, focus styles, `user-select` on chrome.
3. Compare the CSS tokens with `web-electron-tauri.md`.
4. Electron: read the main process (`BrowserWindow` options such as `titleBarStyle`, `trafficLightPosition`, `vibrancy`; `Menu.setApplicationMenu`/`Menu.buildFromTemplate` roles; context menus; `dialog`; tray). Tauri: `tauri.conf.json` window config, menu and tray setup.
5. A browser mockup can't show the real menu bar, behind-window vibrancy or native dialogs: review the plan for those instead.

## Evidence to ask for

- Screenshots of each menu-bar menu opened (App, File, Edit, View, custom menus, Window, Help).
- The Settings window (⌘,) and each of its panes.
- The main window in Dark Mode and at its narrowest size.
- The empty state and an error state.
- The file that builds the menu bar (`.commands` or `NSMenu`), or `docs/mac-ui.md`.
