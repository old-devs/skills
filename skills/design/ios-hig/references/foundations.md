# Visual foundations for iOS and iPadOS

Look-up sheet for the visual layer of an iPhone or iPad app (iOS 26 and iPadOS 26, Liquid Glass): layout, safe areas, size classes, Dynamic Type, color, Dark Mode, materials, images, app icons, motion and the iOS-specific accessibility numbers. Numbers come from the HIG; lines marked "(not in HIG)" are platform facts or conventions that the current HIG edition does not state, so treat them as practice and not as spec.

**Read when:** choosing sizes, spacing, fonts, colors, materials or icon assets, or writing SwiftUI/UIKit code that touches safe areas, size classes, text styles, semantic colors, glass or animation. For SF Symbols, writing and capitalization, inclusion and the general accessibility principles (VoiceOver labels, Voice Control, Switch Control), see apple-hig-core.

## Contents
- [Device context](#device-context)
- [Layout and hierarchy](#layout-and-hierarchy)
- [Safe areas, margins and system overlays](#safe-areas-margins-and-system-overlays)
- [Size classes and iPad windows](#size-classes-and-ipad-windows)
- [Touch targets and spacing](#touch-targets-and-spacing)
- [Typography and Dynamic Type](#typography-and-dynamic-type)
- [Color](#color)
- [Dark Mode](#dark-mode)
- [Liquid Glass and materials](#liquid-glass-and-materials)
- [Images and interface icons](#images-and-interface-icons)
- [App icons](#app-icons)
- [Motion](#motion)
- [Accessibility settings and numbers](#accessibility-settings-and-numbers)
- [Right to left](#right-to-left)
- [Branding](#branding)

## Device context

| Trait | iPhone | iPad |
|---|---|---|
| Display | Medium, high resolution | Large, high resolution |
| Viewing distance | Up to 1–2 feet, held in one or both hands | Within about 3 feet; handheld, on a surface or on a stand |
| Orientation | Switches between portrait and landscape | Any; windows are also resizable |
| Input | Multi-Touch, virtual keyboard, voice, gyro/accelerometer | All of iPhone plus hardware keyboard, trackpad/mouse, Apple Pencil, often combined |
| Sessions | Often a minute or two, sometimes an hour or more | Quick actions to hours of productivity or media; several apps on screen at once |

Design consequences:
- **iPhone:** keep few controls on screen and make secondary actions discoverable with one extra step. Put frequent controls in the middle or bottom of the screen where thumbs reach, and support swipe-back and swipe actions on list rows. Use platform data (location, Apple Pay, Face ID) with permission instead of asking people to type it.
- **iPad:** use the space to elevate content, minimize modal and full-screen transitions, and size content density by viewing distance and input mode. Support touch, keyboard, pointer and Pencil, and expect the app to run on a Mac too.
- **Both:** adapt without friction to orientation, Dark Mode, Dynamic Type and (iPad) multitasking, and let people pick the configuration.

<!-- HIG: designing-for-ios, designing-for-ipados -->

## Layout and hierarchy

- **Order by importance:** most important items near the top and the leading edge. Use leading/trailing, never left/right, so RTL flips for free.
- **Align to make scanning easy; indent to show subordination.** People read aligned items as related and indented items as children of the one above.
- **Group** related items with negative space, container shapes or separators.
- **Progressive disclosure:** disclosure controls, menus, nested views or scrollable sections instead of showing every option.
- **Separate controls from content with Liquid Glass and a scroll edge effect, not a solid or semi-opaque bar** under the controls (see [Liquid Glass and materials](#liquid-glass-and-materials)).
- **Extend full-screen background content under tab bars, toolbars and sidebars** so it fills the whole screen or window. If a sidebar or inspector would hide an important part of a hero image, mirror and blur the image under it with `backgroundExtensionEffect()` (UIKit `UIBackgroundExtensionView`).
- **Scale background artwork to fill**, never change its aspect ratio, and expect it to extend past a "typical" viewport because windows can be very wide and short or tall and narrow. No letterboxing or pillarboxing.
- **Build with SwiftUI layout or Auto Layout** and respect system safe areas, margins and guides. Even an orientation-locked app (a landscape-only game) must resize well across devices and window sizes.
- **Plan for text-size changes in layout:** side-by-side views may need to stack vertically, rows must grow in height, and single-line rows may become multi-line (details in [Typography](#typography-and-dynamic-type)).
- **Test the extremes first:** the smallest and the largest layouts, several localizations and text sizes, using the simulator ("Device Hub" in the current HIG) and, on iPad, resized windows and iPhone Mirroring on Mac.

Avoid:
- A different hierarchy or reading order per device.
- Solid color bars behind toolbars or tab bars.
- Distorted, letterboxed or pillarboxed background art.
- Fixed frames that clip text at larger sizes.

<!-- HIG: layout, scroll-views -->

## Safe areas, margins and system overlays

**Safe area** is the part of the window not covered by hardware (Dynamic Island, sensor housing, rounded corners, home indicator) or by bars (status bar, navigation bar, toolbar, tab bar). Keep content and controls inside it; let backgrounds bleed outside it.

| Need | SwiftUI | UIKit |
|---|---|---|
| Respect safe area (default) | Layout respects it automatically | `safeAreaLayoutGuide`, `safeAreaInsets` |
| Let a background bleed | `.ignoresSafeArea()` on the background only | Pin to the view's edges, not the guide |
| Add your own bar or inset | `safeAreaInset(edge:alignment:spacing:content:)`, `safeAreaPadding(_:_:)` | `additionalSafeAreaInsets` |
| Standard margins | Default padding, `contentMargins(_:_:for:)` | `layoutMarginsGuide`, `directionalLayoutMargins` |
| Comfortable line length for long text | Constrain with `.frame(maxWidth:)` (no direct equivalent) | `readableContentGuide` |
| Keyboard avoidance | Automatic (`SafeAreaRegions.keyboard`); `scrollDismissesKeyboard(_:)` | `keyboardLayoutGuide` (`UIKeyboardLayoutGuide`) |

- **Layout margins:** the system minimum is 16 pt at compact width and 20 pt at regular width (`systemMinimumLayoutMargins`) (not in HIG). Use the guides instead of hard-coding them, because they also absorb safe-area insets in landscape.
- **Readable width:** the system provides a layout guide that limits text line length for readability. Use it (or an equivalent max width) for long-form text on iPad and in landscape, where full-width lines get too long.
- **Keyboard:** use the keyboard layout guide so the virtual keyboard feels part of the interface and important UI stays visible. Controls in an input accessory view above the keyboard: use a standard toolbar (it adopts Liquid Glass) or apply glass yourself if the rest of the app uses it, with standard padding.
- **Status bar:** its background is transparent. Never leave controls visible behind it (people try to tap them); put a scroll edge effect behind it (`scrollEdgeEffectStyle(_:for:)`, `UIScrollEdgeEffect`). Hide it only temporarily for full-screen media (`statusBarHidden(_:)`, `prefersStatusBarHidden`) and bring it back with a simple gesture such as a single tap. Never hide it permanently.
- **Dynamic Island:** the top safe-area inset keeps content clear of it. Never add UI that points at or decorates the Dynamic Island: Live Activities and other system items appear there while your app is open. (Live Activity design lives in the system-experiences reference.)
- **Home indicator and screen edges:** keep controls out of the bottom inset so they don't collide with the home gesture (not in HIG). In immersive video or games only, auto-hide the indicator with `persistentSystemOverlays(.hidden)` / `prefersHomeIndicatorAutoHidden`, and defer edge gestures only when an edge swipe is part of gameplay: `defersSystemGestures(on:)` (iOS 16) / `preferredScreenEdgesDeferringSystemGestures`.
- **iPad windowed mode:** window controls sit at the leading edge of the toolbar. Don't pin toolbar buttons to the leading edge; move them inward when window controls appear so they are not covered.

<!-- HIG: layout, status-bars, virtual-keyboards, windows, live-activities -->

## Size classes and iPad windows

Size classes describe available space: horizontal **compact** (narrow) or **regular** (wide), vertical **compact** (short) or **regular** (tall). The system sets them from the device, window configuration and multitasking state; an app can end up in every combination. Read them with `@Environment(\.horizontalSizeClass)` / `\.verticalSizeClass` (SwiftUI) or `traitCollection.horizontalSizeClass` and `UITraitChangeObservable` (UIKit).

| Configuration | Width | Height |
|---|---|---|
| iPhone, portrait (all models) | Compact | Regular |
| iPhone, landscape, standard-width models | Compact | Compact |
| iPhone, landscape, large models (Plus, Pro Max, Air) | Regular | Compact |
| iPad, full screen, either orientation | Regular | Regular |
| iPad, narrow window (about a third of the screen, Slide Over) | Compact | Regular |
| iPad, half-screen window | Compact on most models; regular in landscape on the largest iPads | Regular |
| iPad, wide window (about two thirds or more) | Regular | Regular |
| iPad window resized to short height | Either | Compact possible |
| iPhone app in iPhone Mirroring or on Mac; iPad app on Mac | Changes freely with window size | Changes freely |

The device rows are not in the current HIG edition (they come from earlier editions' device tables); verify against the device when it matters, and never hard-code them.

Rules:
- **Decide layout by size class, never by device idiom or orientation.** Idiom and orientation say nothing about the space you actually have.
- **Design for every combination.** A layout tuned only for iPhone landscape (regular width, compact height) wastes iPad's height; one tuned only for compact portrait leaves empty space when an iPad window grows to regular width.
- **Keep functionality identical across size classes;** change only how much is visible. Typical moves: tab bar becomes a sidebar at regular width (`TabView` with `.sidebarAdaptable`, see the navigation reference), overflow-menu items come out into the toolbar, a split view collapses into a stack.
- **Keep the idiom recognizable while resizing:** an iPad app stays an iPad app at narrow widths.
- **iPad multitasking (iPadOS 26):** people choose full-screen apps (switch with the app switcher) or windowed apps (freely resizable, overlapping, remembered size and position). Your app gets no signal about which mode people chose, so it must lay out well at any width. Support multiple windows; consider a pinch or similar gesture to open content in a new window.
- **Landscape:** iPhone users rotate freely, so support both orientations unless the content dictates one (a game, a camera). In landscape, the side safe-area insets grow to clear the sensor housing; keep content inside them (not in HIG).

<!-- HIG: layout, multitasking, windows, split-views, designing-for-ios -->

## Touch targets and spacing

| Platform | Default control size | Minimum control size |
|---|---|---|
| iOS, iPadOS | 44×44 pt | 28×28 pt |

- **Give every tappable element a hit region of at least 44×44 pt,** even when the visible glyph is smaller. The 28×28 pt minimum is for the visible control in dense layouts; extend its hit area to 44×44 pt with padding or `contentShape(_:)`.
- **Spacing matters as much as size:** about **12 pt** of padding around elements with a bezel, about **24 pt** around the visible edges of borderless elements, so people don't hit the neighbor.
- iPad pointer and keyboard don't relax these numbers: the same layout must work by touch.

<!-- HIG: accessibility, buttons -->

## Typography and Dynamic Type

**Fonts.** SF Pro is the system font on iOS and iPadOS; New York (serif) is also available. Both are variable fonts with dynamic optical sizes (no need to pick Text or Display cuts), weights Ultralight to Black, and SF widths Condensed to Expanded. Rounded variants exist. Access them through `Font.Design` (`.default`, `.serif`, `.rounded`, `.monospaced`); never embed the system fonts.

**Sizes.** Default **17 pt**, minimum **11 pt**, for system and custom fonts. Thin custom fonts need more than the minimum. Prefer Regular, Medium, Semibold or Bold; avoid Ultralight, Thin and Light, especially small.

**Text styles at the default size (Large)**

| Style | SwiftUI | UIKit `UIFont.TextStyle` | Weight | Size (pt) | Leading (pt) | Emphasized |
|---|---|---|---|---|---|---|
| Large Title | `.largeTitle` | `.largeTitle` | Regular | 34 | 41 | Bold |
| Title 1 | `.title` | `.title1` | Regular | 28 | 34 | Bold |
| Title 2 | `.title2` | `.title2` | Regular | 22 | 28 | Bold |
| Title 3 | `.title3` | `.title3` | Regular | 20 | 25 | Semibold |
| Headline | `.headline` | `.headline` | Semibold | 17 | 22 | Semibold |
| Body | `.body` | `.body` | Regular | 17 | 22 | Semibold |
| Callout | `.callout` | `.callout` | Regular | 16 | 21 | Semibold |
| Subhead | `.subheadline` | `.subheadline` | Regular | 15 | 20 | Semibold |
| Footnote | `.footnote` | `.footnote` | Regular | 13 | 18 | Semibold |
| Caption 1 | `.caption` | `.caption1` | Regular | 12 | 16 | Semibold |
| Caption 2 | `.caption2` | `.caption2` | Regular | 11 | 13 | Semibold |

Emphasized weight comes from the bold symbolic trait: `.bold()` in SwiftUI, `traitBold` on `UIFontDescriptor` in UIKit.

**All Dynamic Type sizes, size/leading in pt** (weights as above at every size; values assume 144 ppi @2x and 216 ppi @3x)

| Style | xS | S | M | L (default) | xL | xxL | xxxL | AX1 | AX2 | AX3 | AX4 | AX5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Large Title | 31/38 | 32/39 | 33/40 | 34/41 | 36/43 | 38/46 | 40/48 | 44/52 | 48/57 | 52/61 | 56/66 | 60/70 |
| Title 1 | 25/31 | 26/32 | 27/33 | 28/34 | 30/37 | 32/39 | 34/41 | 38/46 | 43/51 | 48/57 | 53/62 | 58/68 |
| Title 2 | 19/24 | 20/25 | 21/26 | 22/28 | 24/30 | 26/32 | 28/34 | 34/41 | 39/47 | 44/52 | 50/59 | 56/66 |
| Title 3 | 17/22 | 18/23 | 19/24 | 20/25 | 22/28 | 24/30 | 26/32 | 31/38 | 37/44 | 43/51 | 49/58 | 55/65 |
| Headline | 14/19 | 15/20 | 16/21 | 17/22 | 19/24 | 21/26 | 23/29 | 28/34 | 33/40 | 40/48 | 47/56 | 53/62 |
| Body | 14/19 | 15/20 | 16/21 | 17/22 | 19/24 | 21/26 | 23/29 | 28/34 | 33/40 | 40/48 | 47/56 | 53/62 |
| Callout | 13/18 | 14/19 | 15/20 | 16/21 | 18/23 | 20/25 | 22/28 | 26/32 | 32/39 | 38/46 | 44/52 | 51/60 |
| Subhead | 12/16 | 13/18 | 14/19 | 15/20 | 17/22 | 19/24 | 21/28 | 25/31 | 30/37 | 36/43 | 42/50 | 49/58 |
| Footnote | 12/16 | 12/16 | 12/16 | 13/18 | 15/20 | 17/22 | 19/24 | 23/29 | 27/33 | 33/40 | 38/46 | 44/52 |
| Caption 1 | 11/13 | 11/13 | 11/13 | 12/16 | 14/19 | 16/21 | 18/23 | 22/28 | 26/32 | 32/39 | 37/44 | 43/51 |
| Caption 2 | 11/13 | 11/13 | 11/13 | 11/13 | 13/18 | 15/20 | 17/22 | 20/25 | 24/30 | 29/35 | 34/41 | 40/48 |

Range: Body runs 14 pt (xS) to 23 pt (xxxL) in standard sizes and up to 53 pt at AX5 (more than 3× the default). AX1–AX5 appear only when people turn on Larger Accessibility Text Sizes. Size names in code: SwiftUI `DynamicTypeSize` `.xSmall`…`.xxxLarge`, `.accessibility1`…`.accessibility5`; UIKit `UIContentSizeCategory` `.extraSmall`…`.extraExtraExtraLarge`, `.accessibilityMedium` (AX1) … `.accessibilityExtraExtraExtraLarge` (AX5).

**Supporting Dynamic Type**
- **Use text styles everywhere** (`.font(.body)`; UIKit `UIFont.preferredFont(forTextStyle:)` with `adjustsFontForContentSizeCategory = true`). That gives hierarchy, Dynamic Type and Bold Text for free.
- **Custom fonts must scale too:** `Font.custom(_:size:relativeTo:)`; UIKit `UIFontMetrics(forTextStyle:).scaledFont(for:)`. Scale related spacing and image sizes with `@ScaledMetric` (UIKit `UIFontMetrics.scaledValue(for:)`). Custom fonts must also honor Bold Text.
- **No truncation as text grows:** show as much useful text at AX5 as at xxxL. Let labels wrap (`lineLimit(nil)`, UIKit `numberOfLines = 0`). Truncate in scrolling content only if people can open the full text elsewhere.
- **Reflow at accessibility sizes:** when `dynamicTypeSize.isAccessibilitySize` (UIKit `UIContentSizeCategory.isAccessibilityCategory`) is true, stack inline items (glyphs, timestamps, values) below the text instead of beside it, reduce column counts, and let rows grow. `ViewThatFits` or switching `HStack` to `VStack` are the usual tools.
- **Scale meaningful icons with text.** SF Symbols do this automatically; custom icons need scaled sizes.
- **Keep the hierarchy stable:** primary elements stay near the top at every size, and relative size differences between levels survive.
- **Prioritize what grows.** People enlarge text to read content, not chrome: tab titles and transient values (hit damage in a game) need not grow as much as body content.
- **Limit the range only with a reason.** `.dynamicTypeSize(...DynamicTypeSize.accessibility2)` (UIKit `maximumContentSizeCategory` / `minimumContentSizeCategory`) is justified for space-constrained chrome that the system itself caps (bar titles, tab labels, badges); never cap body content, and never cap the whole app.
- **Test** with Settings > Accessibility > Display & Text Size > Larger Text, Larger Accessibility Text Sizes on, at the largest size. Xcode previews and the Environment Overrides panel speed this up (not in HIG).
- **Leading:** use loose leading (`Font.leading(.loose)`) for wide columns or long passages and tight leading for constrained rows, but never tight leading for three or more lines.
- **Typefaces:** keep to as few as possible. A brand font works for headlines; keep system fonts for body and captions, which are tuned for small sizes.

**Tracking for mockups.** A running app adjusts tracking automatically; mockups in design tools may need it set by hand. Values in 1/1000 em by point size (points = size × value / 1000):
- **SF Pro:** 6 +41, 7 +34, 8 +26, 9 +19, 10 +12, 11 +6, 12 0, 13 -6, 14 -11, 15 -16, 16 -20, 17 -26, 18 -25, 19 -24, 20 -23, 21 -18, 22 -12, 23 -4, 24 +3, 25 +6, 26 +8, 27 +11, 28 +14, 29 +14, 30 +14, 31 +13, 32 +13, 33 +12, 34 +12, 35 +11, 36–40 +10, 41–43 +9, 44–48 +8, 49–51 +7, 52–56 +6, 58 +5, 60–64 +4, 66 +3, 68–72 +2, 76 +1, 80–96 0.
- **SF Pro Rounded:** 6 +87, 7 +80, 8 +72, 9 +65, 10 +58, 11 +52, 12 +46, 13 +40, 14 +35, 15 +30, 16 +26, 17 +22, 18 +21, 19 +20, 20 +18, 21 +17, 22–23 +16, 24 +15, 25–27 +14, 28–29 +13, 30–34 +12, 35–36 +11, 37–42 +10, 43 +9, 44–49 +8, 50 +7, 51–56 +6, 58–62 +4, 64 +3, 66–72 +2, 76 +1, 80–96 0.
- **New York:** 6 +40, 7 +32, 8 +25, 9 +20, 10 +16, 11 +11, 12 +6, 13 +4, 14 +2, 15 0, 16 -2, 17 -4, 18 -6, 19 -8, 20–22 -10, 23–25 -11, 26–30 -12, 31–33 -13, 34–52 -14, 54–66 -15, 70–160 -16, 180–200 -17, 220–260 -18.

<!-- HIG: typography, layout, accessibility, branding -->

## Color

**Rules**
- **One meaning per color.** If the brand color marks interactivity, don't also use it on static text.
- **Every color needs four variants:** light, dark, and an increased-contrast version of each. System colors already have them. For custom colors, add a Color Set in the asset catalog with Any/Dark appearances and High Contrast variants. Supply light and dark even if the app ships in one appearance, because Liquid Glass adapts between them.
- **Don't hard-code system color values.** The values below are for design files; they change between releases. Use `Color` / `UIColor` APIs.
- **Don't repurpose semantic colors** (no `separator` as text color, no `secondaryLabel` as a background).
- **Never rely on color alone** for status, interactivity or essential information; add a label, shape or symbol. Red–green and blue–orange pairs are the usual problem pairs.
- **Test under bright sun and dim light** and on True Tone displays. Reading, photo, video and game apps can set `UIWhitePointAdaptivityStyle` in Info.plist.
- Consider cultural meaning (red is danger in some cultures, positive in others).
- **Letting people pick colors:** use the system `ColorPicker` (UIKit `UIColorPickerViewController`).

**Backgrounds (iOS dynamic colors).** Two sets, each primary/secondary/tertiary: primary for the overall view, secondary for groups inside it, tertiary for groups inside those.

| Context | Primary | Secondary | Tertiary |
|---|---|---|---|
| Plain lists and most screens | `systemBackground` | `secondarySystemBackground` | `tertiarySystemBackground` |
| Grouped (inset grouped lists, forms, Settings-style) | `systemGroupedBackground` | `secondarySystemGroupedBackground` | `tertiarySystemGroupedBackground` |

SwiftUI: `Color(.systemBackground)` etc., or let `List`/`Form` styles and `.background` pick them. In Dark Mode each has a base and an elevated version (see [Dark Mode](#dark-mode)).

**Foreground**

| Color | Use for | UIKit / SwiftUI |
|---|---|---|
| Label | Primary text | `label` / `.primary` |
| Secondary label | Secondary text (subtitles) | `secondaryLabel` / `.secondary` |
| Tertiary label | Tertiary text | `tertiaryLabel` / `.tertiary` |
| Quaternary label | Lowest-priority text (watermarks) | `quaternaryLabel` / `.quaternary` |
| Placeholder text | Placeholders in fields and text views | `placeholderText` |
| Separator | Hairline that lets content show through | `separator` / `.separator` |
| Opaque separator | Hairline that hides what's under it | `opaqueSeparator` |
| Link | Text that acts as a link | `link` |
| Fills (not in HIG table) | Thin and medium shapes, large shapes, input fields | `systemFill`, `secondarySystemFill`, `tertiarySystemFill`, `quaternarySystemFill` / `.fill` |

**System colors** (SwiftUI `Color.red` etc.; UIKit `UIColor.systemRed` etc.), RGB

| Name | Light | Dark | Increased contrast light | Increased contrast dark |
|---|---|---|---|---|
| Red | 255,56,60 | 255,66,69 | 233,21,45 | 255,97,101 |
| Orange | 255,141,40 | 255,146,48 | 197,83,0 | 255,160,86 |
| Yellow | 255,204,0 | 255,214,0 | 161,106,0 | 254,223,67 |
| Green | 52,199,89 | 48,209,88 | 0,137,50 | 74,217,104 |
| Mint | 0,200,179 | 0,218,195 | 0,133,117 | 84,223,203 |
| Teal | 0,195,208 | 0,210,224 | 0,129,152 | 59,221,236 |
| Cyan | 0,192,232 | 60,211,254 | 0,126,174 | 109,217,255 |
| Blue | 0,136,255 | 0,145,255 | 30,110,244 | 92,184,255 |
| Indigo | 97,85,245 | 109,124,255 | 86,74,222 | 167,170,255 |
| Purple | 203,48,224 | 219,52,242 | 176,47,194 | 234,141,255 |
| Pink | 255,45,85 | 255,55,95 | 231,18,77 | 255,138,196 |
| Brown | 172,127,94 | 183,138,102 | 149,109,81 | 219,166,121 |

**System grays** (UIKit; SwiftUI `Color.gray` equals `systemGray`), RGB

| Name | Light | Dark | Increased contrast light | Increased contrast dark |
|---|---|---|---|---|
| `systemGray` | 142,142,147 | 142,142,147 | 108,108,112 | 174,174,178 |
| `systemGray2` | 174,174,178 | 99,99,102 | 142,142,147 | 124,124,128 |
| `systemGray3` | 199,199,204 | 72,72,74 | 174,174,178 | 84,84,86 |
| `systemGray4` | 209,209,214 | 58,58,60 | 188,188,192 | 68,68,70 |
| `systemGray5` | 229,229,234 | 44,44,46 | 216,216,220 | 54,54,56 |
| `systemGray6` | 242,242,247 | 28,28,30 | 235,235,240 | 36,36,38 |

**Accent (tint) color.** Set the app accent color in the asset catalog (`AccentColor`) or with `.tint(_:)` (UIKit `tintColor`). Use it sparingly: primary actions, selected tab icon, unread badges, status. In apps with colorful content, keep tab bars and toolbars monochrome or pick an accent clearly distinct from the content; in mostly monochrome apps the brand color makes a good accent. Prefer moving brand color into the content layer, where it scrolls under glass and tints it naturally.

**Liquid Glass color.** Glass has no color of its own; it takes color from what's behind it. Small glass (tab bars, toolbars) flips between light and dark with the content beneath, and its symbols and text stay monochrome. Large glass (sidebars) is more opaque. Tint glass only for emphasis (one primary action, a status), and tint the background, not the symbol or label, as prominent buttons such as Done do (`.buttonStyle(.glassProminent)`, `Glass.tint(_:)`). Never tint several controls in one bar. Make sure the resting state (top of a scroll view) has no similar colors under the controls.

**Wide color.** Attach color profiles to images. sRGB is accurate on most displays; for richer images use Display P3 at 16 bits per channel, exported as PNG (design it on a wide-color display). If two P3 colors become indistinguishable or gradients clip on sRGB, supply per-gamut variants in the asset catalog.

<!-- HIG: color, materials, branding -->

## Dark Mode

- **Respect the system setting. Don't offer an in-app appearance toggle** unless there is a real reason: it means two settings to manage, and an app that ignores the system choice looks broken. Exception: an immersive media viewer may stay permanently dark so the UI recedes (`.preferredColorScheme(.dark)`, UIKit `overrideUserInterfaceStyle`).
- **Look good in both appearances,** including Auto, which can switch while the app is running.
- **Base and elevated backgrounds:** in Dark Mode the system uses dimmer *base* backgrounds for content that recedes and brighter *elevated* ones for content in front: sheets, popovers, other modal views, and the separation between apps in multitasking and between windows. Use system backgrounds so this happens automatically (`UITraitCollection.userInterfaceLevel` is `.elevated` there). A custom background color hides these distinctions.
- **Dark colors are not inversions;** some flip, some don't. Use semantic colors (`label`, `separator`, the background sets) or Color Sets with both variants; never hard-code.
- **Contrast:** at least **4.5:1** in both appearances; aim for **7:1** for custom foreground/background pairs, especially small text.
- **Test** Dark Mode with Increase Contrast and Reduce Transparency, separately and together: dark text on dark backgrounds can lose contrast.
- **Images:** prefer SF Symbols (they adapt). Make separate light and dark assets when one asset doesn't work in both (a full moon needs an outline on light; an oil drop needs an edge on dark), combined under one name in the asset catalog. Slightly darken content images with white backgrounds so they don't glow.
- **Text:** use the four label colors and system text views and fields; they handle vibrancy and contrast for you.

<!-- HIG: dark-mode, color -->

## Liquid Glass and materials

Two layers:
- **Functional layer, Liquid Glass:** floats above content and holds navigation and controls. On iOS: tab bars, toolbars and navigation bars, sidebars (iPad), sheets, popovers, menus, alerts, the keyboard's accessory bar, floating and prominent buttons. System components adopt it automatically.
- **Content layer, standard materials or opaque colors:** lists, cards, backgrounds, media. **Never Liquid Glass.** Exception: sliders and toggles take on glass only while being dragged.

Rules:
- **Custom glass sparingly:** `glassEffect(_:in:)` (UIKit `UIGlassEffect` in a `UIVisualEffectView`) only on the few most important custom controls; group nearby glass elements in a `GlassEffectContainer` so they render and morph together. Glass everywhere distracts from content.
- **Regular vs clear:** `Glass.regular` (default; blurs and adjusts luminosity) for anything with text or over busy content: alerts, sidebars, popovers. `Glass.clear` (highly translucent) only over rich media such as photos and video. Under clear glass on bright media, add a **35% opacity** dark dimming layer; skip it on dark media or with AVKit playback controls, which dim on their own. `Glass.interactive(_:)` makes custom glass react to touch.
- **Scroll edge effects, not bars:** where content scrolls under floating controls (toolbars, the status bar, pinned headers), a scroll edge effect blurs and fades the content. Use the default automatic style (`scrollEdgeEffectStyle(_:for:)`, `UIScrollEdgeEffect`); it gives a more opaque *hard* edge for top bars with many controls, text outside glass, or pinned table headers. The *soft* style (variable blur) needs careful legibility testing. One effect per view; in iPad split views each pane may have its own, at matching heights. They are not decoration: use them only behind floating UI.
- **Glass responds to settings:** the user's chosen Liquid Glass look, Reduce Transparency and Increase Contrast all change it. Test each.
- Glass reacts more strongly to direct touch than to a trackpad; don't fight that.

**Standard materials (content layer).** iOS offers four: `.ultraThinMaterial`, `.thinMaterial`, `.regularMaterial` (default), `.thickMaterial` (SwiftUI `Material`; UIKit `UIBlurEffect` styles). Thicker is more opaque and better for text and fine detail; thinner keeps more context visible. Choose by purpose, never by the tint it seems to give, since system settings change the result.

**Vibrancy on materials** (`UIVibrancyEffectStyle`; SwiftUI applies vibrancy to hierarchical styles on materials):
- Labels: `.label` (default, highest contrast), `.secondaryLabel`, `.tertiaryLabel`, `.quaternaryLabel`. Don't use quaternary on thin or ultra-thin materials: contrast is too low.
- Fills: `.fill` (default), `.secondaryFill`, `.tertiaryFill`, on any material.
- Separator: one `.separator` style that works on all materials.
- Put system label/fill colors on materials, not fixed grays.

Avoid:
- Glass on list rows, cards or the app background.
- Solid or semi-opaque bars behind tab bars and toolbars.
- Clear glass over plain UI.
- Tinting every toolbar or tab bar item.
- Stacking several custom glass controls without a container.

<!-- HIG: materials, color, layout, scroll-views, status-bars, virtual-keyboards -->

## Images and interface icons

**Scale factors:** iPhone **@2x and @3x**; iPad **@2x**. Design bitmaps at @1x, then scale up; put vector control points on whole values so they stay on the pixel grid at 2x and 3x.

| Image type | Format |
|---|---|
| Bitmap or raster | De-interlaced PNG |
| PNG that doesn't need 24-bit color | 8-bit palette |
| Photos | JPEG (optimized) or HEIC |
| Stereo or spatial photos | Stereo HEIC |
| Flat icons, interface icons, flat artwork | PDF or SVG (vector, scales automatically) |

- Embed a color profile in every image; test on real devices for pixelation and stretching.
- **Interface icons:** prefer SF Symbols (see apple-hig-core for symbol rendering modes, weights and animation). For custom icons: one simple familiar metaphor, consistent size, detail, stroke weight and perspective across the set; match the weight of adjacent text; pad asymmetric icons for optical centering; ship as vector (PDF/SVG) or as a custom SF Symbol; give each an accessibility label.
- No selected-state variant is needed for icons in tab bars, toolbars and buttons; the system draws selection. Tab bar icons: prefer filled symbols.
- Don't show replicas of Apple hardware except the official Design Resources images or the matching SF Symbols.

<!-- HIG: images, icons, dark-mode, tab-bars -->

## App icons

| Property | iOS / iPadOS value |
|---|---|
| Canvas | **1024×1024 px**, square |
| Final shape | Rounded rectangle; the system masks the corners to match the device and UI curvature |
| Structure | Background layer plus one or more foreground layers; the system adds Liquid Glass (specular highlights, refraction, translucency) |
| Appearances | Default, dark, clear light, clear dark, tinted light, tinted dark (people choose on the Home Screen) |
| Tool | Icon Composer (ships with Xcode): set background, place layers, tune glass, annotate default/dark/mono variants, preview across versions, export |
| Color spaces | sRGB, Gray Gamma 2.2, Display P3 |
| Smaller sizes | Generated by the system (Settings, notifications, Spotlight) |

- **Provide square, unmasked layers.** Pre-rounded corners break the specular edge and look jagged. Keep primary content centered so masking never clips it; use the grids in Apple's production templates.
- **Prefer the layered Icon Composer file.** A flat PNG still works: the system tries to split it into foreground and background, applies glass only to large simple shapes, and skips text and thin lines.
- **Layers:** crisp edges (no feathering), varied opacity for depth, a solid or gradient background (made in Icon Composer; an imported background must be full-bleed and opaque), vector artwork (SVG/PDF) with text converted to outlines, PNG for mesh gradients and raster art.
- **Design:** one simple idea in a few filled, overlapping shapes; no photos, screenshots or copies of UI controls; no very thin lines or sharp corners; text only if essential to the brand (no "Play", "New", platform names).
- **No baked-in effects:** the system adds highlights, shadows, bevels, blur and glow dynamically. Group layers in Icon Composer when an effect should apply to several at once.
- **Appearances:** keep the same features in every appearance (don't swap elements). Base the dark icon on the light one with complementary, not glaring, colors; colored backgrounds give the most contrast in dark. Dark is more subdued, clear and tinted more so; the icon must stay recognizable in all of them. The system generates any variant you omit.
- **Alternate icons** (people pick one in your app's settings; `UIApplication.setAlternateIconName(_:completionHandler:)`, check `supportsAlternateIcons`) each need their own dark, clear and tinted variants, must stay clearly yours, and go through App Review.
- Keep the icon consistent across every platform the app ships on. No Apple hardware replicas.

<!-- HIG: app-icons -->

## Motion

- **Prefer system transitions and components.** Navigation push/pop, sheet presentation, tab switches and glass morphing come with tuned, interruptible motion that adapts to accessibility settings and input type. For custom continuity between a thumbnail and its detail, use the zoom transition: `matchedTransitionSource(id:in:)` plus `navigationTransition(.zoom(sourceID:in:))` (not in HIG).
- **Motion must have a purpose** and never be the only carrier of information; pair it with haptics or sound where it matters.
- **Feedback motion follows the gesture:** a view revealed by sliding down is dismissed by sliding up, not sideways. Keep feedback brief and precise.
- **Don't animate frequent interactions** in custom elements; standard controls already animate subtly.
- **Make motion interruptible:** never make people wait for an animation to finish before acting, especially repeated ones (SwiftUI animations are interruptible by default; UIKit `UIViewPropertyAnimator`).
- **Animated SF Symbols** (`symbolEffect(_:options:value:)`) for state changes where helpful (details in apple-hig-core).
- **Games:** hold a steady 30–60 fps with good defaults on each device; consider offering a power-saving mode.
- **Reduce Motion** (`@Environment(\.accessibilityReduceMotion)`, `UIAccessibility.isReduceMotionEnabled`): cut automatic and repeating animation, zooming, scaling and peripheral motion. Tighten springs (less bounce), track gestures directly, avoid animating z-axis depth, replace x/y/z slides with cross-fades (`UIAccessibility.prefersCrossFadeTransitions`), and don't animate into or out of blur.
- Be careful with fast or blinking animation (can trigger dizziness or seizures). Video players should honor Dim Flashing Lights.

<!-- HIG: motion, accessibility -->

## Accessibility settings and numbers

General principles (VoiceOver, Voice Control, Switch Control, Full Keyboard Access, labeling) live in apple-hig-core. The iOS numbers and settings to design for:

| Setting or rule | iOS / iPadOS requirement | API to read or honor |
|---|---|---|
| Text enlargement | Support at least **200%** enlargement, ideally via Dynamic Type | `dynamicTypeSize`, `UIContentSizeCategory` |
| Larger Text (Larger Accessibility Text Sizes) | Layout works at AX5 (Body 53 pt) | See [Typography](#typography-and-dynamic-type) |
| Default / minimum text | **17 pt / 11 pt** | Text styles |
| Contrast, text up to 17 pt | **4.5:1** minimum (WCAG AA, used by Accessibility Inspector) | |
| Contrast, text 18 pt and up, or bold at any size | **3:1** minimum | |
| Increase Contrast | If defaults miss the minimums, provide a higher-contrast scheme when it's on; check light and dark | `colorSchemeContrast`, High Contrast color variants |
| Touch targets | **44×44 pt** default, **28×28 pt** minimum visible size | |
| Spacing | **12 pt** around bezeled elements, **24 pt** around borderless ones | |
| Bold Text | System fonts handle it; custom fonts must switch to a heavier weight | `legibilityWeight`, `UIAccessibility.isBoldTextEnabled` |
| Button Shapes | Borderless text buttons must show a shape or underline when it's on (not in HIG) | `accessibilityShowButtonShapes`, `UIAccessibility.buttonShapesEnabled` |
| Smart Invert | Mark photos, video and artwork so they don't invert (not in HIG) | `accessibilityIgnoresInvertColors(_:)`, UIKit `accessibilityIgnoresInvertColors` |
| Reduce Transparency | Glass and materials become more opaque; check custom ones | `accessibilityReduceTransparency` |
| Differentiate Without Color | Add shapes or labels wherever color carries meaning | `accessibilityDifferentiateWithoutColor` |
| Reduce Motion | See [Motion](#motion) | `accessibilityReduceMotion` |
| Assistive Access | Streamlined mode: keep only core features, one step per screen, confirm hard-to-undo actions twice | Assistive Access APIs |

Also:
- Prefer system colors: their accessible variants follow Increase Contrast and appearance automatically.
- Offer an on-screen alternative to every gesture (a button next to swipe-to-dismiss); avoid custom multi-finger gestures for frequent actions.
- Avoid timed auto-dismissing UI; prefer explicit dismissal.
- Don't autoplay audio or video without visible controls; respect `UIAccessibility.isVideoAutoplayEnabled`.
- Pair audio cues with haptics; iOS also offers Music Haptics and Audio Graphs. Provide captions, subtitles, audio descriptions or transcripts for media.
- Audit with Accessibility Inspector, and declare support with Accessibility Nutrition Labels in App Store Connect.

<!-- HIG: accessibility, typography, dark-mode -->

## Right to left

System components flip automatically in RTL (Arabic, Hebrew). With leading/trailing constraints and standard views, little work remains. The iOS-relevant rules (full inclusion and localization guidance in apple-hig-core):
- Align one- and two-line text with the interface direction; align paragraphs (three or more lines) by their own language. Use one alignment for every item in a list.
- Never reverse the digits within a number (phone, card, "541"). Do reverse the order of numerals along progress bars, sliders and ratings, and flip those controls.
- Flip navigation controls (Back points right in RTL) and next/previous; keep controls that mean a physical direction ("to the right") unflipped.
- Don't flip photos, illustrations, logos, checkmarks or real-world objects (clocks, right-handed tools); do flip icons that show text or forward/backward motion. SF Symbols include RTL and localized variants. SwiftUI `flipsForRightToLeftLayoutDirection(_:)`, UIKit `imageFlippedForRightToLeftLayoutDirection()`.
- Reverse the order of images whose order means something (chronological, ranked).
- Next to all-caps Latin text, set Arabic or Hebrew about **2 pt** larger for visual balance.

<!-- HIG: right-to-left -->

## Branding

- Brand through voice, accent color, an optional custom font for headlines, and the content itself, not through logos on every screen.
- Use the accent color for primary actions and status only (selected tab icon, unread badges); move brand color into the content layer where glass picks it up.
- A custom font must be legible at every size and support Dynamic Type and Bold Text; keep system fonts for body and captions.
- Customize familiar components without changing their size, placement or behavior. Keep standard navigation, modality and symbols.
- **No branding on the launch screen;** it disappears too fast. Put brand moments in onboarding if needed.
- No Apple trademarks in the app name or images.

<!-- HIG: branding -->
