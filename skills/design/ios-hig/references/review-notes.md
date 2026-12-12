# iOS and iPadOS review notes

The iOS-specific half of a UI review: severity examples per area, departures that are usually questions rather than findings, and recipes for gathering evidence from each kind of input. ui-review owns the process, the S1/S2/S3 definitions and the report format; this file supplies what changes on iPhone and iPad. Read it together with `review-checklist.md`.

## Contents
- [Severity examples by area](#severity-examples-by-area)
- [Usually questions, not findings](#usually-questions-not-findings)
- [Evidence: SwiftUI and UIKit code](#evidence-swiftui-and-uikit-code)
- [Evidence: screenshots](#evidence-screenshots)
- [Evidence: a running app in the Simulator](#evidence-a-running-app-in-the-simulator)
- [Evidence: React Native, Flutter and web](#evidence-react-native-flutter-and-web)
- [Evidence to ask for](#evidence-to-ask-for)

## Severity examples by area

| Area | S1 blocker | S2 major | S3 minor |
|---|---|---|---|
| Structure | No way back from a pushed screen; swipe back broken by a custom back button or gesture; content unreachable on iPad because the iPhone layout is stretched and clipped | Hamburger drawer instead of a tab bar; tabs used as actions; hidden or disabled tabs; iPhone layout on iPad without a sidebar | Inline titles on top-level screens; inconsistent title styles |
| Actions | A destructive action triggered by one tap with neither undo nor confirmation; a feature reachable only through a hidden gesture | Floating action button; item actions only in swipe actions; context menu titles that differ from button titles | Swipe actions in an unexpected order, or a full swipe that triggers something other than the outermost action |
| Controls | Wrong keyboard for required input (numeric codes on a text keyboard with no AutoFill); a control smaller than 44×44 pt that people must use constantly | Checkboxes or radio buttons; segmented control with 7 options; placeholder used as the only label | Inconsistent button styles; two prominent buttons on one screen |
| Presentation | A sheet that can't be dismissed or loses input on swipe down without asking; alert loops | Full-screen modal for a small task; alerts for routine information; toasts as the only feedback | Missing detents on a short sheet |
| Layout and visuals | Content under the Dynamic Island or home indicator; essential text clipped at accessibility sizes; unreadable in Dark Mode | Fixed font sizes without Dynamic Type; hard-coded colors; glass on content; Material elevation and ripples | Spacing drift; symbol weight mismatched with text |
| States and permissions | Lost input after backgrounding; permission denied leaves the feature broken with no path forward | Permission prompts at launch; onboarding carousel or sign-in wall before any value; blocking spinners | Spinner with a redundant label |
| Accessibility | Icon-only controls without labels on core flows; VoiceOver can't reach a feature; meaning carried only by color | Dynamic Type caps that truncate content; custom controls without traits; ignored Reduce Motion for large animations | Hint text that repeats the label |
| iPad | App unusable in Split View or a resized window | No keyboard shortcuts for frequent actions; no pointer hover effects on custom controls; no drag and drop of obvious content | Shortcuts missing from the menu bar |

## Usually questions, not findings

Raise these as questions when the input suggests intent:

- Games, camera and media apps with custom immersive chrome.
- A brand tint used as the app's accent (fine) versus hard-coded on text and backgrounds (a finding).
- iPhone-only apps (ask whether iPad is planned before flagging missing iPad layouts).
- Apps that deliberately keep a custom navigation pattern for a reason documented in `docs/ios-ui.md`.
- Cross-platform apps that share one design with Android: ask which platform conventions the team wants to follow on iOS.

## Evidence: SwiftUI and UIKit code

1. Run `python3 scripts/audit_ios_ui.py <src>` from this skill's folder for lint candidates (hints to confirm, not findings).
2. Read the app entry (`@main` App, `UIApplicationDelegate`, scene delegate) and the navigation containers (`TabView`/`Tab`, `NavigationStack`, `NavigationSplitView`; `UITabBarController`, `UINavigationController`, `UISplitViewController`).
3. Map actions: `.toolbar` items and placements, `.contextMenu`, `.swipeActions`, buttons, `.keyboardShortcut`.
4. Read presentation: `.sheet` (detents), `.fullScreenCover`, `.popover`, `.alert`, `.confirmationDialog`.
5. Read visuals and accessibility: fonts (text styles or fixed sizes), colors, `.accessibilityLabel`, `@ScaledMetric`, `dynamicTypeSize` caps, safe-area modifiers, size-class handling.
6. Note the deployment target and whether the app is universal (iPad in supported destinations).

Mark rendering-dependent findings (contrast, clipping at large text, safe-area overlap) "likely" unless a screenshot or the Simulator confirms them.

For hard-coded color pairs (text on a custom background), compute the WCAG contrast ratio from the RGB values and report the number (for example "white on #FF6B35 is about 2.9:1, below 4.5:1"); a measured ratio turns a "likely" contrast finding into a confirmed one.

## Evidence: screenshots

- iPhone screenshots are @3x on most current models: 17 pt body text is about 51 px tall per line; a 44 pt target is about 132 px. Controls much smaller than that suggest web or Android sizing.
- Note per image: device, orientation, light or dark, text size setting if known, and which transient UI is visible.
- Check safe areas against the Dynamic Island and home indicator, tab bar and navigation bar structure, and control types.
- Colors identical in light and dark screenshots are probably hard-coded.

## Evidence: a running app in the Simulator

With the iOS Simulator tools available, open the live panel for the user, then:

1. Launch the app and screenshot the first screen; note launch behavior and any permission prompts.
2. Read the accessibility tree (inspect) to find unlabeled controls and check the VoiceOver order.
3. Walk the tabs and push a level deep; test swipe back from the leading edge.
4. Open the sheets and alerts the app uses; swipe down a sheet with edits.
5. Switch to Dark Mode with the appearance control, and screenshot key screens again.
6. On an iPad simulator, check regular width (sidebar or split view), rotation, and keyboard shortcuts if a hardware keyboard is attached.
7. Changing Dynamic Type or accessibility settings changes the simulator's settings: tell the user what you change.

## Evidence: React Native, Flutter and web

- React Native/Expo: read the navigator setup (native stack and native bottom tabs or JS tabs), `Text` props (`allowFontScaling`, `maxFontSizeMultiplier`), color usage (`PlatformColor`, `DynamicColorIOS`, `useColorScheme`), `Alert`/`ActionSheetIOS` versus custom modals, haptics.
- Flutter: `CupertinoApp` or `MaterialApp`, adaptive constructors, `MediaQuery` text scaling, `SafeArea`, Cupertino dialogs and action sheets.
- Web/PWA: viewport meta (`viewport-fit=cover`, no `user-scalable=no`), safe-area insets, font family and size, `prefers-color-scheme`, standalone metadata.
- Run `scripts/audit_ios_ui.py` on these sources too; it understands RN, Dart and web files.

## Evidence to ask for

- Screenshots of each tab's root screen and one pushed screen, in light and dark.
- The same screens at the largest accessibility text size.
- iPad screenshots in landscape and in Split View, if the app is universal.
- The sheets, alerts and context menus the main flows use.
- The empty, loading, error and permission-denied states.
- The navigation setup file or `docs/ios-ui.md`.
