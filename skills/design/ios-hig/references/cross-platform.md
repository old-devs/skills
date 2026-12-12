# iOS-faithful UI with React Native / Expo, Flutter and HTML/PWA

Native SwiftUI/UIKit is the primary path for iPhone and iPad apps; use this file only when the stack is React Native / Expo, Flutter or an HTML mockup/PWA.

Use this file when an iOS or iPadOS UI is built outside SwiftUI/UIKit. It says what must stay native or platform-backed in each stack, what no stack can fake, gives recipes per stack with API names, and ends with a pitfalls table of web and Android habits. Sizes are in pt (React Native, Flutter logical pixels) or CSS px; on iOS 1 CSS px = 1 pt at default zoom. For the general rules (writing, SF Symbols, Liquid Glass concepts, permissions) see apple-hig-core. For component rules (tab bar item counts, sheets, alerts) see the sibling iOS references.

API verification status: React Native, React Navigation, Expo and Flutter names below were checked against current docs (Context7, npm and pub.dev registries, December 2026). Web `-apple-system-*` fonts and Home Screen metadata come from WebKit knowledge and were not re-checked, so treat them as conventions and test on a device.

## Contents

- [1. Decide what must be native](#1-decide-what-must-be-native)
- [2. React Native / Expo recipes](#2-react-native--expo-recipes)
- [3. Flutter recipes](#3-flutter-recipes)
- [4. HTML mockups and PWAs](#4-html-mockups-and-pwas)
- [5. Pitfalls: web and Android habits to drop](#5-pitfalls-web-and-android-habits-to-drop)

## 1. Decide what must be native

<!-- HIG: designing-for-ios, navigation-and-search, tab-bars, toolbars, sheets, materials, action-sheets, alerts, context-menus, haptics -->

The more a screen is drawn by the OS, the more it keeps swipe-back, large-title collapse, Liquid Glass and Dynamic Type for free. Draw only the content area yourself.

| Surface | Must be native or platform-backed | Stack mechanism |
|---|---|---|
| Navigation bar, large title, swipe-back, search in the bar | Yes (large-title collapse, interactive pop, glass bar) | RN: `@react-navigation/native-stack` (`createNativeStackNavigator`) or Expo Router `Stack` (native stack). Flutter: `CupertinoSliverNavigationBar`, `CupertinoPageRoute` |
| Tab bar (with Liquid Glass, minimize on scroll, search tab) | Yes | RN: `createNativeBottomTabNavigator` from `@react-navigation/bottom-tabs/unstable` (experimental) or Expo Router `NativeTabs` (`expo-router/unstable-native-tabs`, verify path). Flutter: `CupertinoTabScaffold` + `CupertinoTabBar` (Flutter-drawn, see limits) |
| Sheets with detents, grabber | Yes | RN: native stack `presentation: 'formSheet'` with `sheetAllowedDetents`. Flutter: `showCupertinoModalPopup` (verify detent support: Flutter has no medium/large detents) |
| Action sheet | Yes | RN: `ActionSheetIOS.showActionSheetWithOptions`. Flutter: `CupertinoActionSheet` in `showCupertinoModalPopup` |
| Alert | Yes | RN: `Alert.alert`. Flutter: `CupertinoAlertDialog` in `showCupertinoDialog` |
| Context menu (long press) | Yes | RN: a native menu library such as `zeego` or `@react-native-menu/menu` (third-party, not core). Flutter: `CupertinoContextMenu` (preview-style) |
| Share sheet | Yes | RN: `Share.share({ message, url })` with options `subject`, `excludedActivityTypes`, `anchor` (iPad) on iOS. Flutter: `share_plus` package (uses `UIActivityViewController` on iOS) |
| Date/time pickers | Yes | RN: `@react-native-community/datetimepicker` (wraps `UIDatePicker`; its iOS `display` values include `compact` and `inline`). Flutter: `CupertinoDatePicker` |
| Haptics | Yes (only the Taptic Engine) | RN: `expo-haptics`. Flutter: `HapticFeedback` (`services.dart`) |
| SF Symbols | Yes (system font asset) | RN: `expo-symbols` `SymbolView`, or tab/nav icon objects `{ type: 'sfSymbol', name }`. Flutter: `cupertino_icons` package (a subset, not full SF Symbols) or a plugin such as `sf_symbols` |
| Switch, segmented control, slider, stepper | Prefer native-backed | RN: core `Switch` renders `UISwitch`. Flutter: `CupertinoSwitch`, `CupertinoSlidingSegmentedControl`, `CupertinoSlider` |
| Keyboard avoidance, text selection, spell check, Dictation | Yes | Use stock `TextInput` / `CupertinoTextField` |

**What each stack cannot fake**

| Limit | React Native / Expo | Flutter | HTML / PWA |
|---|---|---|---|
| Liquid Glass materials | Only inside native components (native stack header, native tabs, sheets). A custom `View` with blur is a flat approximation (`expo-blur`, verify) | Never real glass: Flutter draws its own pixels. `CupertinoNavigationBar`/`CupertinoTabBar` blur their background, but are not the iOS 26 glass | Never: `backdrop-filter` blur is an approximation |
| Large-title collapse and interactive swipe-back | Real with native stack | Emulated by `CupertinoSliverNavigationBar` and `CupertinoPageRoute` (good, not identical) | Not available in a browser; PWA gets only the browser's edge swipe |
| Dynamic Type | Real: `Text` scales by default (`allowFontScaling`). Custom fonts scale too, but not by text style curve | `MediaQuery.textScalerOf(context)` follows the system size; no per-text-style curve (Flutter scales linearly) | Only through `-apple-system-*` fonts in WebKit (sec. 4.3); `rem`/`em` follow only the browser font size |
| System Dark Mode, accent, Increase Contrast | `PlatformColor`, `DynamicColorIOS` track them | `CupertinoDynamicColor` resolves light/dark/high-contrast variants | `prefers-color-scheme`, `prefers-contrast` |
| Menu bar on iPadOS 26, Pencil, pointer effects | Needs a native module | Needs a plugin | Not available |
| Lock Screen widgets, Live Activities, App Intents, Share/Action extensions | Need native Swift targets | Need native Swift targets | Not available |

**Rules**
- Choose a native-backed component first; draw a custom one only when no native equivalent exists, and then match its metrics (sec. 4.1 tokens apply to RN/Flutter custom views too).
- Where a stack cannot do a feature (Liquid Glass, widgets), say so in the design notes and give the closest honest fallback instead of faking it.
- If the product is iPhone/iPad-first and these limits matter, recommend SwiftUI for the shell and the stack's view only inside content.

**Avoid:** one Material-flavored screen set shipped unchanged on iOS; re-implementing the tab bar or nav bar in plain `View`s; drawing a fake status bar, home indicator or Dynamic Island.

## 2. React Native / Expo recipes

<!-- HIG: navigation-and-search, tab-bars, color, typography, layout, accessibility, haptics, action-sheets, alerts, privacy -->

### 2.1 Navigation setup

Use the native stack for every push/modal and a native tab bar for top-level sections.

```tsx
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import { createNativeBottomTabNavigator } from '@react-navigation/bottom-tabs/unstable';

const Stack = createNativeStackNavigator();
function InboxStack() {
  return (
    <Stack.Navigator>
      <Stack.Screen name="Inbox" component={InboxScreen} options={{
        title: 'Inbox',
        headerLargeTitle: true,            // large title (iOS), verify option name for your version
        headerTransparent: true, headerBlurEffect: 'systemMaterial', // optional, see note
        headerSearchBarOptions: { placeholder: 'Search', onChangeText: (e) => setQ(e.nativeEvent.text) },
      }} />
      <Stack.Screen name="Compose" component={ComposeScreen} options={{
        presentation: 'formSheet', sheetAllowedDetents: [0.5, 1], headerShown: false,
      }} />
    </Stack.Navigator>
  );
}

const Tab = createNativeBottomTabNavigator();
<Tab.Navigator>
  <Tab.Screen name="Home" component={InboxStack}
    options={{ tabBarIcon: { type: 'sfSymbol', name: 'house' } }} />
  <Tab.Screen name="Search" component={SearchStack}
    options={{ tabBarRole: 'search', tabBarSearchAutoFocus: true }} />  {/* search tab, iOS 26.1+ per docs */}
</Tab.Navigator>
```

| Item | Fact |
|---|---|
| Native stack | `@react-navigation/native-stack`; `headerSearchBarOptions` supports `placement` (`automatic`, `stacked`, `integrated`, `integratedButton`, `integratedCentered` on iOS 26), `hideWhenScrolling`, `onChangeText`, `onCancelButtonPress` |
| Sheets | `presentation: 'formSheet'`, `sheetAllowedDetents: 'fitToContents'` or ascending fractions (`[0.25, 0.5, 0.75]`), `sheetInitialDetentIndex` (index or `'last'`) |
| Translucent header | `headerTransparent: true` plus `headerBlurEffect` (iOS values like `systemMaterial`, `systemThinMaterial`). With iOS 26 `scrollEdgeEffects`, setting both can double the effect |
| Native tabs | `createNativeBottomTabNavigator` is under `/unstable` (experimental, `UITabBarController`). `tabBarIcon: { type: 'sfSymbol', name }` (also `renderingMode: 'monochrome' | 'multicolor'`), or `{ type: 'image', source }` with 1x/2x/3x assets, or a function of `{ focused }` |
| Search tab | `tabBarRole: 'search'` with a nested stack using `headerSearchBarOptions`; docs mark it iOS 26.1+ |
| Expo Router | Native stack by default. `NativeTabs` (`expo-router/unstable-native-tabs` or `expo-router/native-tabs`, verify import for your SDK) with `screenListeners={{ tabPress }}`. File routes in `app/`, a `(tabs)` group for the tab bar |
| Tab limits | Keep 3-5 tabs (see the iOS tab bar reference); the system adds "More" past five on iPhone |

**iPad:** use a sidebar-adaptable tab bar or split view, not a stretched phone stack; with React Navigation use a custom split layout and test size-class changes (Slide Over, Stage Manager). Support all orientations on iPad.

**Rules**
- Back button: let the native stack draw it (chevron plus previous title). Never hand-draw "< Back".
- Top-level screens use large titles; pushed detail screens use `headerLargeTitle: false`.
- Do not hide the header to draw your own title row; use `headerRight`/`headerLeft` for bar buttons (symbols, 44 pt targets).
- Navigation state must survive process death if the content is not trivial (restoration).

### 2.2 Semantic colors

`PlatformColor` returns native dynamic colors, so Dark Mode, Increase Contrast and vibrancy follow the system. `DynamicColorIOS({ light, dark, highContrastLight?, highContrastDark? })` defines your own brand colors that adapt (the high-contrast keys fall back to light/dark).

```tsx
import { PlatformColor, DynamicColorIOS, Platform } from 'react-native';
export const color = {
  label:            PlatformColor('label'),
  secondaryLabel:   PlatformColor('secondaryLabel'),
  tertiaryLabel:    PlatformColor('tertiaryLabel'),
  separator:        PlatformColor('separator'),
  background:       PlatformColor('systemBackground'),
  grouped:          PlatformColor('systemGroupedBackground'),
  secondaryGrouped: PlatformColor('secondarySystemGroupedBackground'),
  fill:             PlatformColor('systemFill'),
  link:             PlatformColor('link'),
  tint:             PlatformColor('systemBlue'),   // or the app accent (below)
  destructive:      PlatformColor('systemRed'),
  accent: DynamicColorIOS({ light: '#0A64D8', dark: '#4DA3FF', highContrastLight: '#004AAD', highContrastDark: '#80BFFF' }),
};
```

| Role | UIKit color name passed to `PlatformColor` |
|---|---|
| Primary / secondary / tertiary text | `label`, `secondaryLabel`, `tertiaryLabel` (`quaternaryLabel` for disabled) |
| Page background, plain | `systemBackground` (`secondarySystemBackground` for raised) |
| Page background, grouped list | `systemGroupedBackground`; cells on it use `secondarySystemGroupedBackground` |
| Hairlines | `separator` (`opaqueSeparator` over images) |
| Tappable text | `link` |
| Fills for controls | `systemFill`, `secondarySystemFill`, `tertiarySystemFill` |
| Hues | `systemBlue`, `systemRed`, `systemGreen`, `systemOrange`, `systemYellow`, `systemIndigo`, `systemPurple`, `systemPink`, `systemTeal`, `systemGray` |

- Color names above are UIKit semantic colors; confirm each exists on your minimum iOS before relying on it.
- `PlatformColor` objects cannot be string-manipulated (no alpha math); use `DynamicColorIOS` or `fillColor` tokens for tints.
- Never hard-code `#FFFFFF`/`#000000` backgrounds or text; do not add an in-app Light/Dark switch (follow `useColorScheme()` only to pick images).
- Use `Platform.select({ ios: PlatformColor(..), default: '#...' })` in shared code.

### 2.3 Dynamic Type

- `Text` scales with the system setting by default (`allowFontScaling` is true). **Do not set `allowFontScaling={false}`** to fix a layout; fix the layout.
- Cap only where growth truly breaks the layout (tab bar labels, a nav-bar title, a fixed-height badge): `maxFontSizeMultiplier={1.3}` on that `Text` (value `>= 1`; `0` means no cap and overrides the global default). A global default via `Text.defaultProps.maxFontSizeMultiplier` is a blunt tool (verify in your RN version).
- Layouts must reflow: use `flexWrap`, min heights instead of fixed heights, switch row to column when `PixelRatio.getFontScale()` is above about 1.3, scroll instead of clip.
- Target sizes by text style (iOS default "Large" size): Large Title 34, Title 1 28, Title 2 22, Title 3 20, Headline 17 semibold, Body 17, Callout 16, Subheadline 15, Footnote 13, Caption 1 12, Caption 2 11. Minimum body text 11 pt, prefer 17 pt for reading text.
- Font family: do not set one (system SF); for custom brand fonts keep SF for UI chrome.
- Test at the largest accessibility size (AX5) and at Smallest.

### 2.4 Safe areas and layout

- Wrap the app in `SafeAreaProvider` from `react-native-safe-area-context`; read `useSafeAreaInsets()` (verify exact export names for your version) or use `SafeAreaView` per screen. Native stack and native tabs already inset their content.
- Scroll views: set `contentInsetAdjustmentBehavior="automatic"` on `ScrollView`/`FlatList` so content goes under translucent bars and the large title collapses with scrolling (verify prop on your RN version).
- Screen margins 16 pt (compact width), readable content width on iPad (do not stretch lines to 1000 pt). Respect the bottom home-indicator inset; never put a button in the bottom 34 pt without the inset.
- Keyboard: `KeyboardAvoidingView behavior="padding"` or `keyboardDismissMode="interactive"` on scroll lists.

### 2.5 Hit targets

- Minimum 44 x 44 pt. `Pressable` accepts `hitSlop` (number or rect) to extend the touch area without changing layout; use it for small icons (for a 24 pt icon: `hitSlop={10}`).
- `hitSlop` does not enlarge the visible pressed highlight and must not overlap neighboring targets; space interactive items at least 8 pt apart.
- Pressed feedback: opacity or highlight via `Pressable style={({ pressed }) => ...}`, no Android ripple (`android_ripple` is Android-only).
- Set `accessibilityRole`, `accessibilityLabel` (icon-only buttons), `accessibilityState`; group related text with `accessible`.

### 2.6 Haptics

`expo-haptics` maps to UIKit feedback generators.

| Moment | Call |
|---|---|
| Picker/segment/selection change | `Haptics.selectionAsync()` |
| Success / warning / error outcome | `Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success \| Warning \| Error)` |
| Physical impact (snap, drop, toggle) | `Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light \| Medium \| Heavy \| Rigid \| Soft)` (default `Medium`) |

- Use sparingly and for meaning (confirm result, selection ticks), never on every tap or scroll; the system switch and pickers already vibrate.
- Never the only signal: pair with visual/text feedback.

### 2.7 SF Symbols

```tsx
import { SymbolView } from 'expo-symbols';
<SymbolView name="square.and.arrow.up" size={22} tintColor={color.tint} weight="regular" type="monochrome" />
// cross-platform fallback (name accepts an object per platform):
<SymbolView name={{ ios: 'star.fill', android: 'star', web: 'star' }} fallback={<StarIcon />} />
```

- Props: `name`, `size` (default 24), `tintColor`, `weight`, `scale`, `type` (`monochrome` default, also hierarchical/palette/multicolor, verify values), `colors` for palette, `animationSpec` (iOS).
- Match weight to adjacent text weight; use filled variants for selected tab states, outline for unselected.
- Inside nav bars and tabs, pass the symbol name to the native component, not a `SymbolView` child.

### 2.8 Action sheets, alerts, menus

```tsx
ActionSheetIOS.showActionSheetWithOptions(
  { title: 'Delete photo?', options: ['Cancel', 'Delete'], cancelButtonIndex: 0, destructiveButtonIndex: 1,
    anchor: findNodeHandle(buttonRef.current) ?? undefined },   // iPad: anchor makes it a popover
  (i) => { if (i === 1) remove(); });

Alert.alert('Delete "Trip"?', 'This cannot be undone.', [
  { text: 'Cancel', style: 'cancel' },
  { text: 'Delete', style: 'destructive', onPress: remove },
]);
```

- `ActionSheetIOS` options: `options`, `cancelButtonIndex`, `destructiveButtonIndex` (int or array), `title`, `message`, `anchor` (iPad), `tintColor`, `disabledButtonIndices`, `userInterfaceStyle`.
- `Alert.alert` on iOS allows any number of buttons, `style: 'cancel' | 'destructive' | 'default'`, and `isPreferred` to emphasize one; on Android max three. Keep to two buttons; destructive in red; Cancel is the plain button.
- Action sheet for choosing among actions tied to a control; alert only for interruptions needing a decision (see iOS alerts/action-sheets reference). Prefer undo over a confirm alert.
- Context menus on long press: native menu library (not in core RN), items with SF Symbols and destructive role.

### 2.9 Settings deep link and permissions

- `Linking.openSettings()` opens the Settings app at your app's page (Expo `expo-linking` and core `Linking` document it: returns `Promise<void>`).
- Request permission at the moment of need, with a purpose string in `Info.plist` (Expo: `ios.infoPlist` or the module's config plugin); if denied, show an inline explanation and a "Open Settings" button calling `Linking.openSettings()`. See apple-hig-core for the privacy rules.

### 2.10 Other RN rules

- Lists: `FlatList`/`SectionList`, or `FlashList` (`@shopify/flash-list`) with inset-grouped styling: 16 pt side margins, 10-12 pt corner radius, hairline `separator` color inset 16 pt from the leading edge, 44-pt minimum row height.
- Pull to refresh: `RefreshControl` (native on iOS).
- Do not use `TouchableNativeFeedback`, `elevation`, drawer navigator as primary navigation, `DrawerLayoutAndroid`.
- Test on a real device or simulator at iPhone SE (small) and iPad (split view), light/dark, AX5 text.

**Avoid:** `headerShown: false` everywhere plus custom headers; custom bottom tab bars built from `View`; `allowFontScaling={false}` globally; Android back-arrow icons; `elevation` shadows.

## 3. Flutter recipes

<!-- HIG: navigation-and-search, tab-bars, lists-and-tables, action-sheets, alerts, context-menus, color, typography, layout, haptics -->

### 3.1 CupertinoApp vs MaterialApp

| Choice | When | Notes |
|---|---|---|
| `CupertinoApp` | iOS-first or iOS-only app | Cupertino theme, `CupertinoPageRoute` swipe-back, `CupertinoDynamicColor` resolution. No Material widgets without a `Material` ancestor (wrap with `Material` when mixing) |
| `MaterialApp` + adaptive widgets | Same code base for iOS and Android, shared design | Use `.adaptive` constructors (`Switch.adaptive`, `Slider.adaptive`, `CircularProgressIndicator.adaptive`, `Checkbox.adaptive`, `Radio.adaptive`, `Icon` names per platform) so iOS renders Cupertino looks. Set `ThemeData.platform` or let it follow the device; the default page transition on iOS is already the Cupertino slide |
| Hybrid | Platform-specific screens | `Platform.isIOS` / `defaultTargetPlatform == TargetPlatform.iOS` to branch, or the `flutter_platform_widgets` package |

Rule: if the brief says "iOS-faithful", use `CupertinoApp` and Cupertino widgets; reserve Material for the Android branch.

### 3.2 Cupertino widgets mapped to HIG components

| HIG component | Flutter widget | Notes |
|---|---|---|
| Navigation bar, standard | `CupertinoNavigationBar` | `previousPageTitle` fills the back button label; `automaticallyImplyLeading` adds the chevron back button |
| Navigation bar, large title | `CupertinoNavigationBar.large` (static) or `CupertinoSliverNavigationBar` in a `CustomScrollView` | `largeTitle`, `leading`, `trailing`, `middle`, `previousPageTitle`, `bottom` (search field slot, `bottomMode`), `automaticBackgroundVisibility`, `enableBackgroundFilterBlur`, `stretch`. A `CupertinoSliverNavigationBar.search` constructor exists (docs mention it, verify) |
| Tab bar | `CupertinoTabScaffold` (`tabBar`, `tabBuilder`, `controller`) + `CupertinoTabBar(items: [BottomNavigationBarItem...])` + one `CupertinoTabView` per tab for independent stacks | Keep 3-5 items; each tab has its own `Navigator` via `CupertinoTabView` |
| Toggle | `CupertinoSwitch(value, onChanged)` or `Switch.adaptive` | Use `activeTrackColor` (the older `activeColor` is deprecated) |
| Segmented control | `CupertinoSlidingSegmentedControl<T>` | 2-5 segments |
| Slider | `CupertinoSlider` | |
| Text field | `CupertinoTextField`, `CupertinoSearchTextField` | Search field in lists: placeholder "Search" |
| Grouped list (Settings style) | `CupertinoListSection.insetGrouped` + `CupertinoListTile` (verify names) | 16 pt insets, 10 pt radius |
| Action sheet | `showCupertinoModalPopup` + `CupertinoActionSheet(title, message, actions, cancelButton)` with `CupertinoActionSheetAction(isDestructiveAction: true)` | `cancelButton` is grouped separately, as on iOS |
| Alert | `showCupertinoDialog` + `CupertinoAlertDialog(title, content, actions)` with `CupertinoDialogAction(isDefaultAction / isDestructiveAction)` | |
| Context menu | `CupertinoContextMenu(actions, child, enableHapticFeedback)` with `CupertinoContextMenuAction(isDefaultAction, isDestructiveAction, trailingIcon)` | Long-press preview style; for a plain tap menu see `CupertinoMenuAnchor` (`menuChildren`, `enableLongPressToOpen`) |
| Sheet | `showCupertinoModalPopup` (bottom), or `CupertinoSheetRoute` / `showCupertinoSheet` (with `showDragHandle`, `enableDrag`) for the card-style sheet that scales the page below | No medium/large detents |
| Date/time picker | `CupertinoDatePicker`, `CupertinoTimerPicker`, `CupertinoPicker` (wheels) in a bottom popup | `CupertinoDatePicker` offers wheel-style modes only (no compact inline style); `minuteInterval` must divide 60 |
| Activity indicator | `CupertinoActivityIndicator` | |
| Pull to refresh | `CupertinoSliverRefreshControl` | |
| Button | `CupertinoButton` (`.filled`, `.tinted`, `.plain`) | Min size defaults to 44 x 44 |
| Icons | `CupertinoIcons` (`cupertino_icons`) | A subset of SF Symbols, not the full set |

### 3.3 Text scaling

- Flutter scales text via `MediaQuery.textScalerOf(context)` (a `TextScaler`, replaced `textScaleFactor`); the system Dynamic Type setting feeds it. Do not override with `TextScaler.noScaling` globally.
- Cap only where needed: wrap the widget in `MediaQuery(data: MediaQuery.of(context).copyWith(textScaler: MediaQuery.textScalerOf(context).clamp(maxScaleFactor: 1.3)), child: ...)` (verify `TextScaler.clamp`).
- Reflow like RN (2.3): `Wrap`, `Flexible`, `IntrinsicHeight` sparingly, scroll instead of clip. `CupertinoTheme.of(context).textTheme` gives iOS-sized styles (`textStyle` 17, `navTitleTextStyle`, `navLargeTitleTextStyle`, `tabLabelTextStyle`), verify exact fields.
- The font is SF automatically on iOS; do not set `fontFamily: 'Roboto'`.

### 3.4 Safe areas

- `SafeArea` widget insets by `MediaQuery.paddingOf(context)`. `CupertinoPageScaffold` and `CupertinoTabScaffold` already pad under their bars; place scrollables as the body so content scrolls under the translucent bar, with `padding: MediaQuery.paddingOf(context)` or sliver padding as needed.
- `CupertinoTabScaffold.resizeToAvoidBottomInset` is true by default (content shrinks for the keyboard).
- Handle iPad: use `LayoutBuilder` or `MediaQuery.sizeOf` breakpoints, the Cupertino library has no ready-made split-view widget, so build a sidebar + detail with `Row` at width >= 700 pt.

### 3.5 Colors

- `CupertinoColors` offers dynamic system colors (`label`, `secondaryLabel`, `systemBackground`, `systemGroupedBackground`, `separator`, `systemBlue`, `systemRed`...), each a `CupertinoDynamicColor` with light, dark and high-contrast variants.
- Cupertino widgets resolve them automatically; in non-Cupertino widgets (`Container`, `Border`, `CustomPaint`) resolve manually: `CupertinoDynamicColor.resolve(CupertinoColors.systemBlue, context)`. The docs call this out for `Border` inside `CupertinoNavigationBar`.
- Define brand colors with `CupertinoDynamicColor.withBrightness(color:, darkColor:)` and set `CupertinoThemeData(primaryColor: ...)` for tint.
- Never fixed `Colors.white` backgrounds on iOS screens.

### 3.6 Haptics

`HapticFeedback` (from `package:flutter/services.dart`): `selectionClick()`, `lightImpact()`, `mediumImpact()`, `heavyImpact()`, `vibrate()` (verify full list). Use the same rules as RN 2.6: `selectionClick` for picker/selection ticks, impacts for physical events. Avoid `vibrate()` (long, Android-like buzz). `CupertinoContextMenu` has built-in `enableHapticFeedback`.

### 3.7 Platform-adaptive navigation

- iOS: `CupertinoPageRoute` (slide, interactive swipe-back from the left edge). Do not disable the gesture (`PopScope(canPop: false)` kills it; use only to guard unsaved edits and confirm).
- Android branch: `NavigationBar` + back arrow is acceptable on Android only; iOS uses the tab bar at the bottom and the back chevron with previous title at the top-left.
- Use `go_router` or `Navigator 2.0` with `CupertinoPage` pages so transitions stay Cupertino (verify package pairing).

**Avoid:** `AppBar` on iOS screens; `FloatingActionButton`; `Drawer` as primary navigation; `SnackBar`; `showModalBottomSheet` for choices (use `CupertinoActionSheet`); `ScrollPhysics` set to clamping (iOS uses bouncing: `BouncingScrollPhysics`); ripple (`InkWell`) on iOS.

## 4. HTML mockups and PWAs

<!-- HIG: typography, color, dark-mode, layout, tab-bars, toolbars, accessibility, designing-for-ios -->

An HTML mockup is a picture of an iOS screen; a PWA is a web app with Home Screen presence. Neither has real Liquid Glass, the system keyboard accessory bar, widgets, push (limited), or haptics (verify web Vibration API is unsupported in iOS Safari; Safari 18 added `<input switch>` haptic only, verify). Values below are approximations of UIKit's system values; verify against a screenshot of a native app on the target iOS.

### 4.1 Viewport and standalone metadata

```html
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#F2F2F7" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
<meta name="color-scheme" content="light dark">
<meta name="apple-mobile-web-app-capable" content="yes">        <!-- legacy; newer iOS versions also honor the web app manifest display value, test on your target version -->
<meta name="apple-mobile-web-app-status-bar-style" content="default"> <!-- default | black | black-translucent -->
<meta name="apple-mobile-web-app-title" content="MyApp">
<link rel="apple-touch-icon" href="/icon-180.png">             <!-- 180 x 180 PNG, opaque, square, no rounded corners -->
<link rel="manifest" href="/manifest.webmanifest">             <!-- "display": "standalone" -->
```

- `viewport-fit=cover` lets the page draw edge to edge; without it content is letterboxed inside the safe area. With it you must apply insets yourself.
- Do **not** set `user-scalable=no` or `maximum-scale=1` (blocks pinch zoom, an accessibility failure; iOS Safari ignores `user-scalable=no` since iOS 10 anyway). Avoid inputs below 16 px font, which makes Safari auto-zoom on focus; use 16 px+.
- Icon: 180 x 180 PNG; iOS applies the mask and rounded corners; no transparency (becomes black). Splash/launch images are optional and fiddly (verify `apple-touch-startup-image` need).
- Detect standalone: `@media (display-mode: standalone)` or `navigator.standalone` (iOS legacy).
- In standalone mode there is no URL bar or back button: the app must provide its own back affordance (sec. 4.4) and in-page navigation.
- `theme-color` tints Safari chrome (verify iOS 26 behavior).

### 4.2 Token sheet (CSS)

```css
:root {
  color-scheme: light dark;
  --font: -apple-system, system-ui, BlinkMacSystemFont, "SF Pro Text", "Helvetica Neue", sans-serif;
  --font-rounded: ui-rounded, var(--font);   --font-mono: ui-monospace, "SF Mono", Menlo, monospace;
  /* Text styles at default size (Large), size/line-height; see 4.3 for Dynamic Type */
  --t-large-title: 400 34px/41px var(--font);   /* bold: 700 */
  --t-title1:      400 28px/34px var(--font);
  --t-title2:      400 22px/28px var(--font);
  --t-title3:      400 20px/25px var(--font);
  --t-headline:    600 17px/22px var(--font);
  --t-body:        400 17px/22px var(--font);
  --t-callout:     400 16px/21px var(--font);
  --t-subheadline: 400 15px/20px var(--font);
  --t-footnote:    400 13px/18px var(--font);
  --t-caption1:    400 12px/16px var(--font);
  --t-caption2:    400 11px/13px var(--font);
  /* System colors, light (approximations of UIKit) */
  --blue:#007AFF; --green:#34C759; --red:#FF3B30; --orange:#FF9500; --yellow:#FFCC00;
  --indigo:#5856D6; --purple:#AF52DE; --pink:#FF2D55; --teal:#30B0C7; --gray:#8E8E93;
  --tint: var(--blue);
  /* Labels */
  --label: #000;  --label-2: rgba(60,60,67,.60);  --label-3: rgba(60,60,67,.30);  --label-4: rgba(60,60,67,.18);
  --link: var(--blue);  --placeholder: rgba(60,60,67,.30);
  /* Backgrounds */
  --bg: #FFFFFF;  --bg-2: #F2F2F7;  --bg-3: #FFFFFF;                 /* systemBackground (+ secondary, tertiary) */
  --bg-grouped: #F2F2F7;  --bg-grouped-2: #FFFFFF;  --bg-grouped-3: #F2F2F7;
  /* Fills and separators */
  --fill: rgba(120,120,128,.20);  --fill-2: rgba(120,120,128,.16);  --fill-3: rgba(120,120,128,.12);  --fill-4: rgba(116,116,128,.08);
  --separator: rgba(60,60,67,.29);  --separator-opaque: #C6C6C8;
  /* Shape, size, spacing */
  --hit: 44px;  --margin: 16px;  --margin-ipad: 20px;  --row-h: 44px;
  --r-group: 10px;  --r-sheet: 10px;  --r-card: 20px;  --r-pill: 9999px;   /* iOS 26 favors larger radii and capsules */
  --nav-h: 44px;  --nav-large-h: 96px;  --tab-h: 49px;  --search-h: 36px;   /* nav 44 + large-title area; tab bar 49 + home indicator */
  --sp-1:4px; --sp-2:8px; --sp-3:12px; --sp-4:16px; --sp-5:20px; --sp-6:24px;
  /* Safe area */
  --sat: env(safe-area-inset-top, 0px);   --sar: env(safe-area-inset-right, 0px);
  --sab: env(safe-area-inset-bottom, 0px); --sal: env(safe-area-inset-left, 0px);
  --dur: 350ms; --ease: cubic-bezier(.2,.8,.2,1);
}
@media (prefers-color-scheme: dark) {
  :root {
    --blue:#0A84FF; --green:#30D158; --red:#FF453A; --orange:#FF9F0A; --yellow:#FFD60A;
    --indigo:#5E5CE6; --purple:#BF5AF2; --pink:#FF375F; --teal:#40C8E0; --gray:#8E8E93;
    --label:#FFF; --label-2: rgba(235,235,245,.60); --label-3: rgba(235,235,245,.30); --label-4: rgba(235,235,245,.18);
    --placeholder: rgba(235,235,245,.30);
    --bg:#000; --bg-2:#1C1C1E; --bg-3:#2C2C2E;
    --bg-grouped:#000; --bg-grouped-2:#1C1C1E; --bg-grouped-3:#2C2C2E;
    --fill: rgba(120,120,128,.36); --fill-2: rgba(120,120,128,.32); --fill-3: rgba(118,118,128,.24); --fill-4: rgba(118,118,128,.18);
    --separator: rgba(84,84,88,.60);  --separator-opaque:#38383A;
  }
}
@media (prefers-contrast: more) { :root { --separator: rgba(60,60,67,.60); --label-2: rgba(60,60,67,.80); } }
@media (prefers-reduced-motion: reduce) { :root { --dur: 0ms; } *, ::before, ::after { transition-duration: 0ms !important; animation-duration: 0ms !important; } }
@media (prefers-reduced-transparency: reduce) { .material { backdrop-filter: none !important; background: var(--bg-2) !important; } }  /* verify WebKit support */
html { font: var(--t-body); color: var(--label); background: var(--bg-grouped); -webkit-text-size-adjust: 100%; }
```

- The "Large" dynamic type sizes above are the iOS default; the HIG gives them per text style and category (xSmall to AX5). Values like leading are Apple's published table for iOS; confirm others in the iOS typography reference.
- Tint follows the app accent; interactive elements, links and selected states use `--tint`. Destructive uses `--red`.
- WebKit also exposes some system colors as `-apple-system-*` keywords (for example `-apple-system-blue`, `-apple-system-label`, `-apple-system-secondary-label`, `-apple-system-grouped-background`, `-apple-system-separator`; verify the exact list). They are non-standard and WebKit-only; use them as an upgrade layer with the tokens above as fallback (`@supports (color: -apple-system-label)`).
- Contrast at least 4.5:1 for text under 18 pt; do not rely on color alone for state.

### 4.3 Dynamic Type in WebKit

In Safari/WKWebView (and an installed Home Screen web app), the shorthand `font: -apple-system-body` resolves to the system font at the user's current Dynamic Type size, so text scales with Settings, Display & Brightness, Text Size. It sets size, weight and family together.

```css
.t-large-title { font: -apple-system-large-title; }   /* verify: availability by iOS version */
.t-title1      { font: -apple-system-title1; }
.t-title2      { font: -apple-system-title2; }
.t-title3      { font: -apple-system-title3; }
.t-headline    { font: -apple-system-headline; }
.t-body        { font: -apple-system-body; }
.t-callout     { font: -apple-system-callout; }
.t-subheadline { font: -apple-system-subheadline; }
.t-footnote    { font: -apple-system-footnote; }
.t-caption1    { font: -apple-system-caption1; }
.t-caption2    { font: -apple-system-caption2; }
/* fallback for non-WebKit and desktop previews: put the static token first, then override */
.t-body { font: var(--t-body); }
@supports (font: -apple-system-body) { .t-body { font: -apple-system-body; } }
```

- Names listed are from WebKit's `-apple-system-*` font keywords; the `title1/2/3`, `callout` and `large-title` ones depend on iOS version (verify per target).
- Sizes in `rem`/`em` inherit the page's font size, which does **not** follow Dynamic Type unless the root uses `-apple-system-body`. Use `html { font: -apple-system-body }` and `rem` for spacing so layout scales with text.
- Do not use `text-size-adjust: none`. Use `-webkit-text-size-adjust: 100%` to stop landscape inflation.
- Chromium and Android do not support these keywords; the static tokens above are the fallback and the mockup will not scale there.

### 4.4 Layout recipes (safe-area aware)

**Shell**

```css
body { margin: 0; min-height: 100dvh; overscroll-behavior-y: none; -webkit-tap-highlight-color: transparent;
  -webkit-touch-callout: none; padding: var(--sal) var(--sar) 0; }
.app { display: grid; grid-template-rows: auto 1fr auto; height: 100dvh; }
.scroll { overflow-y: auto; -webkit-overflow-scrolling: touch; overscroll-behavior: contain;
  padding-bottom: calc(var(--tab-h) + var(--sab)); }
```

Use `100dvh`, not `100vh`, which includes the collapsible Safari toolbar. `env(safe-area-inset-*)` is nonzero only with `viewport-fit=cover`.

**Navigation bar (inline and large title)**

```html
<header class="nav">
  <button class="nav-back" aria-label="Inbox"><svg>chevron</svg><span>Inbox</span></button>
  <h1 class="nav-title">Message</h1>
  <button class="nav-btn" aria-label="More"><svg>ellipsis</svg></button>
</header>
```
```css
.nav { position: sticky; top: 0; z-index: 10; padding: var(--sat) calc(var(--margin) - 4px) 0; min-height: calc(var(--sat) + var(--nav-h));
  display: grid; grid-template-columns: 1fr auto 1fr; align-items: center;
  background: color-mix(in srgb, var(--bg-grouped) 80%, transparent); -webkit-backdrop-filter: blur(20px) saturate(180%); backdrop-filter: blur(20px) saturate(180%);
  border-bottom: .5px solid var(--separator); }
.nav-title { font: -apple-system-headline; text-align: center; margin: 0; }
.nav-back, .nav-btn { min-width: var(--hit); min-height: var(--hit); color: var(--tint); background: none; border: 0; font: var(--t-body); display: inline-flex; align-items: center; gap: 2px; }
.large-title { font: 700 34px/41px var(--font); padding: 0 var(--margin) 8px; }   /* shown under the bar; collapse into .nav-title on scroll with IntersectionObserver */
```

- The back affordance is a chevron plus the previous screen title (or "Back"), leading edge; in a standalone PWA you must draw it because there is no browser back.
- At the top of the content show the large title; when it scrolls out, fade in the inline title and show the hairline (use an `IntersectionObserver`, not scroll listeners).
- On iOS 26, bar buttons sit in glass capsules; emulate with a translucent pill background in mockups only.

**Tab bar**

```css
.tabbar { position: fixed; inset: auto 0 0 0; padding-bottom: var(--sab); height: calc(var(--tab-h) + var(--sab));
  display: grid; grid-auto-flow: column; grid-auto-columns: 1fr;
  background: color-mix(in srgb, var(--bg-grouped) 80%, transparent); backdrop-filter: blur(20px) saturate(180%); -webkit-backdrop-filter: blur(20px) saturate(180%);
  border-top: .5px solid var(--separator); }
.tab { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; min-height: var(--hit);
  font: 500 10px/12px var(--font); color: var(--label-2); background: none; border: 0; }
.tab[aria-selected="true"] { color: var(--tint); }
.tab svg { width: 25px; height: 25px; }
```

- 3-5 tabs; each icon plus a short label; selected state: tint color and filled icon. Mark `role="tablist"` / `role="tab"` with `aria-selected`.
- Badge: red capsule, 17 px tall, white 13 px text. Never hide the labels.
- iPad (width >= 700): move to a sidebar or top tab bar; do not stretch the bottom bar edge to edge.

**Grouped list (Settings style)**

```css
.group { margin: 0 var(--margin); background: var(--bg-grouped-2); border-radius: var(--r-group); overflow: hidden; }
.row { display: flex; align-items: center; gap: 12px; min-height: var(--row-h); padding: 0 16px; font: var(--t-body); position: relative; }
.row + .row::before { content: ""; position: absolute; top: 0; left: 16px; right: 0; border-top: .5px solid var(--separator); }
.row .detail { margin-left: auto; color: var(--label-2); }
.row[aria-current], .row:active { background: var(--fill-3); }
```

Switch: render `<input type="checkbox" switch>` (Safari 17.4+, verify) for a native-look `UISwitch`; fallback 51 x 31 px track, 27 px thumb, green `--green` when on.

**Sheet and action sheet**

- Sheet: bottom-anchored, top radius around 10 to 38 px depending on iOS version and device (approximate), grabber 36 x 5 px (`--label-3`), dimmed backdrop, swipe down to dismiss, `dialog` or a `popover` element for focus handling. Detents: 50% and full.
- Action sheet: cancel button separated at the bottom, destructive in red, 57 px rows.
- Alert: 270 px wide, 14 px radius, title 17 px semibold, message 13 px, two buttons side by side with a hairline; Cancel plain, preferred bold.

### 4.5 Touch, scrolling, input

- Targets at least 44 x 44 px (`--hit`), spaced 8 px apart; extend with padding or `::after` inset, not by enlarging the glyph.
- No hover dependence: nothing may be revealed only on `:hover`; guard hover styles with `@media (hover: hover) and (pointer: fine)`; show pressed state with `:active` (add a `touchstart` no-op listener only if iOS needs it, verify).
- `touch-action: manipulation` on buttons and controls (removes the double-tap-to-zoom delay while keeping pinch zoom); `touch-action: pan-y` for vertical lists with custom horizontal gestures; `touch-action: none` only on a canvas that handles all gestures itself.
- `overscroll-behavior: none` on the shell prevents the page bounce; keep elastic scrolling inside scroll containers. Do not disable pull-to-refresh unless you build your own.
- `-webkit-tap-highlight-color: transparent` plus your own pressed state; `user-select: none` and `-webkit-touch-callout: none` on chrome (not on content text).
- Inputs: `font-size >= 16px`; `inputmode`, `autocomplete`, `enterkeyhint` for the right keyboard; scroll the focused field above the keyboard (`visualViewport` events, `scroll-padding-bottom`).
- Respect `prefers-reduced-motion` (transitions to fades or none).
- Accessibility: semantic elements, `aria-label` on icon-only buttons, visible focus (`:focus-visible`) for keyboard on iPad, `lang` attribute.
- Gestures: native edge swipe back conflicts with horizontal carousels near the edge; keep a 20 px dead zone.

### 4.6 iPad and desktop browsers

- Breakpoints: compact under 700 px, regular at 700 px and wider (an iPad in full screen is 1024 x 1366 px or 744 x 1133 px for mini, and a multitasking window can be compact).
- Regular width: sidebar (320 px) plus detail pane; content column limited to about 672 px for reading; popovers instead of sheets for light tasks.
- Add `@media (pointer: fine)` styles for trackpad hover states and keyboard shortcuts (`Cmd`-based) on iPad.

**Avoid:** fake status bar, fake Dynamic Island or home indicator in a shipping PWA (the system draws them); `position: fixed` bars without `env(safe-area-inset-bottom)`; `100vh` for full-screen layouts; 14 px body text; fixed `px` font sizes only; custom pull-to-refresh that fights the browser.

## 5. Pitfalls: web and Android habits to drop

<!-- HIG: designing-for-ios, navigation-and-search, tab-bars, toolbars, buttons, accessibility, typography, alerts -->

| Habit | iOS-native replacement |
|---|---|
| Hamburger drawer as primary navigation | Bottom tab bar (3-5 sections) plus push navigation; sidebar only on iPad regular width |
| Floating action button (FAB) | A bar button (`+` in the trailing nav bar or toolbar) or a primary button in content; on iOS 26 a toolbar button |
| Material ripple and elevation shadows | Immediate highlight or opacity change on press; hairlines and grouped backgrounds instead of shadows |
| Left back arrow icon on the nav bar with text "Back" hand-drawn | System back button: chevron plus previous title, drawn by the native stack/`CupertinoNavigationBar`/your own header only in web |
| Toast or snackbar for feedback | Inline status in the content, undo via shake or an explicit undo button, an alert only for decisions, a haptic confirmation |
| Roboto or a custom font for UI chrome | SF (`-apple-system`, `system-ui`), Dynamic Type styles |
| Targets under 44 pt | 44 x 44 pt minimum with `hitSlop`, padding or `min-height` |
| `user-scalable=no` / `maximum-scale=1` | Allow pinch zoom; use 16 px+ inputs to avoid focus zoom |
| Fixed font sizes (`allowFontScaling={false}`, `px` only, `TextScaler.noScaling`) | Dynamic Type via system text styles; cap with `maxFontSizeMultiplier` / `TextScaler.clamp` only where layout truly breaks |
| Android back button logic (bottom system back) | Swipe from the left edge and the on-screen chevron; support both |
| Bottom sheet that is a modal with a scrim and no grabber | Sheet with grabber and detents, swipe to dismiss |
| Dropdown `<select>` styled like Material | Native `<select>` (iOS wheel/menu), `UIMenu`-style pull-down menus, `CupertinoPicker` |
| Switch/checkbox with a Material look | Native `Switch`/`CupertinoSwitch`/`<input switch>`; 51 x 31 pt track |
| Search icon in app bar that opens a text field | Search field integrated in the large-title nav bar (pull down to reveal) or a search tab |
| Tab bar with text-only or icon-only tabs and no selected state | Icon plus label, filled selected icon in tint |
| Fixed position bars ignoring the notch and home indicator | `env(safe-area-inset-*)`, `SafeArea`, `SafeAreaProvider` |
| Light/Dark in-app toggle, hard-coded `#FFF`/`#000` | System semantic colors, follow `prefers-color-scheme` |
| Everything as a card with shadow | Inset grouped lists, full-width rows, hairline separators |
| Heavy custom pull-to-refresh, custom scrollbars | System refresh control, system scroll indicators |
| Full-screen modal for a small task | Sheet at a medium detent; popover on iPad |
| Hover tooltips and hover-only controls | Long press menus, visible controls, labels |
| Text link "Click here" | Specific verb phrases ("View receipt") per apple-hig-core writing |

Generic layout and navigation habits (hero headers, heavy cards, settings gear) are listed once in SKILL.md; apply that list here too.

**Final check before calling a cross-platform iOS UI done:** run on an iPhone SE-size and a Pro Max-size screen plus an iPad in split view; switch Light/Dark, Increase Contrast and Reduce Motion; set Text Size to Smallest and AX5; rotate; swipe back from the left edge on every pushed screen; check every tap target is 44 pt; confirm the tab bar, nav bar and sheets are the system ones (or say precisely which are emulated and why).
