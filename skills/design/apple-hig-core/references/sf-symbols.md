# SF Symbols and interface icons

Rules for SF Symbols and custom interface icons on every Apple platform: choice, weights, rendering modes, variants, animation and custom symbols. App icons are platform-specific and live in the platform skills.

## Contents
- [Interface icons](#interface-icons)
- [Standard symbols for common actions](#standard-symbols-for-common-actions)
- [Rendering modes](#rendering-modes)
- [Weights, scales and variants](#weights-scales-and-variants)
- [Animations](#animations)
- [Custom symbols](#custom-symbols)

## Interface icons
<!-- HIG: sf-symbols, icons, right-to-left -->
- Keep them simple, use familiar metaphors, and give one concept per icon. Keep size, detail level, stroke weight and perspective consistent across the app. Adjust dimensions per icon so they *look* the same size.
- **Match the icon weight to adjacent text** unless you mean to emphasize one of them.
- Center asymmetric glyphs **optically**: add padding to the asset, then center the asset geometrically.
- Don't draw selected states for toolbar, tab or button icons; the system handles them.
- Use text inside a glyph only when it's essential, such as formatting icons, and localize it. Provide RTL versions of text-like glyphs.
- Make custom icons as **PDF or SVG vectors**, or as custom SF Symbols. Give each one an accessibility label. Never reproduce Apple hardware; use Apple Design Resources or product symbols.

Avoid:
- Mixing icon weights and styles.
- Bitmap glyphs.
- Piling animations on one view.
- Flipping symbols by hand when RTL variants exist.

## Standard symbols for common actions
<!-- HIG: icons -->
Use the same symbol for the same action everywhere.

| Action | Symbol |
|---|---|
| Cut | `scissors` |
| Copy | `document.on.document` |
| Paste | `document.on.clipboard` |
| Done / Save | `checkmark` |
| Cancel / Close / Deselect | `xmark` |
| Delete | `trash` |
| Undo | `arrow.uturn.backward` |
| Redo | `arrow.uturn.forward` |
| Compose | `square.and.pencil` |
| Duplicate | `plus.square.on.square` |
| Rename | `pencil` |
| Move to / Folder | `folder` |
| Attach | `paperclip` |
| Add | `plus` |
| More | `ellipsis` |
| Select | `checkmark.circle` |
| Search | `magnifyingglass` |
| Find (and Replace, Next, Previous, Use Selection for Find) | `text.page.badge.magnifyingglass` |
| Filter | `line.3.horizontal.decrease` |
| Share / Export | `square.and.arrow.up` |
| Print | `printer` |
| Account / User / Profile | `person.crop.circle` |
| Like | `hand.thumbsup` |
| Dislike | `hand.thumbsdown` |
| Bring to Front | `square.3.layers.3d.top.filled` |
| Send to Back | `square.3.layers.3d.bottom.filled` |
| Bring Forward | `square.2.layers.3d.top.filled` |
| Send Backward | `square.2.layers.3d.bottom.filled` |
| Bold | `bold` |
| Italic | `italic` |
| Underline | `underline` |
| Superscript | `textformat.superscript` |
| Subscript | `textformat.subscript` |
| Align Left | `text.alignleft` |
| Align Center | `text.aligncenter` |
| Justified | `text.justify` |
| Align Right | `text.alignright` |
| Alarm | `alarm` |
| Archive | `archivebox` |
| Calendar | `calendar` |

## Rendering modes
<!-- HIG: sf-symbols -->
`.symbolRenderingMode(_:)` in SwiftUI. Symbol paths sit on primary, secondary and tertiary layers.
- **Monochrome**: one color for all layers.
- **Hierarchical**: one color at a different opacity per layer. Use this for depth.
- **Palette**: one color per layer. With 2 colors on a 3-layer symbol, the secondary and tertiary layers share a color.
- **Multicolor**: intrinsic colors that carry meaning (green `leaf`, red `trash.slash`).
- The automatic setting picks the symbol's preferred mode. Verify legibility at your size and on your background. Use system colors so symbols adapt to vibrancy, Dark Mode and accessibility settings.
- **Gradients** (SF Symbols 7+): a linear gradient generated from one source color. They work in every mode and look best at large sizes.
- **Variable color**: shows a value from 0 to 100% by coloring layers past thresholds (for example `speaker.wave.3` showing volume). Use it for *change* (capacity, signal strength), never for depth. Layers that don't change, such as the speaker body, opt out.

Avoid using variable color for hierarchy.

## Weights, scales and variants
<!-- HIG: sf-symbols -->
- There are 9 weights, Ultralight to Black, matching SF font weights. Give symbols the **same weight as the adjacent text**.
- There are 3 scales relative to SF cap height: small, medium (default) and large. Use them to adjust emphasis without breaking the weight match (`.imageScale(_:)`). Symbols placed in text styles follow the text size.
- **Variants:** outline is the default and suits toolbars, lists and anything next to text. Fill gives emphasis and selection. Slash means unavailable. Enclosed variants (circle, square) read better at small sizes. Containers often choose the variant for you: toolbars use outline (`.symbolVariant(_:)`).
- Language-specific variants (Latin, Arabic, Hebrew, Hindi, Thai, CJK, Cyrillic, Devanagari, and more) switch automatically with the system language.
- Mac: AppKit configures rendering, weight and scale through `NSImage.SymbolConfiguration` (see the macOS skill).

## Animations
<!-- HIG: sf-symbols -->
`.symbolEffect(_:)`, `SymbolEffect`; SF Symbols 5+. They work in all modes, weights and scales, and on custom symbols.

| Effect | Use |
|---|---|
| Appear / Disappear | Symbol emerges or recedes |
| Bounce | One elastic bounce (plays once by default) to confirm an action or prompt for one |
| Scale | Persistent size change to show selection or a choice |
| Pulse | Opacity pulse on annotated layers, for ongoing activity |
| Variable color | Cumulative or iterative layer opacity, for progress or activity (connecting, broadcasting); options include autoreverse and hiding inactive layers. Closed-loop symbols loop seamlessly; open-loop symbols don't |
| Replace | Swap symbols: down-up (state change), up-up (forward progression), off-up (emphasize the next state) |
| Magic Replace | Default replace between related shapes (slash draws on or off, badges change). Falls back to down-up |
| Wiggle | Directional shake to highlight something easily overlooked |
| Breathe | Opacity *and* size change for ongoing status (recording) |
| Rotate | Whole symbol or one layer (fan blades) rotates to show progress |
| Draw On / Draw Off (SF Symbols 7+) | Draws along guide points, all layers at once, staggered or one by one, for progress or direction |

Animate symbols sparingly and only with a clear purpose. Match the app's tone. Prefer them over custom animation for status and feedback.

## Custom symbols
<!-- HIG: sf-symbols -->
- Start from an exported template of a similar symbol. Match the system's detail, weight, alignment and perspective.
- Annotate layers for each rendering mode.
- Use negative side margins named like `left-margin-Regular-M` for optical alignment of badged symbols.
- Draw whole shapes and use erase layers rather than cutouts so animations work. Build badges and enclosures with the component library.
- Provide accessibility labels.
- Apple product symbols can't be modified, and SF Symbols must never appear in app icons or logos.
