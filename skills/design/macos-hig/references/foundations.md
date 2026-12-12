# Visual foundations for macOS

Look-up sheet for the visual layer of a Mac app (macOS 26, Liquid Glass): materials, layout, type, color, Dark Mode, symbols, icons, motion, wording, accessibility and the Mac-relevant parts of privacy. Use it while choosing values or writing SwiftUI/AppKit/CSS. Numbers come from the HIG. Lines marked "(not in HIG)" are practical additions, so treat them as conventions and not as spec.

## Contents
- [Principles in one screen](#principles-in-one-screen)
- [Liquid Glass and materials](#liquid-glass-and-materials)
- [Layout](#layout)
- [Typography](#typography)
- [Color](#color)
- [Dark Mode and desktop tinting](#dark-mode-and-desktop-tinting)
- [Images and resolution](#images-and-resolution)
- [SF Symbols and interface icons](#sf-symbols-and-interface-icons)
- [App icons and document icons](#app-icons-and-document-icons)
- [Motion](#motion)
- [Writing and capitalization](#writing-and-capitalization)
- [Branding](#branding)
- [Accessibility](#accessibility)
- [Inclusion and right-to-left](#inclusion-and-right-to-left)
- [Privacy on the Mac](#privacy-on-the-mac)

## Principles in one screen
<!-- HIG: design-principles -->
Apple names eight principles. Use them to break ties between design options:
- **Purpose** (make the core features excellent and don't re-create existing solutions) and **Simplicity** (simple is not minimal; every element earns its place; use the fewest words and a clear hierarchy).
- **Agency**: get people straight to their content, let them skip guided flows, and make actions reversible (undo) so people feel safe exploring. **Responsibility**: explain why you ask for permission, collect only what you need, and protect it.
- **Familiarity** (known patterns used consistently, clear feedback) and **Flexibility** (every input: keyboard, pointer, trackpad, touch, voice; stable control positions as windows resize; full care for the Mac version).
- **Craft** (deliberate visuals, motion, wording and sound; prototype and test in real use) and **Delight** (choose the emotion you want; never decoration that gets in the way of the task).

## Liquid Glass and materials
<!-- HIG: materials -->
General rules: apple-hig-core, `references/materials-and-liquid-glass.md`.

**Standard materials on macOS**
- AppKit: `NSVisualEffectView` with a `.material`. The named purposes are `.titlebar`, `.selection`, `.menu`, `.popover`, `.sidebar`, `.headerView`, `.sheet`, `.windowBackground`, `.hudWindow`, `.fullScreenUI`, `.toolTip`, `.contentBackground`, `.underWindowBackground` and `.underPageBackground`. (The HIG links the enum without listing it. These are the AppKit cases.) SwiftUI: `Material` (`.ultraThin`, `.thin`, `.regular`, `.thick`) through `.background(.regularMaterial)`.
- **Blending modes** (`NSVisualEffectView.BlendingMode`): `.behindWindow` blurs the desktop and other windows behind yours, as sidebars do. `.withinWindow` blurs your own content behind the view, as title bars and overlays do.
- **Allow vibrancy deliberately in custom views.** System controls apply it depending on context. Test where vibrancy helps.
- Inactive windows drop vibrancy and look subdued. Don't fight that state.

## Layout
<!-- HIG: layout, windows, going-full-screen, accessibility -->
**Hierarchy**
- Put the most important items at the **top and leading edge**: reading order runs top to bottom, leading to trailing. Use leading/trailing, never left/right, so RTL layouts flip for free.
- Align elements so they're easy to scan. Indent to show subordination; people read aligned items as related.
- Group related items with negative space, container shapes or separators.
- Use progressive disclosure: disclosure triangles, menus, nested views. Don't show every option at once.

**Adaptivity**
- Mac windows resize freely, can be very wide and short or tall and narrow, and can move between displays. Build with SwiftUI layout or Auto Layout, and respect safe areas, margins and layout guides (`SafeAreaRegions`, `NSLayoutGuide`).
- Keep functionality the same at every size. Only change *how much* is visible: collapse a sidebar, move items into an overflow menu.
- Scale background artwork to **fill** the window without distorting its aspect ratio. Expect artwork to extend past a "standard" viewport.
- iPhone and iPad apps running on a Mac (including iPhone Mirroring) get freely resizable size classes. Lay them out by size class, never by device or orientation.
- Window sizing: the HIG gives **no numeric default window size for macOS**. (The 1280×720 pt in the windows page is visionOS.) Pick an initial size that fits the content without big empty areas. Set reasonable minimum sizes so controls never overlap or clip, and keep split-view dividers visible. The system remembers window size and position, so don't fight state restoration.

**Mac-specific placement**
- **Keep controls and critical information out of the bottom of a window.** People often drag windows partly below the screen edge. A bottom bar may only show small, related status, like Finder's item count.
- **Keep content out from behind the camera housing** at the top center of some Mac displays. Use the system full-screen mode (`toggleFullScreen(_:)`), which avoids the housing automatically. The Info.plist key `NSPrefersDisplaySafeAreaCompatibilityMode` opts into compatibility mode.
- Don't build custom window frames or traffic-light controls. Copies that don't match the system exactly make the app feel broken.

**Spacing**
- Leave about **12 pt** of padding around elements that have a bezel and about **24 pt** around the visible edges of borderless elements, so people don't hit the wrong control.
- Default control size is **28×28 pt** and the minimum is **20×20 pt** (see [Accessibility](#accessibility)).
- The HIG publishes no fixed macOS window-margin grid. Use system layout guides and standard control spacing (SwiftUI default padding, `NSStackView` defaults) instead of inventing values.

Avoid:
- Laying out by device type.
- Hiding features at small sizes.
- Primary actions in bottom bars.
- Content under the camera housing.
- Letterboxed artwork.

## Typography
<!-- HIG: typography, accessibility -->
**Fonts**
- **SF Pro** is the macOS system font. SF also comes in Compact, Mono, Rounded, Arabic, Armenian, Georgian and Hebrew variants. **New York** (serif) is officially listed for Mac Catalyst apps on macOS. Use `Font.Design.default` / `.serif` / `.rounded` / `.monospaced`. Never embed the system fonts in your app.
- The system fonts are variable, with **dynamic optical sizes**: Text and Display merge into one continuous design. They run from Ultralight to Black, and SF adds Condensed through Expanded widths. In mockups you may need to set tracking by hand (table below). In a running app, tracking is automatic.
- **macOS does not support Dynamic Type.** Text styles still give you hierarchy and consistency, but they don't scale with a system slider the way they do on iOS.

**Sizes:** the macOS default is **13 pt** and the minimum is **10 pt**, for both system and custom fonts (iOS uses 17 pt and 11 pt). Thin custom fonts need sizes larger than the minimum. Prefer Regular, Medium, Semibold or Bold, and avoid Ultralight, Thin and Light, especially at small sizes.

**macOS built-in text styles** (SwiftUI `.font(.body)` etc.; AppKit `NSFont.preferredFont(forTextStyle:)`)

| Text style | SwiftUI | Weight | Size (pt) | Line height (pt) | Emphasized weight |
|---|---|---|---|---|---|
| Large Title | `.largeTitle` | Regular | 26 | 32 | Bold |
| Title 1 | `.title` | Regular | 22 | 26 | Bold |
| Title 2 | `.title2` | Regular | 17 | 22 | Bold |
| Title 3 | `.title3` | Regular | 15 | 20 | Semibold |
| Headline | `.headline` | **Bold** | 13 | 16 | Heavy |
| Body | `.body` | Regular | 13 | 16 | Semibold |
| Callout | `.callout` | Regular | 12 | 15 | Semibold |
| Subheadline | `.subheadline` | Regular | 11 | 14 | Semibold |
| Footnote | `.footnote` | Regular | 10 | 13 | Semibold |
| Caption 1 | `.caption` | Regular | 10 | 13 | Medium |
| Caption 2 | `.caption2` | **Medium** | 10 | 13 | Semibold |

Values are for @2x (144 ppi) designs. "Emphasized" is what `.bold()` or the bold symbolic trait produces. For CSS mockups, set the stack to `-apple-system, BlinkMacSystemFont` and base the body at 13px/16px (not in HIG).

**Hierarchy rules**
- Show hierarchy through weight, size and color (`.secondary`, `secondaryLabelColor`). Use as few typefaces as possible.
- Adjust styles with symbolic traits instead of inventing new sizes: bold, or loose/tight leading through `Font.leading(_:)`. Use loose leading for wide columns and long text. Tight leading fits constrained rows, but never use it for text of 3 or more lines.
- A custom brand font works best for headlines. Keep body text and captions in the system font. Custom fonts must also honor Bold Text and other accessibility settings.

**Tabular digits**
- Use monospaced digits for values that update in place or line up in columns (timers, counters, prices, table number columns): SwiftUI `.monospacedDigit()`, AppKit `NSFont.monospacedDigitSystemFont(ofSize:weight:)`. Why: proportional digits make the text jitter as values change and misalign decimal places.
- Right-align numeric table columns so digits line up by place value.

**Dynamic system font variants (AppKit)**: use these to match the text in standard controls.

| Use | API |
|---|---|
| Control content | `NSFont.controlContentFont(ofSize:)` |
| Label | `labelFont(ofSize:)` |
| Menu / Menu bar | `menuFont(ofSize:)` / `menuBarFont(ofSize:)` |
| Message | `messageFont(ofSize:)` |
| Palette | `paletteFont(ofSize:)` |
| Title bar | `titleBarFont(ofSize:)` |
| Tool tips | `toolTipsFont(ofSize:)` |
| Document text / monospaced document text | `userFont(ofSize:)` / `userFixedPitchFont(ofSize:)` |
| System / bold system | `systemFont(ofSize:)` / `boldSystemFont(ofSize:)` |

**macOS SF Pro tracking**: for mockups only, since the system applies it at runtime. Sizes 80, 84, 88, 92 and 96 are all 0.

| pt | 1/1000 em | pt | pt | 1/1000 em | pt | pt | 1/1000 em | pt | pt | 1/1000 em | pt |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 6 | +41 | +0.24 | 21 | -18 | -0.36 | 36 | +10 | +0.37 | 51 | +7 | +0.35 |
| 7 | +34 | +0.23 | 22 | -12 | -0.26 | 37 | +10 | +0.36 | 52 | +6 | +0.31 |
| 8 | +26 | +0.21 | 23 | -4 | -0.10 | 38 | +10 | +0.37 | 53 | +6 | +0.33 |
| 9 | +19 | +0.17 | 24 | +3 | +0.07 | 39 | +10 | +0.38 | 54 | +6 | +0.32 |
| 10 | +12 | +0.12 | 25 | +6 | +0.15 | 40 | +10 | +0.37 | 56 | +6 | +0.30 |
| 11 | +6 | +0.06 | 26 | +8 | +0.22 | 41 | +9 | +0.36 | 58 | +5 | +0.28 |
| 12 | 0 | 0.0 | 27 | +11 | +0.29 | 42 | +9 | +0.37 | 60 | +4 | +0.26 |
| 13 | -6 | -0.08 | 28 | +14 | +0.38 | 43 | +9 | +0.38 | 62 | +4 | +0.24 |
| 14 | -11 | -0.15 | 29 | +14 | +0.40 | 44 | +8 | +0.37 | 64 | +4 | +0.22 |
| 15 | -16 | -0.23 | 30 | +14 | +0.40 | 45 | +8 | +0.35 | 66 | +3 | +0.19 |
| 16 | -20 | -0.31 | 31 | +13 | +0.39 | 46 | +8 | +0.36 | 68 | +2 | +0.17 |
| 17 | -26 | -0.43 | 32 | +13 | +0.41 | 47 | +8 | +0.37 | 70 | +2 | +0.14 |
| 18 | -25 | -0.44 | 33 | +12 | +0.40 | 48 | +8 | +0.35 | 72 | +2 | +0.14 |
| 19 | -24 | -0.45 | 34 | +12 | +0.40 | 49 | +7 | +0.33 | 76 | +1 | +0.07 |
| 20 | -23 | -0.45 | 35 | +11 | +0.38 | 50 | +7 | +0.34 | 80+ | 0 | 0 |

Avoid:
- Text below 10 pt.
- Light weights for UI text.
- Embedded SF font files.
- Many typefaces.
- Tight leading on 3 or more lines.
- Assuming Dynamic Type on the Mac.

## Color
<!-- HIG: color, accessibility -->
**Rules**
- **Use one color for one meaning.** If your brand tint marks interactive elements, don't also use it for plain text.
- Every color needs a **light, dark and increased-contrast** variant. System colors already have all of them. For custom colors, define a Color Set in the asset catalog with all of them. Provide both light and dark even if the app ships in one appearance, because Liquid Glass adapts to both.
- **Never hard-code system color values.** They change between releases. Use `Color.red`, `NSColor.systemRed`, and the semantic colors. The values below are for design work only.
- Never use color alone to carry meaning; add a label or a shape. Colors carry different cultural meanings: red means danger in some places and gains in others (stock charts).
- Use the system color picker (`ColorPicker`, `NSColorWell`/`NSColorPanel`) when people choose colors.
- Test under different lighting, True Tone, and display profiles (System Settings > Displays: P3 vs sRGB). Translucent bars and nearby artwork shift how colors look.

**System colors** (one table for all platforms; visionOS uses the dark column)

| Name | SwiftUI / AppKit | Light | Dark | Increased contrast light | Increased contrast dark |
|---|---|---|---|---|---|
| Red | `.red` / `systemRed` | `#FF383C` | `#FF4245` | `#E9152D` | `#FF6165` |
| Orange | `.orange` / `systemOrange` | `#FF8D28` | `#FF9230` | `#C55300` | `#FFA056` |
| Yellow | `.yellow` / `systemYellow` | `#FFCC00` | `#FFD600` | `#A16A00` | `#FEDF43` |
| Green | `.green` / `systemGreen` | `#34C759` | `#30D158` | `#008932` | `#4AD968` |
| Mint | `.mint` / `systemMint` | `#00C8B3` | `#00DAC3` | `#008575` | `#54DFCB` |
| Teal | `.teal` / `systemTeal` | `#00C3D0` | `#00D2E0` | `#008198` | `#3BDDEC` |
| Cyan | `.cyan` / `systemCyan` | `#00C0E8` | `#3CD3FE` | `#007EAE` | `#6DD9FF` |
| Blue | `.blue` / `systemBlue` | `#0088FF` | `#0091FF` | `#1E6EF4` | `#5CB8FF` |
| Indigo | `.indigo` / `systemIndigo` | `#6155F5` | `#6D7CFF` | `#564ADE` | `#A7AAFF` |
| Purple | `.purple` / `systemPurple` | `#CB30E0` | `#DB34F2` | `#B02FC2` | `#EA8DFF` |
| Pink | `.pink` / `systemPink` | `#FF2D55` | `#FF375F` | `#E7124D` | `#FF8AC4` |
| Brown | `.brown` / `systemBrown` | `#AC7F5E` | `#B78A66` | `#956D51` | `#DBA679` |

The published gray ramp (`systemGray`–`systemGray6`) is iOS/iPadOS only. On the Mac, use `Color.gray`/`NSColor.systemGray` or, better, the semantic colors below. For reference, `systemGray` is `#8E8E93` in light and dark, and `#6C6C70` / `#AEAEB2` with increased contrast.

**Dynamic (semantic) colors on macOS**: named by role and adapting automatically. You can browse them in the Color panel's Developer palette. Never repurpose one: no separator color as text, no secondary label color as a background.

| Role | `NSColor` API |
|---|---|
| Primary / secondary / tertiary / quaternary text (quaternary = watermark level) | `labelColor`, `secondaryLabelColor`, `tertiaryLabelColor`, `quaternaryLabelColor` (SwiftUI: `.primary`, `.secondary`, `.tertiary`, `.quaternary` styles) |
| Document text and its background | `textColor`, `textBackgroundColor` |
| Placeholder text | `placeholderTextColor` |
| Link | `linkColor` |
| Separator between content sections; table gridlines | `separatorColor`; `gridColor` |
| Window background; behind a document's page | `windowBackgroundColor`; `underPageBackgroundColor` |
| Large content area background (table, browser); alternating rows | `controlBackgroundColor`; `alternatingContentBackgroundColors` |
| Control surface / text / disabled text | `controlColor`, `controlTextColor`, `disabledControlTextColor` |
| Selected control surface / text | `selectedControlColor`, `selectedControlTextColor` |
| User's accent color; system control tint | `controlAccentColor`; `currentControlTint` |
| Selected content background in a key window / non-key window | `selectedContentBackgroundColor` / `unemphasizedSelectedContentBackgroundColor` |
| Text on a selected list/table row | `alternateSelectedControlTextColor` |
| Selected text and its background (key / non-key) | `selectedTextColor`, `selectedTextBackgroundColor` / `unemphasizedSelectedTextColor`, `unemphasizedSelectedTextBackgroundColor` |
| Selected menu item text | `selectedMenuItemTextColor` |
| Table header text | `headerTextColor` |
| Keyboard focus ring | `keyboardFocusIndicatorColor` |
| Find indicator | `findHighlightColor` |
| Title-bar text | `windowFrameTextColor` |
| Virtual light source / cast shadow | `highlightColor` / `shadowColor` |

**Accent color (macOS 11+)**
- Set an app accent color (`AccentColor` asset; `Color.accentColor`). It colors buttons, selection highlights and sidebar icons, but **only while the user's System Settings > General > Accent color is set to Multicolor**. Any other choice replaces your accent everywhere. The exception is sidebar icons you have given a fixed color, because their color carries meaning.
- Read the current value from `NSColor.controlAccentColor`. Never assume blue.
- Use the accent color for primary actions and status, not for every control.

**Color management**
- Embed a color profile in every image. sRGB is accurate on most displays.
- For wide-color artwork, use Display P3 at **16 bits per channel**, exported as PNG. Design it on a P3 display.
- If two P3 colors become indistinguishable on sRGB, or a P3 gradient clips, provide per-color-space variants in the asset catalog.

Avoid:
- Hex literals in code for system colors.
- A custom color without a dark variant.
- Status shown by color alone.
- Tinting everything with the brand color.

## Dark Mode and desktop tinting
<!-- HIG: dark-mode, color, accessibility -->
- **Follow the system appearance. Don't add an in-app Light/Dark setting**: it means two settings to manage and looks broken when the app ignores the system. Auto appearance can switch *while your app runs*, so handle live changes.
- A permanently dark UI is acceptable only for immersive media viewing.
- Dark palettes are **not inverted** light palettes: backgrounds get dimmer, foregrounds get brighter, and some colors don't change. Use semantic colors (`labelColor`, `controlColor`, and so on) or asset-catalog Color Sets with both variants.
- **Contrast:** at least **4.5:1**. Aim for **7:1** for custom foreground/background pairs, especially small text. Check in both appearances and with Increase Contrast and Reduce Transparency, separately and together. In Dark Mode, Increase Contrast can *lower* the contrast of dark-on-dark text.
- Darken images with white backgrounds slightly so they don't glow.
- Use SF Symbols, which adapt automatically. Where needed, make separate light and dark versions of interface icons, for example a thin outline around a dark glyph on a dark background. In the asset catalog, combine full-color art into one named image with appearance variants.
- Draw text with system text views and fields. They handle vibrancy and contrast for you.
- **Desktop tinting:** when the user selects the **Graphite** accent color, window backgrounds pick up color from the desktop picture. Give custom components that have a visible background or bezel **some transparency in their neutral (uncolored) state** so they pick up the tint too. **Don't** add transparency to colored states, because the color would shift as the window moves or the wallpaper changes.

Avoid:
- An app-specific appearance toggle.
- Hard-coded dark grays.
- Pure white image backgrounds in Dark Mode.
- Translucent colored states.

## Images and resolution
<!-- HIG: images, color -->
- macOS needs **@1x and @2x** bitmaps. Add them to the asset catalog with "@1x"/"@2x" suffixes.
- Design at @1x and scale up. Put vector control points on whole-pixel values so they stay on the pixel grid at @2x.
- Include a color profile with each image, and test on real displays at both scale factors.
- Formats: de-interlaced PNG for bitmap or raster art, and an 8-bit palette PNG when you don't need 24-bit color. Use JPEG (optimized) or HEIC for photos. Use PDF or SVG for flat icons, interface icons and any flat art that has to scale.

## SF Symbols and interface icons
<!-- HIG: sf-symbols -->
General rules: apple-hig-core, `references/sf-symbols.md`.

- AppKit sets the rendering mode and the weight and scale through `NSImage.SymbolConfiguration`, including `NSImage.SymbolConfiguration(pointSize:weight:scale:)` (SwiftUI: `.symbolRenderingMode(_:)`, `.imageScale(_:)`).

## App icons and document icons
<!-- HIG: app-icons, icons, images -->
**App icon (macOS 26)**
- Canvas **1024×1024 px**, square, **layered**. The system masks it into the rounded rectangle shared by macOS, iOS and iPadOS and scales it down for small locations.
- **Supply unmasked square layers.** Don't pre-round corners, draw drop shadows or add a frame. Pre-masked art breaks specular highlights and gives jagged edges.
- Structure: one background layer plus one or more foreground layers. The system adds Liquid Glass (specular highlights, refraction, translucency), and these effects can change between OS versions. Build it in **Icon Composer**, which ships with Xcode. There you set the background (solid or gradient), place layers, group layers to apply effects together, annotate the Default, Dark and Mono appearances, preview, and export.
- Formats: an Icon Composer file (preferred, for control over which elements get glass) or a flat bitmap. From a bitmap, the system segments the icon into 2 layers. It applies glass only to large simple foreground shapes, not to text or thin lines.
- Appearances: **Default, Dark, Clear light, Clear dark, Tinted light, Tinted dark**. The system generates any you don't supply. Keep the core features identical across all of them. Base Dark on Light, using complementary colors and avoiding very bright images. Colored backgrounds give the most contrast in Dark.
- Design:
  - Keep it to one simple concept with few shapes, built from filled, overlapping shapes, with translucency for depth.
  - Use crisp edges on foreground layers (no feathering) and vary opacity across layers.
  - Make imported backgrounds full-bleed and opaque.
  - Bring in layers as vectors (SVG or PDF) with text outlined. Use PNG for mesh gradients and raster art.
  - Keep primary content centered so masking doesn't cut it.
  - Add no text unless it's essential; never words like "Mac" or "New".
  - Use no photos, screenshots or UI replicas.
  - Avoid ultra-thin lines and sharp corners.
  - Don't bake in effects (highlights, shadows, bevels, glows).
  - Never show Apple hardware.
  - Keep the design consistent with the app's icons on other platforms.
- Color spaces: sRGB, Gray Gamma 2.2, or Display P3.
- (not in HIG) Non-Xcode builds (Electron, Tauri) still ship an `.icns` with 16, 32, 128, 256 and 512 pt at @1x and @2x. Render it from the same 1024 px master.

**Document icons** (custom document types)
- If you supply no document icon, macOS composites your app icon and the file extension onto the folded-corner page. A custom icon is built from up to three parts: **background fill**, **center image** and **text**. The system masks them and composites them onto the folded-corner shape, drawing the white fold at top-right.
- Background fill sizes: 512×512 @1x / 1024×1024 @2x; 256 / 512; 128 / 256; 32 / 64; 16 / 32 px. **Keep important content out of the top-right corner**, which the fold covers.
- Center image: **half the canvas** (a 32 px icon has a 16 px center image). Sizes: 256 / 512; 128 / 256; 32 / 64; 16 / 32 px. Keep it inside a margin of about **10%**, so the art covers about 80% (about 205×205 in a 256 canvas).
- Text: by default the system shows the extension in all caps. Supply a short, descriptive term if the extension is obscure ("scene" instead of "scn").
- Icons can render as small as **16×16 px**. Simplify the small sizes: thicken or drop fine lines and align them to the pixel grid. A rich background fill on its own (Xcode, TextEdit) works well.

## Motion
<!-- HIG: motion, accessibility, sf-symbols -->
- Every animation needs a purpose. Gratuitous motion distracts and can make people physically uncomfortable.
- **Make motion optional.** Never carry information through motion alone; pair it with text, sound or haptics.
- Feedback motion should follow the gesture and match expectations: a view that slides down to appear also slides up to dismiss. Keep it brief and precise.
- **Don't add motion to frequent interactions.** System controls already animate subtly.
- **Let people interrupt motion.** Never block input until an animation finishes.
- Liquid Glass reacts more strongly to direct touch on touch-display Macs and more subtly to trackpad or mouse. Don't emulate either by hand.
- Prefer SF Symbol animations over custom ones for status and feedback.
- **Reduce Motion** (`@Environment(\.accessibilityReduceMotion)`; `NSWorkspace.shared.accessibilityDisplayShouldReduceMotion`). When it's on:
  - cut automatic and repeating animations, including zooms, scaling and peripheral motion;
  - tighten springs so there is less bounce;
  - tie animations directly to the gesture;
  - avoid z-depth animation;
  - replace x/y/z slides with **fades**;
  - avoid animating into or out of blur.
- **Prefer system animations.** For custom micro-interactions use about 150–250 ms, and keep larger transitions to about 400 ms at most. Why: longer motion feels sluggish on a pointer-driven desktop.
- **Exits are faster than entrances.** Why: people already decided to leave, so don't make them wait.
- **Animate opacity and transform, not layout.** Why: animating frames and constraints forces layout every frame and stutters.
- **Animate one or two elements per change.** Why: more competes for attention and hides the cause of the change.
- **Always honor Reduce Motion:** replace the motion with a crossfade or nothing (see the Reduce Motion rules above).
- Avoid fast-moving and blinking effects. If you play video, honor Dim Flashing Lights. Games should hold a steady **30–60 fps** and offer power and performance options.

## Writing and capitalization
<!-- HIG: writing, menus, buttons, alerts, lists-and-tables -->
General rules (voice, tone, errors, empty states, ellipsis, alert button wording): apple-hig-core, `references/writing-and-inclusion.md`.

**Mac input words:** use "click", "choose" (menu items), "press" (keys). Say "tap" only for touch contexts.

**Capitalization and punctuation on macOS**

| Element | Style |
|---|---|
| Menu titles and menu items | **Title case**: capitalize every word except articles, coordinating conjunctions and short prepositions, and always capitalize the last word. Drop articles ("View Settings"). Prefer one-word menu titles |
| Push buttons, alert buttons, segmented control labels | Title case, no ending punctuation, verb first for actions ("Add to Cart"). Tab labels: short nouns |
| Table/outline column headings, panel titles | Title-case noun phrases, no punctuation, no trailing colon |
| Labels introducing controls (combo boxes) | Title case ending with a colon. Slider labels: sentence case with a colon |
| Box (group) titles | Sentence case, no ending punctuation. In a settings pane, end with a colon |
| Alert title | Sentence case with ending punctuation if it's a full sentence; title case with no punctuation if it's a fragment. Wrap to at most 2 lines |
| Alert informative text, notifications, purpose strings, help text | Sentence case, complete sentences, ending period |

## Branding
<!-- HIG: branding -->
- Express the brand through the voice of the copy, a restrained accent color, and perhaps a custom *headline* font. Keep body text in SF.
- **Put brand color in the content layer**, where it scrolls under the glass and tints it naturally, rather than on every control. On controls, reserve it for the primary action and status badges.
- Build the brand from standard components. If you restyle one, keep its standard size, placement and behavior.
- Content comes before branding. Don't show a logo throughout the app, and don't use a launch screen for branding. A welcome or onboarding screen is the place for it.
- Keep Apple trademarks out of your app name and images.

## Accessibility
<!-- HIG: accessibility, voiceover, color, dark-mode, typography -->
**Vision**
- **Text size:** macOS has no Dynamic Type, but the HIG still asks that people can enlarge text by **at least 200%**. On the Mac, provide this through app controls: View > Zoom, a font-size setting, or ⌘+/⌘−. Use the 13 pt default and 10 pt minimum for custom styles.
- **Contrast** (WCAG AA, as checked by Accessibility Inspector): text up to 17 pt needs **4.5:1** at any weight. Text of 18 pt and up needs **3:1**, and so does bold text at any size. If your default palette misses these ratios, the Increase Contrast variant must meet them. Check light and dark. For custom colors, aim for 7:1.
- **Prefer system colors.** They have Increase Contrast variants. Detect the setting with `@Environment(\.colorSchemeContrast)` or `NSWorkspace.shared.accessibilityDisplayShouldIncreaseContrast`.
- **Reduce Transparency** (`\.accessibilityReduceTransparency`; `accessibilityDisplayShouldReduceTransparency`): system materials and glass become more opaque. Custom translucent views must do the same.
- **Don't rely on color alone.** Red–green and blue–orange pairs are the hardest. Add shapes or icons, and consider letting people customize chart colors.
- **VoiceOver:**
  - Give every custom control, icon and symbol a label (`accessibilityLabel(_:)`), and hide decorative images (`accessibilityHidden(_:)`).
  - Group related elements (`accessibilityElement(children:)`; AppKit `shouldGroupAccessibilityChildren`) so each image is read together with its caption.
  - Give windows and views unique titles and accurate headings.
  - Post notifications when layout or content changes, and expose headings and links to the rotor (`accessibilityRotor`, `AccessibilityRotorEntry`).
  - Make charts describable and interactive for VoiceOver users too.

**Mobility and keyboard**

| | Default control size | Minimum control size |
|---|---|---|
| macOS | **28×28 pt** | **20×20 pt** |
| (iOS for contrast) | 44×44 pt | 28×28 pt |

- Padding: about 12 pt around bezeled controls and about 24 pt around borderless ones.
- **Make the whole app usable from the keyboard alone (Full Keyboard Access).** Every control must be reachable with Tab and show the focus ring (`keyboardFocusIndicatorColor`). **Never override system shortcuts.**
- Support Voice Control (label elements with what's visible on screen), Switch Control, Pointer Control and AssistiveTouch. Offer a button or menu command for every gesture, such as swipe-to-delete. Use simple gestures only, never custom multi-finger ones.
- Integrate with Shortcuts or App Intents so people can automate repetitive tasks by voice.

**Hearing and cognition**
- Never deliver information through audio alone. Offer captions, subtitles, audio descriptions or transcripts as appropriate, and pair sounds with visual cues (and haptics where available).
- Avoid views that dismiss themselves on a timer; dismiss with an explicit action instead. Never autoplay audio or video without play and stop controls. Honor Dim Flashing Lights.
- Use familiar, consistent interactions over invented ones.
- Audit the app with **Accessibility Inspector**, and declare support through App Store **Accessibility Nutrition Labels**.

## Inclusion and right-to-left
<!-- HIG: inclusion, right-to-left -->
General rules: apple-hig-core, `references/writing-and-inclusion.md`. Nothing here is Mac-specific.

## Privacy on the Mac
<!-- HIG: privacy -->
General rules: apple-hig-core, `references/privacy-and-permissions.md`.

- People review and change their choices in System Settings > Privacy & Security.
- **Outside the Mac App Store, sign with a Developer ID** so Gatekeeper recognizes you as a known developer. (Notarization is also expected but isn't on this HIG page.)
- **Use App Sandbox.** It is **required for the Mac App Store** and protects people's data from malware.
- **Don't assume who is signed in:** fast user switching means several people can be active on one Mac.
- Add two-factor authentication if you keep passwords, and use Touch ID (`LocalAuthentication`) for kept-alive sessions.
- The Core Location location button is not available on macOS (iOS, iPadOS and watchOS only).

Avoid:
- Unsandboxed App Store builds.
