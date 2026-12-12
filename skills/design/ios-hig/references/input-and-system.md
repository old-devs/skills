# Input and system experiences on iOS and iPadOS

How an iPhone or iPad app takes input (touch gestures, haptics, hardware keyboard, pointer, Apple Pencil, Action button, Camera Control, motion) and how it reaches beyond its own window (widgets, Live Activities, notifications, quick actions, App Shortcuts, controls, status bar, App Clips).

**Read when** you add gestures or haptics, support an iPad keyboard, trackpad or Pencil, or build a widget, Live Activity, notification, control, quick action or App Shortcut. Search single items with `rg -n '<name>' references/input-and-system.md`.

Notation: ⌘ Command, ⇧ Shift, ⌥ Option, ⌃ Control. API names marked as developer-doc facts were confirmed against Apple's documentation.

## Contents

- [Touch gestures](#touch-gestures)
- [Haptics](#haptics)
- [Hardware keyboard on iPad](#hardware-keyboard-on-ipad)
- [Keyboard focus on iPad](#keyboard-focus-on-ipad)
- [Pointer on iPad](#pointer-on-ipad)
- [Apple Pencil and Scribble](#apple-pencil-and-scribble)
- [Action button and Camera Control](#action-button-and-camera-control)
- [Motion sensors and nearby interactions](#motion-sensors-and-nearby-interactions)
- [Drag and drop](#drag-and-drop)
- [Undo and redo on iOS](#undo-and-redo-on-ios)
- [Widgets](#widgets)
- [Live Activities](#live-activities)
- [Notifications](#notifications)
- [Home Screen quick actions](#home-screen-quick-actions)
- [App Shortcuts, Siri and App Intents on iOS](#app-shortcuts-siri-and-app-intents-on-ios)
- [Controls (Control Center, Lock Screen, Action button)](#controls-control-center-lock-screen-action-button)
- [Status bar](#status-bar)
- [App Clips](#app-clips)

## Touch gestures

Standard gestures people expect everywhere. Never give them an app-specific meaning, and never invent a new gesture for a standard job (activating a button, scrolling).

| Gesture | Expected result | SwiftUI / UIKit |
|---|---|---|
| Tap | Activate a control, select an item | `Button`, `onTapGesture`, `TapGesture` / `UITapGestureRecognizer` |
| Swipe | Reveal actions (list rows), dismiss views, scroll | `swipeActions(edge:allowsFullSwipe:content:)` / `UISwipeGestureRecognizer`, `UIContextualAction` |
| Drag (pan) | Move an element; scroll | `DragGesture`, `draggable(_:)` / `UIPanGestureRecognizer` |
| Touch and hold | Reveal more: context menu, previews, edit mode | `contextMenu(menuItems:preview:)`, `LongPressGesture` / `UIContextMenuInteraction`, `UILongPressGestureRecognizer` |
| Double tap | Zoom in, or zoom out if already zoomed | `TapGesture(count: 2)` |
| Pinch (zoom) | Zoom a view, magnify content | `MagnifyGesture` / `UIPinchGestureRecognizer` |
| Rotate (two fingers) | Rotate the selected item | `RotateGesture` / `UIRotationGestureRecognizer` |
| Swipe from leading edge | Go back in a navigation stack (free with `NavigationStack` / `UINavigationController`) | Keep the Back button too |
| Swipe down on a sheet | Dismiss the sheet (or step down a detent) | `interactiveDismissDisabled(_:)` only while unsaved edits would be lost |
| Pull down on a scroll view | Refresh | `refreshable(action:)` / `UIRefreshControl` |
| Three-finger swipe left / right | Undo / redo | System; don't redefine |
| Three-finger pinch in / out | Copy / paste selected text | System; don't redefine |
| Shake (iPhone) | Undo / redo alert | `UIApplication.applicationSupportsShakeToEdit` |
| Four-finger swipe (iPad only) | Switch apps | System |
| Screen edges (bottom: Home and app switcher; top: Notification Center, Control Center) | System UI | Never put custom gestures there |

Rules:

- **Always offer a visible alternative.** People use VoiceOver, Switch Control, Voice Control or a keyboard and may not be able to perform a gesture. Every gesture-only action also needs a button, menu item or context-menu item. A swipe-to-go-back shortcut supplements the Back button, never replaces it.
- **Add custom gestures only for frequent, specialized tasks** no standard gesture covers (games, drawing). They must be discoverable, easy to perform, distinct from other gestures, and never the only path to an important action. If you can't explain it in one short sentence with a simple graphic, it's too hard.
- **Don't conflict with system edge gestures.** Only games and immersive full-screen experiences may ask the system to defer them (`defersSystemGestures(on:)` / `preferredScreenEdgesDeferringSystemGestures`): the first swipe then shows an indicator and a second swipe performs the system action. Hiding the home indicator (`persistentSystemOverlays(.hidden)`) is for immersive media and games only.
- **Respond immediately** with feedback that tracks the finger and shows how far to go to complete the action.
- **Show when a gesture isn't available** (locked object, disabled button) so people don't think the app froze.
- Allow simultaneous recognition (`simultaneousGesture(_:including:)` / `gestureRecognizer(_:shouldRecognizeSimultaneouslyWith:)`) only when it helps, typically multiple on-screen game controls.
- Keep tap targets at least 44×44 pt (layout rules live in the foundations reference).

<!-- HIG: gestures -->

## Haptics

Standard controls (toggles, sliders, pickers, pull to refresh, context menus) already play system haptics on iPhone. Add your own only to reinforce a meaningful, discrete event.

| Category | Use for | SwiftUI `SensoryFeedback` | UIKit |
|---|---|---|---|
| Notification: success | A task or action completed (payment sent, check deposited, car unlocked) | `.success` | `UINotificationFeedbackGenerator` `.success` |
| Notification: warning | Completed but needs attention | `.warning` | `.warning` |
| Notification: error | Failed | `.error` | `.error` |
| Impact: light / medium / heavy | Physical metaphor matching the visual: a view snapping into place, objects colliding, scaled by mass | `.impact(weight: .light / .medium / .heavy, intensity:)` | `UIImpactFeedbackGenerator(style: .light / .medium / .heavy)` |
| Impact: soft / rigid | Same, for squishy or stiff materials | `.impact(flexibility: .soft / .rigid / .solid, intensity:)` | `.soft`, `.rigid` |
| Selection | A value changes while scrubbing through discrete options (custom picker, ruler) | `.selection` | `UISelectionFeedbackGenerator` |
| Canvas (Pencil Pro, trackpad) | Snapping to a guide, completing a path | `.alignment` and others (test on device) | `UICanvasFeedbackGenerator` (iPadOS 17.5+) |

SwiftUI: `.sensoryFeedback(.success, trigger: value)` plays when `trigger` changes (iOS 17+). UIKit: call `prepare()` shortly before the event to cut latency, then `notificationOccurred(_:)`, `impactOccurred()` or `selectionChanged()`. Custom patterns (transient taps and continuous vibrations, each with intensity and sharpness, optional synced audio): Core Haptics `CHHapticEngine`, mostly for games.

Rules:

- **Use each pattern only for its documented meaning.** People learn them from system controls; a "success" haptic on a failure confuses. If no meaning fits, use a generic impact or a custom pattern.
- **Be consistent and causal:** the same event always plays the same haptic, and every haptic has a visible cause. Match intensity and sharpness to the animation it accompanies.
- **Don't overuse.** The best haptics are ones people don't consciously notice but would miss. In apps prefer short haptics for discrete events; long-running ones dilute meaning (and feel bad on Apple Pencil Pro).
- **Make haptics optional:** offer an in-app switch for anything beyond standard-control haptics, and make sure the app works fully without them. Feedback generators already respect the System Haptics setting; check `CHHapticEngine.capabilitiesForHardware()` before custom haptics.
- Haptics complement, never replace, visual and audible feedback (iPads and many contexts can't play them).
- Don't let vibration interfere with camera capture, gyroscope readings or microphone recording.

<!-- HIG: playing-haptics -->

## Hardware keyboard on iPad

iPad users often attach a keyboard; iPhone apps get keyboard input too but rarely design for it. Keyboard shortcuts follow the same patterns as macOS, and on iPadOS 26 they are discovered through the **menu bar** (revealed by moving the pointer to the top edge or swiping down from it). Declare commands once and they appear in the menu bar with their shortcuts.

Standard shortcuts that matter on iPad (the HIG table is shared with macOS; system-wide rows are listed so you don't reuse them):

| Shortcut | Action | Notes |
|---|---|---|
| ⌘Z | Undo | Free in text views; wire `UndoManager` for your own edits |
| ⇧⌘Z | Redo | |
| ⌘X / ⌘C / ⌘V | Cut / Copy / Paste | |
| ⌘A | Select all | |
| ⌘F | Find | |
| ⌘G / ⇧⌘G | Find next / previous | |
| ⌘N | New item (document, message, event) | |
| ⌘O | Open | |
| ⌘S | Save | Prefer autosave |
| ⌘P | Print | |
| ⌘W | Close window or tab | |
| ⌘B / ⌘I / ⌘U | Bold / Italic / Underline | Only reuse ⌘I (e.g. Get Info) if the app has no text styling |
| ⌘, | Settings | Commonly opens the app's settings; on iPad the menu item *AppName* > Settings is reserved for the Settings app page, so attach ⌘, to your in-app preferences item if you have one |
| ⌘? | Help | |
| ⌘. or Esc | Cancel the current operation; dismiss a sheet or popover | |
| Tab / ⇧Tab | Next / previous focus group | See focus below |
| Arrow keys | Move within a focus group; holding an arrow moves a selected object by the smallest unit | |
| ⌘Space | Spotlight | System, never reuse |
| ⌘Tab / ⇧⌘Tab | App switcher | System, never reuse |
| ⌃Space | Switch input source | System, never reuse |

Custom shortcuts:

- Only for the most frequent app-specific commands; too many make the app feel hard to learn.
- Modifier preference: ⌘ first; ⇧ as a secondary modifier for a related command; ⌥ sparingly for power features; avoid ⌃ (the system uses it heavily).
- List modifiers in the order ⌃ ⌥ ⇧ ⌘. Write the upper character of a two-character key instead of adding ⇧ (⌘? not ⇧⌘/). Don't add a modifier to an existing shortcut for an unrelated command (⇧⌘Z must stay Redo).
- Beyond ⌘, use extra modifiers only with letters: other characters need modifiers on some layouts. The system localizes and mirrors shortcuts for the connected keyboard and right-to-left layouts.
- For tab-based apps, consider a View menu item per tab with ⌘1, ⌘2… (verify the exact digits against your menu).
- Every command in the menu bar must also be reachable in the UI: the menu bar is hidden much of the time, and menu items exist only with a keyboard or pointer.
- Support Full Keyboard Access (Settings > Accessibility > Keyboards); test with it on.

APIs: SwiftUI `keyboardShortcut(_:modifiers:)` on buttons; `.commands { CommandMenu(...) ; CommandGroup(...) }` on the `WindowGroup` to populate the iPad menu bar; `onKeyPress(_:action:)` for raw key handling (iOS 17+). UIKit: `UIKeyCommand` (with `discoverabilityTitle`, and `wantsPriorityOverSystemBehavior` only when you truly must override a system key), menus via `buildMenu(with:)` and `UIMenuBuilder`.

<!-- HIG: keyboards, the-menu-bar -->

## Keyboard focus on iPad

iPadOS 15+ has a focus system for keyboard navigation (not on iPhone except through Full Keyboard Access).

- **Tab** moves between *focus groups* (sidebar, list, grid, text field) in reading order: leading to trailing, top to bottom. **Arrow keys** move between items inside the focused group.
- Support focus for content: list and collection items, text fields, search fields, sidebars. **Don't** make buttons, segmented controls, switches or sliders focusable; Full Keyboard Access reaches those.
- Indicate focus the system way: a **focus ring (halo)** for text and search fields and opaque content like a photo; a **highlight** (accent background, white text) for whole rows in lists and collections.
- Never move focus without user action. Exception: when focus moves by arrow keys and the focused item disappears, move to a neighbor; otherwise just hide the indicator.
- Group custom containers so Tab order makes sense (a vertical stack of custom views as one group), and give the most likely item in a group higher priority so it gets focus first.

APIs: UIKit `focusGroupIdentifier`, `UIFocusGroupPriority`, `UIFocusHaloEffect` (shape and position of the ring), collection views with `allowsFocus` and `selectionFollowsFocus`. SwiftUI `focusable(_:)` (iOS 17+), `focused(_:)`, `defaultFocus(_:_:priority:)`; `focusSection()` is macOS/tvOS only, so custom group ordering on iPad may need UIKit.

<!-- HIG: focus-and-selection, keyboards -->

## Pointer on iPad

A trackpad or mouse adds precision; it never replaces touch. Everything must still work by touch, and nothing may depend on hover.

Content effects (what the element under the pointer does):

| Effect | Look | Use for | Default on |
|---|---|---|---|
| Highlight | A Liquid Glass shape morphs behind the control; pointer merges into it | Groups of controls inside a glass container | Bar buttons, tab bars, segmented controls, edit menus |
| Lift | Element scales up with shadow and specular highlight | Standalone glass controls, small elements with an opaque background | Standalone glass controls, app icons, Control Center buttons |
| Hover | Custom scale, tint and/or shadow; pointer shape unchanged | Large elements | Nothing; you configure it |

Rules:

- Prefer system effects and pointer shapes (arrow; I-beam over text) for standard-looking elements; custom toolbar buttons without the highlight effect look broken.
- Hit regions: about **12 pt padding** around bezeled elements, about **24 pt** around elements without a bezel. Make adjacent bar-button hit regions contiguous so the highlight doesn't flicker between them.
- Custom hover: use scale only where the element can grow without crowding; table rows get tint only. Never shadow without scale (it reads as elevated but doesn't come closer).
- Keep custom pointer shapes simple; no purely decorative effects; no instructional text attached to the pointer. Useful annotations are fine (X/Y values over a graph, dimensions while resizing).
- Pointer accessories (small arrows near a resizable edge, `plus` turning into `circle.slash`) signal what an interaction will do; keep their images simple.
- Let the pointer reveal auto-hidden UI (minimized toolbars, video controls) by hovering over it.
- Support band (marquee) selection in custom multi-select views; standard non-list collection views have it already.
- Distinguish pointer from finger only when it adds value (click-to-seek on a scrubber).
- Modifier keys behave the same for drag by touch and by pointer (⌥-drag duplicates in both).

APIs: SwiftUI `hoverEffect(_:isEnabled:)` with `.highlight`, `.lift` or `.automatic`, `hoverEffectDisabled(_:)`, `onHover(perform:)`, `onContinuousHover(coordinateSpace:perform:)`. `pointerStyle(_:)` is macOS and visionOS only; for custom pointer shapes on iPad use UIKit. UIKit: `UIPointerInteraction` returning a `UIPointerStyle` (effect `.highlight`/`.lift`/`.hover` and a shape), `UIPointerAccessory`, `UIHoverGestureRecognizer`, `UIBandSelectionInteraction`.

<!-- HIG: pointing-devices -->

## Apple Pencil and Scribble

iPad only. Apple Pencil reports tilt (altitude), pressure (force), orientation (azimuth) and, on Pencil Pro, barrel roll; some models add hover, double tap and squeeze.

General:

- Mark the moment the tip touches the screen: no "drawing mode" button first. Support what people do with paper (writing in margins).
- Every control must also respond to Pencil, so people never switch to a finger mid-task.
- Map pressure to continuous properties (opacity, brush size); keep it simple. Marks appear directly under the tip, never somewhere else on screen.
- Place controls so neither a left nor a right hand covers them, or let people move them.

| Feature | Rules | API |
|---|---|---|
| Hover (supported models) | Preview the mark (size, color) before contact; don't vary the preview with height; show a mid-range value for dynamic properties; never trigger actions by hover; prefer Pencil-only previews (not for a pointer) | `UIHoverGestureRecognizer` (z offset), SwiftUI `onContinuousHover(coordinateSpace:perform:)` |
| Double tap | Honor the user's system setting (switch to eraser by default; or previous tool, color picker, nothing). A custom behavior needs an explicit opt-in control and a visible mode, off by default. Never use it to modify content or anything destructive | SwiftUI `onPencilDoubleTap(perform:)`, `preferredPencilDoubleTapAction`; UIKit `UIPencilInteraction` |
| Squeeze (Pencil Pro) | One quick, discrete action; show UI (tool palette) near the Pencil tip; nondestructive and undoable. People may map squeeze to an App Shortcut instead. Works only while not touching the screen and the screen is on | SwiftUI `onPencilSqueeze(perform:)`; UIKit `UIPencilInteraction.Squeeze` |
| Barrel roll (Pencil Pro) | Only to change the mark (rotate a highlighter nib), never for navigation or UI | `UITouch.rollAngle` |
| Haptics (Pencil Pro) | Short and rare | `UICanvasFeedbackGenerator` |

Scribble (handwriting into text, Pencil only, on by default in all standard text fields, text views, search fields and web fields except password fields):

- Custom text inputs must accept writing without a tap first; make blank areas where text entry is natural accept Scribble (new item below the last row) with `UIIndirectScribbleInteraction`.
- While people write: no autocompletion overlays, hide placeholder text at the first stroke, don't move, resize or autoscroll the field (delay layout changes until a pause), and give enough room (enlarge the field before writing or at a pause). `UIScribbleInteraction` tells you when writing starts and ends.

Drawing with PencilKit (`PKCanvasView`, `PKToolPicker`): canvas colors adapt to Dark Mode automatically; turn that off when people mark up a PDF or photo. The tool picker has undo/redo only in regular width, so add toolbar undo/redo buttons in compact width and support the three-finger undo gesture.

<!-- HIG: apple-pencil-and-scribble -->

## Action button and Camera Control

**Action button** (iPhone 15 Pro and later, Apple Watch Ultra; not iPad). People assign it in Settings to a system function or to one of your App Shortcuts, which then runs as if invoked by Siri or Spotlight. It can also run a control (see Controls).

- Expose a few essential actions ("Start Egg Timer"). Don't add an "open app" shortcut; the system provides one.
- Labels (shown in Settings): title case, verb first, present tense, no articles or prepositions, at most **three words** ("Start Race").
- Run without leaving the current context when possible: ask for input in a snippet, then show progress in a Live Activity (Set Timer starts a countdown without opening Clock).
- Don't write your own Action button tutorial; the system explains setup.

**Camera Control** (iPhone 16 and later; not iPad). A press opens your camera experience; a light press shows an overlay at the bezel; a light double press lists controls; sliding adjusts the selected one.

- Two control types: **slider** (range, e.g. contrast) and **picker** (discrete options, e.g. grid on/off). The system offers standard zoom and exposure controls.
- Symbols from SF Symbols only (no custom symbols); symbols don't show state. Short names (labels follow Dynamic Type and can cover the viewfinder). Add units to slider values (EV, %).
- Define prominent values (common or evenly spaced stops) so sliding lands on them.
- Keep app UI out of the overlay area next to the button in both orientations; don't duplicate overlay controls in your UI while it shows.
- You can't add or remove controls at runtime: enable and disable them per mode (video controls off in photo mode). Put frequent controls in the middle; the system remembers the last-used one.
- Offer a locked camera capture extension so the button launches your capture UI from the Lock Screen, Home Screen or other apps.

APIs: App Intents (`AppIntent`, `AppShortcutsProvider`) for the Action button. AVFoundation `AVCaptureSlider`, `AVCaptureIndexPicker`, `AVCaptureSystemZoomSlider`, `AVCaptureSystemExposureBiasSlider` (all `AVCaptureControl`, iOS 18+); capture on press with SwiftUI `onCameraCaptureEvent(isEnabled:action:)` or AVKit `AVCaptureEventInteraction`; Lock Screen capture with `LockedCameraCapture`.

<!-- HIG: action-button, camera-control -->

## Motion sensors and nearby interactions

**Gyroscope and accelerometer** (Core Motion, `CMMotionManager`):

- Use motion data only for a clear benefit (fitness feedback, gameplay); don't collect it just to have it.
- Outside active gameplay, don't drive UI by tilting or shaking: hard to repeat precisely, hard for some people, costs battery.
- Access that triggers a permission prompt needs purpose copy explaining why (`NSMotionUsageDescription` for motion activity and fitness data; verify which sensors prompt). General permission rules: see apple-hig-core.

**Nearby Interaction** (Ultra Wideband; `NISession`; iPhone gets distance and direction, Apple Watch distance only):

- Ground the interaction in a physical action (bring devices together to hand off audio); use distance, direction and context; sharpen feedback as people get closer (arrow becomes a pulsing circle in Find My); give continuous feedback mixing visual, audio and haptic.
- Never the only way to do a task. Encourage portrait orientation implicitly through visuals, not instructions; direction is only available inside the sensor's field of view (similar to the Ultra Wide camera); bodies and large objects between devices degrade accuracy, so say so in onboarding.

<!-- HIG: gyro-and-accelerometer, nearby-interactions -->

## Drag and drop

iPhone and iPad support drag by touch, pointer and Full Keyboard Access; iPad adds dragging between apps and windows (and Universal Control to a Mac).

Behavior:

- Within the same container a drop **moves**; to a different container it **copies**; between apps it **always copies**. With a hardware keyboard, holding ⌥ at drop time forces a copy within the same container.
- Support drag and drop widely (system text fields and views have it), and always offer another way (menu commands, accessibility drag and drop: `accessibilityDragSourceDescriptors`, `accessibilityDropPointDescriptors`).
- Multi-item: people select several items and drag them together; on iPad they can start a drag and tap more items to add them (flocking). Accept multiple simultaneous drops.
- Spring loading: on iPad, hovering a drag over a button, segmented control or tab activates it (drag an event onto the Week segment).
- Let people undo a drop; confirm before a drop that can't be undone.
- Offer representations from highest to lowest fidelity (native object, PDF, PNG, JPEG); on drop, take the richest you support and extract only the relevant part (a contact dropped on a recipient field gives name and address only).

Feedback:

- Show a translucent drag image once the finger moves about **3 pt**; optionally reshape it to preview the result, without constant radical changes.
- Highlight a destination (or insertion point) only while the item is over it and only if it accepts the content; otherwise show nothing or `circle.slash`.
- On a failed or invalid drop, animate the item back to its source or scale-and-fade it.
- Long transfers: progress indicator plus a placeholder at the drop location. Auto-scroll scrollable destinations while dragging inside them.
- Keep dropped text styling when both sides support it; otherwise use the destination's style. Keep dropped content selected in the destination and deselect it in the source.

APIs: SwiftUI `draggable(_:)`, `dropDestination(for:action:isTargeted:)` with `Transferable`, `springLoadingBehavior(_:)`; UIKit `UIDragInteraction`, `UIDropInteraction`, `UISpringLoadedInteraction`, collection and table view drag delegates.

<!-- HIG: drag-and-drop -->

## Undo and redo on iOS

General undo rules (predictable labels, show the result, unlimited depth, coalescing): see apple-hig-core. iOS specifics:

- Built-in triggers: **shake** on iPhone (shows an alert titled "Undo " or "Redo " plus your one or two words, e.g. "Undo Name"), **three-finger swipe** left/right, ⌘Z / ⇧⌘Z with a keyboard on iPad. Never redefine them.
- Name the operation with `UndoManager.setActionName(_:)`; register undo with the environment's `undoManager` (SwiftUI `@Environment(\.undoManager)`) or `UIResponder.undoManager`.
- Add visible Undo/Redo buttons only when undo is central and frequent (drawing, editing canvases, PencilKit in compact width): put them in the toolbar with the standard symbols.
- Shake-to-undo is discoverable to few people; if undo matters, a visible path (toolbar button, edit menu, "Undo" in a confirmation toast) is needed too.

<!-- HIG: undo-and-redo, gestures -->

## Widgets

Glanceable, timely content plus a few focused actions, built with WidgetKit and SwiftUI.

Families on iPhone and iPad:

| Family | iPhone | iPad | WidgetKit |
|---|---|---|---|
| System small | Home Screen, Today View, StandBy, CarPlay | Home Screen, Today View, Lock Screen | `.systemSmall` |
| System medium | Home Screen, Today View | Home Screen, Today View | `.systemMedium` |
| System large | Home Screen, Today View | Home Screen, Today View | `.systemLarge` |
| System extra large | Not supported | Home Screen, Today View | `.systemExtraLarge` |
| Accessory inline | Lock Screen (text above the clock) | Lock Screen | `.accessoryInline` |
| Accessory circular | Lock Screen (below the clock) | Lock Screen | `.accessoryCircular` |
| Accessory rectangular | Lock Screen (below the clock) | Lock Screen | `.accessoryRectangular` |

Declare them with `supportedFamilies(_:)`; read the current one from `@Environment(\.widgetFamily)`.

iPhone sizes (pt, portrait screen):

| Screen | Small | Medium | Large | Circular | Rectangular | Inline |
|---|---|---|---|---|---|---|
| 430×932, 428×926 | 170×170 | 364×170 | 364×382 | 76×76 | 172×76 | 257×26 |
| 414×896 | 169×169 | 360×169 | 360×379 | 76×76 | 160×72 | 248×26 |
| 414×736 | 159×159 | 348×157 | 348×357 | 76×76 | 170×76 | 248×26 |
| 393×852, 390×844 | 158×158 | 338×158 | 338×354 | 72×72 | 160×72 | 234×26 |
| 375×812, 360×780 | 155×155 | 329×155 | 329×345 | 72×72 | 157×72 | 225×26 |
| 375×667 | 148×148 | 321×148 | 321×324 | 68×68 | 153×68 | 225×26 |
| 320×568 | 141×141 | 292×141 | 292×311 | N/A | N/A | N/A |

iPad renders widgets at a canvas size and scales them down on device. Device sizes (pt) for common screens: 1024×1366: small 160×160, medium 356×160, large 356×356, extra large 748×356; 834×1194 and 820×1180: 136, 300×136, 300×300, 628×300; 768×1024 and 744×1133: 120, 260×120, 260×260, 540×260. Design in SwiftUI with flexible layout, not fixed frames.

Content and layout:

- One simple idea tied to the app's purpose, with content that changes during the day. Not a second app icon: a widget that only launches the app gets removed.
- Offer several sizes only when each adds information; don't stretch a small widget's content to fill a large one. Larger sizes add depth around the same purpose (Calendar always shows events).
- Balance density: essential information at a glance, detail on a longer look.
- Margins **16 pt** standard, **11 pt** for tight groupings (buttons, background shapes); Lock Screen and StandBy use smaller margins. Match inner corner radii with `ContainerRelativeShape`.
- System font, text styles and SF Symbols; text **11 pt or larger**; never rasterize text. Widgets support Dynamic Type from Large to AX5 when you use `Font` styles or `Font.custom(_:size:)`.
- Brand lightly; a small logo in the top-right corner only if content comes from several sources.
- Choose between automatic content and user configuration (`AppIntentConfiguration`); if signing in unlocks more, say so ("Sign in to view reservations").
- Don't mimic the widget's look inside the app.

Rendering modes (read `@Environment(\.widgetRenderingMode)`):

| Mode | Where on iPhone / iPad | Design for |
|---|---|---|
| Full color | Home Screen and Today View (light and dark); StandBy and CarPlay with background removed | Light and dark appearances via semantic colors or asset variants |
| Accented | Home Screen and Today View in **tinted** and **clear** appearances | Mark the accent group with `widgetAccentable(_:)`; the system tints primary and accent groups (white on iPhone and iPad) and desaturates full-color images |
| Vibrant | Lock Screen; StandBy in low light (red tint) | Opaque grayscale content: white or light gray for primary, darker gray for secondary; full opacity, not white with alpha |

- Don't encode meaning in color alone (monochrome and tinted renderings). Keep full-color images for media (album art) and smaller than the widget.
- Lock Screen widgets behave like complications: useful information, not a launcher. Support Always-On (reduced luminance, `isLuminanceReduced`) with enough gray contrast.
- **StandBy** (iPhone, landscape while charging): two small widgets side by side, scaled up, background removed. Mark the background removable (`containerBackground(_:for:)` with `containerBackgroundRemovable(_:)`), scale text up instead of relying on images or color. The same layout serves CarPlay, where large glanceable text matters most.

Interactivity and links:

- Tapping a widget outside its buttons opens the app: deep link to the exact item (`widgetURL(_:)`; `Link` for several targets in medium and larger sizes, verify for small).
- Buttons and toggles run App Intents without launching the app (`Button(intent:label:)`, `Toggle(isOn:intent:label:)`, iOS 17+). Keep them few, simple and directly related to the content; targets large enough to hit confidently. Accessory inline offers one tap target only.
- Show pending state while an intent runs (`invalidatableContent(_:)`).

Updating:

- Widgets aren't real time. Pick a refresh cadence from how often the data changes and when people look (an hourly tide widget is fine); show "Updated 10:40" if people may check more often than you can refresh.
- Updates come from a timeline (`TimelineProvider`, `TimelineReloadPolicy`) or `WidgetCenter.shared.reloadTimelines(ofKind:)`; the system budgets reloads (dev docs: on the order of tens per day for a frequently viewed widget; verify). Let the system tick times and countdowns with `Text(_:style:)` instead of spending reloads.
- Never hide stale data behind a placeholder. Animate changes (≤ **2 s**; `contentTransition(_:)`).
- For real-time progress of a bounded event, use a Live Activity instead.

Gallery:

- Realistic preview (real or realistic sample data); placeholder with static parts plus semi-opaque shapes for text and images.
- Group all sizes of one widget under a single description that starts with a verb ("See the current weather conditions and forecast for a location"); never "This widget shows…". Sentence case. You may color the Add button.

<!-- HIG: widgets -->

## Live Activities

A Live Activity tracks a task or event with a clear start and end (delivery, ride, match, workout, timer) for **up to 8 hours**. Built with ActivityKit (`Activity`, `ActivityAttributes`, `ActivityContent`) and a WidgetKit `ActivityConfiguration`. It starts on iPhone or iPad and also appears on a paired Mac (menu bar), Apple Watch (Smart Stack) and in CarPlay.

Presentations you must design:

| Presentation | Where and when | Rules |
|---|---|---|
| Compact | Dynamic Island when one activity runs: a leading and a trailing element either side of the TrueDepth camera | Most important, changing data (two team logos and a score); both halves read as one unit with shared color and type; snug against the camera, no padding; balanced widths; both open the same screen |
| Minimal | Dynamic Island when several run; up to three (one attached, others detached circles or ovals) | Recognizable and live (remaining time, not a static logo) |
| Expanded | Touch and hold the compact or minimal view; also shown for alerts | Enlarges the compact layout predictably; wrap content tightly around the camera (`DynamicIslandExpandedRegion` leading, trailing, center, bottom) |
| Lock Screen | Banner at the bottom of the Lock Screen (iPhone and iPad); on devices without the Dynamic Island, also the alert banner over other apps | Its own layout, not a notification copy; **14 pt** margins; colors that work on any wallpaper, in Dark Mode and on Always-On |
| StandBy | Minimal view; tap shows the Lock Screen layout at 2× | Use the default background so it blends with the bezel; keep standard margins; check Night Mode red tint |

Sizes (pt): iPhone 430×932: compact 62.33×36.67 per side, minimal 36.67–45×36.67, expanded and Lock Screen 408 wide × 84–160 high; iPhone 393×852: compact 52.33×36.67, expanded and Lock Screen 371 × 84–160. **Limited width** (Dynamic Island in landscape): compact and minimal must fit a **28 pt** circle; use an abbreviation or graphic, or a leading view only (`isDynamicIslandLimitedInWidth`, iOS 27+). iPad Lock Screen width: 500 pt (1366×1024) or 425 pt (smaller iPads), height 84–160.

Design:

- Show only what people need at a glance; tapping opens the app at the related detail. No ads or promotions.
- Hide sensitive data (visible on the Lock Screen and Always-On): show a neutral summary or redact (`privacySensitive(_:)`) and let people opt in to details.
- Large, medium-or-heavier text. Bold brand colors on the Dynamic Island's black background; you can't set a background color for compact, minimal or expanded, only for the Lock Screen (`activityBackgroundTint(_:)`). Tint the key line to match (`keylineTint(_:)`). Logo mark without a container, never the full app icon. Check the generated dismiss button color (`activitySystemActionForegroundColor(_:)`).
- Concentric layout: even margins, `ContainerRelativeShape` for rounded elements near corners, inset containers or thick lines to separate blocks; nothing touches the Dynamic Island edge.
- Change height to fit content (a ride activity grows when the driver is assigned). Animations ≤ **2 s**, none on Always-On; animate elements to new positions rather than removing and re-adding them; use numeric content transitions for scores.
- Don't add app UI that points at the Dynamic Island.
- Interactivity: at most a few essential buttons or toggles (prefer one) for things people start, pause or resume (playback, workout, recording) or a direct response (contact driver), via App Intents (`LiveActivityIntent`). CarPlay disables interactive elements, so a custom CarPlay or watch layout (`supplementalActivityFamilies(_:)` with `ActivityFamily.small`) should favor content over controls.

Lifecycle:

- Start at expected moments (after an order, when a followed match begins) and let people turn it off from the matching screen in the app; surprise activities push people to disable them in Settings. Offer an App Shortcut that starts it (works from the Action button).
- Update only when content changes. Prefer one activity that rotates through several events over many activities.
- **Alert** (lights the screen, plays the notification sound, shows the expanded view or a banner) only for updates people must not miss (`AlertConfiguration`); never send a push notification for the same update.
- End it the moment the event ends. Ended activities leave the Dynamic Island and CarPlay immediately and can stay on the Lock Screen up to **4 hours**; set a dismissal time proportional to the activity, usually **15–30 minutes** (`end(_:dismissalPolicy:)` with `ActivityUIDismissalPolicy`). Use `staleDate` in `ActivityContent` to mark outdated data.
- Check `ActivityAuthorizationInfo` since people can disable Live Activities per app.

<!-- HIG: live-activities, widgets -->

## Notifications

Timely, high-value, glanceable information (UserNotifications framework). People must grant permission first.

Asking (general permission rules: see apple-hig-core):

- Request authorization in context, when the value is obvious (after someone follows a team or places an order), not at first launch (`requestAuthorization(options:completionHandler:)`).
- Consider **provisional** authorization (`UNAuthorizationOptions.provisional`): notifications arrive quietly in Notification Center with buttons to keep or turn them off, without an up-front prompt.
- **Marketing** notifications need a separate explicit opt-in screen describing what you'll send, plus an in-app setting to change it later. Never send them Time Sensitive.

Interruption levels (`UNNotificationInterruptionLevel`, for non-communication notifications):

| Level | For | Overrides scheduled summary | Breaks through Focus | Overrides Ring/Silent |
|---|---|---|---|---|
| Passive | Viewable at leisure (a recommendation) | No | No | No |
| Active (default) | Good to know when it arrives (a score update) | No | No | No |
| Time Sensitive | Needs attention now: happening now or within an hour (security issue, delivery at the door) | Yes | Yes | No |
| Critical | Health and safety emergencies; requires an Apple entitlement | Yes | Yes | Yes |

Communication notifications (calls, messages) show the sender's avatar and break through Focus by sender; adopt `INSendMessageIntent` and `UNNotificationContentProviding`. Assign levels honestly: the system asks people the first time a Time Sensitive notification arrives whether to keep allowing it.

Content:

- Title: short, title case, no end punctuation, informative (headline, event name, subject). If only a generic title is possible, omit it and the system shows the app name.
- Body: complete sentences, sentence case, proper punctuation; don't truncate yourself. No app name or icon (the system adds the icon). Nothing private or sensitive.
- Provide a generic body for hidden previews ("New comment", "Shipment") with `hiddenPreviewsBodyPlaceholder`.
- Don't send repeats for the same thing, don't tell people to go do something in the app, and don't use a notification for an error (use an alert).
- Optional custom sound: short, distinctive, professional (`UNNotificationSound`); never the only carrier of information. Vibration can't be set programmatically.
- Group related notifications into threads with `threadIdentifier`; rank summary placement with `relevanceScore`.
- When the app is in the foreground, update the UI quietly (insert the item, bump a count) instead of showing a banner (`userNotificationCenter(_:willPresent:withCompletionHandler:)`).

Actions (`UNNotificationCategory` with `UNNotificationAction`):

- **Up to four** action buttons in the expanded view. Short title-case labels naming the result, no app name, each with an SF Symbol (`UNNotificationActionIcon`).
- Prefer time-saving, nondestructive actions; mark destructive ones (`.destructive`) and give enough context. Never an action that only opens the app (tapping the notification does that).

Badges: only the count of unread notifications, never other numbers (weather, prices, scores); not the only signal of important information; update as soon as items are read (`setBadgeCount(_:withCompletionHandler:)`; setting 0 clears the app's notifications from Notification Center); never draw a fake badge.

<!-- HIG: notifications, managing-notifications -->

## Home Screen quick actions

Touch and hold the app icon to get a menu of app-specific actions (above the system's Remove App and Edit Home Screen items).

- **Up to four** actions; people expect at least one useful one. Pick high-value tasks (Directions Home, New Message, Search).
- Each has a title, an optional subtitle (extra context: "3 unread"), and an interface icon placed left or right depending on the icon's position. Titles say the result instantly; no app name; short enough to survive localization.
- Use SF Symbols (or the Quick Action Icon Template); never emoji (symbols are monochrome and adapt to Dark Mode).
- Dynamic actions (recent conversations, location-based) are fine if they change predictably.

APIs: static items in Info.plist `UIApplicationShortcutItems`; dynamic ones via `UIApplication.shortcutItems` with `UIApplicationShortcutItem` and `UIApplicationShortcutIcon(systemImageName:)`; handle them in the scene delegate (`windowScene(_:performActionFor:completionHandler:)`, verify for SwiftUI lifecycle wiring).

<!-- HIG: home-screen-quick-actions -->

## App Shortcuts, Siri and App Intents on iOS

Concepts, phrase writing, Siri dialogue and editorial rules: see apple-hig-core. iOS and iPadOS specifics:

- Expose actions and content with App Intents (`AppIntent`, `AppEntity`); apps in common domains adopt app schemas for Apple Intelligence and Siri. Add App Shortcuts (`AppShortcutsProvider`, `AppShortcut`, `AppShortcutPhrase`) for unique tasks: **up to 10 per app**, each phrase includes the app name, at most one optional parameter.
- They're available right after install and surface in Spotlight (Top Hit and the Shortcuts area below it), the Shortcuts app, Siri, the **Action button** and Apple Pencil Pro squeeze. Each needs an SF Symbol or an item preview image. Order by importance; the system then promotes the most used.
- Respond without opening the app when possible: snippets for static info or confirmation, a Live Activity for timers (`LiveActivityIntent`). Put all critical information in the spoken dialogue for AirPods and HomePod (`IntentDialog(full:supporting:systemImageName:)`).
- Teach shortcuts with occasional tips after the matching action (`SiriTipView` / `SiriTipUIView`) and link to them with `ShortcutsLink`.
- Annotate on-screen content with entities and donate entities and actions so Siri and Spotlight can use them.

<!-- HIG: app-shortcuts, siri -->

## Controls (Control Center, Lock Screen, Action button)

A control is a button (perform an action, deep link, or open a locked-device camera experience) or a toggle (two states) that people add to Control Center, the Lock Screen, or the Action button (iPhone). Available on iPhone and iPad (iOS 18+).

| Location | Shows |
|---|---|
| Control Center | Symbol; title and value at larger sizes |
| Lock Screen | Symbol only |
| Action button (press and hold) | Symbol and value in the Dynamic Island, in your tint color |

- Offer controls for actions that pay off without opening the app; starting a Live Activity from a control works well.
- The symbol must carry the meaning alone (title and value often hidden). Toggles need on and off symbols (`door.garage.open` / `door.garage.closed`); animate state changes; animate indefinitely while a timed action runs.
- Update state on interaction, on completion, and by push.
- Pick a brand tint; the system applies it to the on state and the Action button display.
- If the title or value varies, provide placeholder text for the gallery. If configuration is needed (which light), prompt for it when the control is added.
- Action button hint text starts with a verb.
- On the locked device, redact sensitive title and value (and optionally show the off state); require unlocking for security-relevant actions (doors, car).
- Locked camera experience: reuse the app's camera UI; anything beyond capture requires unlocking; tell people how to add the control.

APIs: SwiftUI/WidgetKit `ControlWidget` with `StaticControlConfiguration` or `AppIntentControlConfiguration`, `ControlWidgetButton`, `ControlWidgetToggle`, `controlWidgetActionHint(_:)`, `promptsForUserConfiguration()`; App Intents `IntentAuthenticationPolicy`; `LockedCameraCapture`.

<!-- HIG: controls -->

## Status bar

Time, connectivity and battery along the top edge. On iPadOS 26 the menu bar, when revealed, occupies the same space.

- Its background is transparent: keep it legible and never let interactive content sit under it. Prefer the scroll edge effect (blur behind the status bar) over a solid band (`ScrollEdgeEffectStyle`, `UIScrollEdgeEffect`).
- Style follows the content: dark text over light content, light over dark. UIKit `preferredStatusBarStyle` (`.default`, `.darkContent`, `.lightContent`) plus `setNeedsStatusBarAppearanceUpdate()`; container controllers forward with `childForStatusBarStyle`. SwiftUI follows the color scheme of the content behind it (no direct style modifier).
- Hide it only temporarily for immersive full-screen media, games or reading (`statusBarHidden(_:)` / `prefersStatusBarHidden`), and let a simple gesture bring it back (a single tap in Photos). Never hide it permanently: people lose the time and connection status.

<!-- HIG: status-bars -->

## App Clips

A small, instantly launched part of the app (iPhone and iPad) for an in-the-moment task (rent a bike, order coffee, pay at a table) or a demo (first game level, one free workout). Launched from App Clip Codes, NFC tags, QR codes, Maps, Siri Suggestions, Safari Smart App Banners and App Clip cards, and links in Messages or other apps.

- Let people finish the task or the whole demo inside the clip. Only essential features; linear flow, few screens, no tab bars, settings or splash screens; open straight at the most relevant step.
- Native UI, no web views; keep it small and don't download more data at launch. No ads, no marketing-only clips.
- Don't require an account up front (offer Sign in with Apple after the task); pay with Apple Pay.
- Data can disappear between launches (the system removes inactive clips); store login data securely off device. No background operations.
- Recommend the full app once, at a natural pause, with `SKOverlay` (SwiftUI `appStoreOverlay(isPresented:configuration:)`), never mid-task or by push. The installed app replaces the clip: don't make people sign in again.
- Notifications: allowed for **8 hours** after launch, only about the task the person started; ask for longer permission only if the task spans more than a day.
- Platform providers powering many businesses: show the business's branding, not yours, and handle several businesses or locations.
- App Clip card: **1800×1200 px** PNG or JPEG, no transparency, photo or graphic (no UI screenshot, no text); title ≤ **30** characters, subtitle ≤ **56**; action verb **View** (media, information), **Play** (games) or **Open** (everything else).
- App Clip Codes: use only generated codes (App Store Connect or the App Clip Code Generator), unmodified, upright, unobstructed. NFC-integrated where people can reach the code, scan-only for posters and screens. Minimum size: **3/4 in (1.9 cm)** printed, **256×256 px** digital; embedded NFC tag at least **35 mm**; scanning distance to code size at most **20:1** (10:1 preferred). Add a call to action ("Scan to …", "Hold your iPhone near …").

<!-- HIG: app-clips -->
