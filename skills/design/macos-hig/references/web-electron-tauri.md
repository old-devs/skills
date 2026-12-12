# Building HIG-faithful macOS UI with web technologies (HTML/CSS mockups, Electron, Tauri)

Native SwiftUI/AppKit is the primary path for Mac apps; use this file only when the stack is Electron, Tauri or an HTML mockup.

Use this file when a Mac UI is built from HTML/CSS: a static mockup, an Electron app (Chromium) or a Tauri v2 app
(WKWebView). It says which parts must be native, gives a ready CSS token sheet with macOS values, window-chrome and
component recipes, keyboard wiring, and the web habits that make an app feel "not Mac". Sizes are in CSS px; at
default zoom on macOS 1 CSS px = 1 pt, so HIG point values carry over 1:1.

## Contents

- [1. Decide what web tech may draw](#1-decide-what-web-tech-may-draw)
- [2. Native surfaces in Electron and Tauri](#2-native-surfaces-in-electron-and-tauri)
- [3. Design tokens (CSS)](#3-design-tokens-css)
- [4. Window chrome](#4-window-chrome)
- [5. Interaction defaults: cursor, selection, focus, scrolling](#5-interaction-defaults-cursor-selection-focus-scrolling)
- [6. Component recipes](#6-component-recipes)
- [7. Keyboard](#7-keyboard)
- [8. Pitfalls: web and iOS habits to drop](#8-pitfalls-web-and-ios-habits-to-drop)

## 1. Decide what web tech may draw

<!-- HIG: windows, the-menu-bar, materials -->

**Acceptable:** the content area and in-window controls (sidebar, lists, tables, forms, inspectors, toolbars drawn
under a hidden/overlay title bar), and static mockups used to discuss a design.

**A web page can never fake** (so a browser mockup is a picture, not a prototype of these):

| Thing | Why web can't | What to do |
|---|---|---|
| The menu bar (Apple menu, app menu, menu bar extras) | It lives outside every window | Electron/Tauri: native menu API. Mockup: draw a static facsimile, labelled as such |
| Real vibrancy / behind-window blur | `backdrop-filter` blurs only the page's own pixels, never the desktop | Electron `vibrancy`, Tauri `windowEffects`; mockup: fake with a fixed tinted color |
| Window frame, shadow, resize edges, traffic-light behavior, full screen, Spaces, tabs | Owned by the window server | Use the real window; hide only the title bar |
| Services menu, Writing Tools, Dictation, Emoji & Symbols, spell-check UI | System text services | Native Edit menu (roles / predefined items) |
| Key/main/inactive window state across apps | Browser only knows page focus | Use window focus events (sec. 4) |
| Dock menu, notifications, open/save panels, alerts as sheets | System UI | Native APIs below |
| `Cmd-Q`, `Cmd-W`, `Cmd-N`, `Cmd-T` in a browser tab | The browser reserves them | Only testable in Electron/Tauri |

**Rules**
- Never draw your own window frame or traffic lights in a shipping app, since an imperfect imitation makes the app feel
  broken. Hide the title bar and let the system draw the buttons.
- Every command must exist in the native menu bar; in-page UI is a shortcut to it, not a replacement.
- Avoid shipping an in-window HTML menu bar that duplicates the real one (a Windows/Linux habit).

## 2. Native surfaces in Electron and Tauri

<!-- HIG: the-menu-bar, windows, materials, settings -->

API names below were checked against current Electron and Tauri v2 docs (December 2026).

| Surface | Electron (main process) | Tauri v2 |
|---|---|---|
| App menu bar | `Menu.buildFromTemplate()` + `Menu.setApplicationMenu(menu)`; roles `appMenu`, `fileMenu`, `editMenu`, `viewMenu`, `windowMenu`, `help` | `@tauri-apps/api/menu`: `Menu.new()`, `Submenu.new()`, `PredefinedMenuItem.new({ item: 'Copy' })`, `menu.setAsAppMenu()` (first submenu becomes the app menu) |
| Context menu | `webContents.on('context-menu', (e, params) => menu.popup({ frame: params.frame }))` | `contextmenu` DOM listener → `preventDefault()` → `menu.popup(new LogicalPosition(x, y))` |
| Alerts | `dialog.showMessageBox(win, {...})` (passing `win` makes it a sheet) | `@tauri-apps/plugin-dialog`: `message()`, `ask()`, `confirm()` |
| Open/Save | `dialog.showOpenDialog(win, …)`, `dialog.showSaveDialog(win, …)` | plugin-dialog `open()`, `save()` |
| Sheet with custom content | child `BrowserWindow({ parent: win, modal: true })` (presented as a sheet on macOS) | HTML sheet inside the window (sec. 6), or a separate window |
| Menu bar extra | `new Tray(image)`; template image (`fooTemplate.png` or `image.setTemplateImage(true)`) + `tray.setContextMenu(menu)` | `TrayIcon.new({ icon, iconAsTemplate: true, menu, showMenuOnLeftClick: true })` |
| Notifications | `new Notification({ title, body }).show()` | `@tauri-apps/plugin-notification`: `sendNotification()` |
| Title bar | `titleBarStyle: 'hiddenInset'` (or `'hidden'`) + `trafficLightPosition: { x, y }` | `"titleBarStyle": "Overlay"` (JS: `'overlay'`), `"hiddenTitle": true`, `trafficLightPosition` (2.4+, needs Overlay + decorations) |
| Window material | `vibrancy: 'sidebar' \| 'titlebar' \| 'header' \| 'sheet' \| 'window' \| 'hud' \| 'popover' \| 'menu' \| 'content' \| 'under-window' \| 'under-page' …` + `visualEffectState: 'followWindow' \| 'active' \| 'inactive'` | `"transparent": true` + `"windowEffects": { "effects": ["sidebar"], "state": "followsWindowActiveState", "radius": … }`; Tauri also offers Liquid Glass effects on macOS 26 with a material fallback for 15 and below |
| Document state | `win.setRepresentedFilename(path)`, `win.setDocumentEdited(true)` (dot in close button) | title text + your own edited indicator |
| Accent / appearance | `systemPreferences.getAccentColor()` (RRGGBBAA), `nativeTheme.shouldUseDarkColors`, `nativeTheme.prefersReducedTransparency`, `nativeTheme.themeSource = 'system'` | CSS media queries in WKWebView; `getCurrentWindow().theme()` |

**Menu wiring rules**
- Menu order: *AppName*, File, Edit, Format, View, app-specific, Window, Help. Provide View and Window menus even for a
  one-window app (Window needs Minimize and Zoom for Full Keyboard Access).
- App menu: About *App* (alone in first group) · Settings… `Cmd-,` · app items · Services · Hide *App* `Cmd-H`, Hide
  Others `Opt-Cmd-H`, Show All · Quit *App* `Cmd-Q`. Electron's `appMenu` role builds this; add Settings yourself.
- Use roles / predefined items for Undo, Redo, Cut, Copy, Paste, Paste and Match Style, Delete, Select All, Minimize,
  Zoom, Bring All to Front, Enter Full Screen; they get system behavior, shortcuts and Writing Tools/Dictation hooks.
- Disable, don't hide, items that don't apply right now. Show/Hide items reflect current state ("Hide Sidebar" when
  shown). Ellipsis (…) on items that need more input.
- Settings: open from the app menu with `Cmd-,`; don't put a gear in the toolbar. Settings window: non-customizable
  toolbar of panes, title = pane name (or "*App* Settings" if single pane), minimize/zoom disabled
  (`minimizable: false, maximizable: false` in Electron; `"minimizable": false, "maximizable": false` in Tauri),
  reopen on the last pane.
- Tray (menu bar extra): monochrome template icon (menu bar is 24 pt tall); show a **menu**, not a popover, unless
  the feature is too complex for a menu. Let people turn the extra on/off in Settings.

**Window config starting points**

```js
// Electron
new BrowserWindow({
  width: 1000, height: 680, minWidth: 640, minHeight: 420,
  titleBarStyle: 'hiddenInset',          // traffic lights inset for a 52 px unified toolbar
  trafficLightPosition: { x: 20, y: 18 }, // tune so the lights are vertically centered in your toolbar
  vibrancy: 'sidebar', visualEffectState: 'followWindow',
  backgroundColor: '#00000000',           // let vibrancy show where the page is transparent
  show: false,                            // show on 'ready-to-show' to avoid a white flash in Dark Mode
});
```

```json
// tauri.conf.json → app.windows[0]   (transparent windows on macOS also need "macOSPrivateApi": true under "app")
{ "titleBarStyle": "Overlay", "hiddenTitle": true, "transparent": true,
  "windowEffects": { "effects": ["sidebar"], "state": "followsWindowActiveState" },
  "width": 1000, "height": 680, "minWidth": 640, "minHeight": 420 }
```

With vibrancy, keep `html, body` transparent and paint opaque backgrounds only on the content pane; the sidebar
region stays transparent so the material shows. Tauri `data-tauri-drag-region` needs the
`core:window:allow-start-dragging` permission; `setTitleBarStyle()` at runtime needs
`core:window:allow-set-title-bar-style`.

**Avoid:** custom-drawn traffic lights; `frame: false` / `decorations: false` for a normal document window; a
hamburger or in-page menu as the only route to commands; leaving Chromium's default context menu (Inspect, Reload) in
production.

## 3. Design tokens (CSS)

<!-- HIG: typography, color, dark-mode, accessibility, layout -->

Sources: type scale, minimum sizes, system colors and accessibility sizes are from the HIG. Label/background/selection
values and control metrics are **approximations** of AppKit's dynamic colors and macOS 26 controls; tune them against
a screenshot of a native app on the target macOS version. Never hard-code these where a real system value is
available (WebKit system colors, Electron `systemPreferences`).

```css
:root {
  color-scheme: light dark;               /* native scrollbars, form controls, Canvas colors follow appearance */
  /* ---------- Type (macOS has no Dynamic Type; default 13, minimum 10) ---------- */
  --font: -apple-system, BlinkMacSystemFont, system-ui, "SF Pro Text", "Helvetica Neue", sans-serif;
  --font-mono: ui-monospace, "SF Mono", Menlo, monospace;
  --font-rounded: ui-rounded, var(--font);          /* WebKit only; falls back elsewhere */
  --font-serif: ui-serif, "New York", Georgia, serif;/* WebKit only */
  /*            size / line-height  weight   (emphasized weight) */
  --t-large-title: 400 26px/32px var(--font);   /* bold */
  --t-title1:      400 22px/26px var(--font);   /* bold */
  --t-title2:      400 17px/22px var(--font);   /* bold */
  --t-title3:      400 15px/20px var(--font);   /* semibold */
  --t-headline:    700 13px/16px var(--font);   /* heavy */
  --t-body:        400 13px/16px var(--font);   /* semibold */
  --t-callout:     400 12px/15px var(--font);   /* semibold */
  --t-subheadline: 400 11px/14px var(--font);   /* semibold */
  --t-footnote:    400 10px/13px var(--font);   /* semibold */
  --t-caption1:    400 10px/13px var(--font);   /* medium */
  --t-caption2:    500 10px/13px var(--font);   /* semibold */
  /* HIG macOS tracking (use if text looks looser/tighter than native at the same size) */
  --track-10: .12px; --track-11: .06px; --track-12: 0; --track-13: -.08px;
  --track-15: -.23px; --track-17: -.43px; --track-22: -.26px; --track-26: .22px;
  /* ---------- System colors (HIG table, light default) ---------- */
  --red:#FF383C; --orange:#FF8D28; --yellow:#FFCC00; --green:#34C759; --mint:#00C8B3; --teal:#00C3D0;
  --cyan:#00C0E8; --blue:#0088FF; --indigo:#6155F5; --purple:#CB30E0; --pink:#FF2D55; --brown:#AC7F5E;
  --gray:#8E8E93;   /* same in dark; HIG lists grays for iOS only; macOS approximation */
  --accent: var(--blue);  --accent-text: #FFFFFF;   /* overridden at runtime with the user's accent, see below */
  /* ---------- Labels (approx. NSColor) ---------- */
  --label: rgba(0,0,0,.85);  --label-secondary: rgba(0,0,0,.50);  --label-tertiary: rgba(0,0,0,.26);
  --label-quaternary: rgba(0,0,0,.10);  --placeholder: rgba(0,0,0,.25);  --link: #0068DA;
  /* ---------- Surfaces (approx.) ---------- */
  --window-bg: #ECECEC;          /* windowBackgroundColor */
  --content-bg: #FFFFFF;         /* controlBackgroundColor / textBackgroundColor */
  --under-page-bg: #969696;      --control-bg: #FFFFFF;  /* controlColor */
  --sidebar-bg: rgba(232,232,232,.80);  --toolbar-bg: rgba(246,246,246,.80);  /* fake material, no vibrancy */
  --control-border: rgba(0,0,0,.15);  --separator: rgba(0,0,0,.10);  --grid: #E6E6E6;
  --row-alt: #F4F5F5;            /* alternatingContentBackgroundColors[1] */
  --fill-hover: rgba(0,0,0,.05);  --fill-pressed: rgba(0,0,0,.10);
  /* ---------- Selection (approx.) ---------- */
  --sel-bg: color-mix(in srgb, var(--accent) 88%, black);  /* selectedContentBackgroundColor */
  --sel-text: #FFFFFF;                                      /* alternateSelectedControlTextColor */
  --sel-bg-unemph: #DCDCDC;  --sel-text-unemph: var(--label); /* unemphasized: inactive window / unfocused list */
  --text-sel-bg: color-mix(in srgb, var(--accent) 30%, white); /* selectedTextBackgroundColor */
  /* Focus ring (keyboardFocusIndicatorColor, approx.) */
  --focus-ring: color-mix(in srgb, var(--accent) 50%, transparent);  --focus-ring-width: 3px;
  /* ---------- Shape & size (approx. macOS 26; tune) ---------- */
  --ctl-h-mini: 16px;  --ctl-h-small: 20px;  --ctl-h-regular: 24px;  --ctl-h-large: 28px;  --ctl-h-xl: 36px;
  --ctl-r-mini: 4px;   --ctl-r-small: 5px;   --ctl-r-regular: 6px;   --ctl-r-large: 7px;   --ctl-r-xl: 10px;
  --r-row: 6px;        /* sidebar/list selection */
  --r-popover: 10px;   --r-sheet: 16px;   --r-window: 16px;  /* ~10px on macOS 11–15 */
  /* ---------- Spacing: 8-pt grid, 20-pt window margins ---------- */
  --sp-1: 4px; --sp-2: 8px; --sp-3: 12px; --sp-4: 16px; --sp-5: 20px; --sp-6: 24px; --sp-8: 32px;
  --margin-window: 20px;   /* content inset from window edges */
  --gap-bezeled: 12px;  --gap-borderless: 24px;   /* HIG padding around bezeled / borderless elements */
  --hit-min: 20px;  --hit-default: 28px;          /* HIG macOS control size: minimum / default */
  /* ---------- Chrome metrics (approx.) ---------- */
  --titlebar-h: 28px;  --toolbar-h: 52px;  --toolbar-h-compact: 38px;   /* plain / unified / compact */
  --sidebar-w: 220px;  /* typical 180–280 */  --row-h-table: 24px;
  --row-h-sidebar: 28px;   /* "medium" sidebar icon size (General settings); small ≈24, large ≈32 */
  --dur-fast: 120ms; --dur: 200ms; --ease: cubic-bezier(.25,.1,.25,1);   /* motion */
  --shadow-popover: 0 0 0 .5px rgba(0,0,0,.12), 0 8px 24px rgba(0,0,0,.18);
  --shadow-sheet:   0 0 0 .5px rgba(0,0,0,.12), 0 20px 50px rgba(0,0,0,.30);
}

@media (prefers-color-scheme: dark) {
  :root {
    --red:#FF4245; --orange:#FF9230; --yellow:#FFD600; --green:#30D158; --mint:#00DAC3; --teal:#00D2E0;
    --cyan:#3CD3FE; --blue:#0091FF; --indigo:#6D7CFF; --purple:#DB34F2; --pink:#FF375F; --brown:#B78A66;
    --label: rgba(255,255,255,.85);  --label-secondary: rgba(255,255,255,.55);
    --label-tertiary: rgba(255,255,255,.25);  --label-quaternary: rgba(255,255,255,.10);
    --placeholder: rgba(255,255,255,.25);  --link: #419CFF;
    --window-bg: #323232;  --content-bg: #1E1E1E;  --under-page-bg: #282828;  --control-bg: rgba(255,255,255,.25);
    --sidebar-bg: rgba(40,40,40,.80);  --toolbar-bg: rgba(45,45,45,.80);
    --control-border: rgba(255,255,255,.12);  --separator: rgba(255,255,255,.10);  --grid: #1A1A1A;
    --row-alt: rgba(255,255,255,.05);  --fill-hover: rgba(255,255,255,.07);  --fill-pressed: rgba(255,255,255,.14);
    --sel-bg-unemph: #464646;  --text-sel-bg: color-mix(in srgb, var(--accent) 45%, black);
    --shadow-popover: 0 0 0 .5px rgba(255,255,255,.12), 0 8px 24px rgba(0,0,0,.45);
    --shadow-sheet:   0 0 0 .5px rgba(255,255,255,.12), 0 20px 50px rgba(0,0,0,.60);
  }
}

@media (prefers-contrast: more) {            /* Increase Contrast, light */
  :root {
    --red:#E9152D; --orange:#C55300; --yellow:#A16A00; --green:#008932; --mint:#008575; --teal:#008198;
    --cyan:#007EAE; --blue:#1E6EF4; --indigo:#564ADE; --purple:#B02FC2; --pink:#E7124D; --brown:#956D51; --gray:#6C6C70;
    --label: #000; --label-secondary: rgba(0,0,0,.70); --label-tertiary: rgba(0,0,0,.50);
    --separator: rgba(0,0,0,.35); --control-border: rgba(0,0,0,.50);
    --sidebar-bg: #E8E8E8; --toolbar-bg: #F6F6F6;   /* opaque */
  }
}
@media (prefers-contrast: more) and (prefers-color-scheme: dark) {
  :root {
    --red:#FF6165; --orange:#FFA056; --yellow:#FEDF43; --green:#4AD968; --mint:#54DFCB; --teal:#3BDDEC;
    --cyan:#6DD9FF; --blue:#5CB8FF; --indigo:#A7AAFF; --purple:#EA8DFF; --pink:#FF8AC4; --brown:#DBA679; --gray:#AEAEB2;
    --label: #FFF; --label-secondary: rgba(255,255,255,.75); --label-tertiary: rgba(255,255,255,.50);
    --separator: rgba(255,255,255,.40); --control-border: rgba(255,255,255,.50);
    --sidebar-bg: #282828; --toolbar-bg: #2D2D2D;
  }
}
@media (prefers-reduced-transparency: reduce) {   /* Chromium yes; WebKit: feature-detect, or bridge from native */
  :root { --sidebar-bg: var(--window-bg); --toolbar-bg: var(--window-bg); }
  .material { backdrop-filter: none !important; }
}
@media (prefers-reduced-motion: reduce) {   /* replace slides/zooms with fades or nothing */
  :root { --dur-fast: 0ms; --dur: 0ms; } *, ::before, ::after { transition-duration: 0ms !important; animation-duration: 0ms !important; }
}

html { font: var(--t-body); letter-spacing: var(--track-13); color: var(--label); }
```

**Accent color.** macOS lets people pick the accent; your app's accent applies only when they choose "multicolor".
- Electron: read `systemPreferences.getAccentColor()` in main at startup, send it to the renderer, set
  `document.documentElement.style.setProperty('--accent', '#' + rgba)`; re-read when it changes (on macOS e.g. via
  `systemPreferences.subscribeNotification('AppleColorPreferencesChangedNotification', …)`; verify on your version).
- Standard CSS `AccentColor` / `AccentColorText` exist (Safari supports them; Chromium support varies) but browsers may
  return a fixed value for privacy; use `@supports (color: AccentColor)` only as a fallback layer.
- WebKit (Safari, Tauri's WKWebView) also knows **non-standard** `-apple-system-*` colors that track the real system
  values, e.g. `-apple-system-blue` (and other hues), `-apple-system-label`, `-apple-system-secondary-label`,
  `-apple-system-tertiary-label`, `-apple-system-quaternary-label`, `-apple-system-control-background`,
  `-apple-system-control-accent`, `-apple-system-selected-content-background`, `-apple-system-separator`, plus
  `-webkit-focus-ring-color`. Not available in Chromium/Electron, not standardized, list not exhaustively verified:
  gate each with `CSS.supports('color', '-apple-system-label')` and keep the token fallbacks above.

**Color rules**
- Use semantic tokens by purpose (`--separator` never as text, `--label-secondary` never as a background).
- Follow the system appearance; don't add an in-app Light/Dark switch (Electron: `nativeTheme.themeSource = 'system'`).
- Contrast at least 4.5:1 for text up to 17 px, 3:1 for 18 px+ or bold; aim for 7:1 on custom small text.
- Don't convey state with color alone: add a symbol, label or shape.
- Neutral custom backgrounds (no color state) may be slightly translucent so graphite-accent desktop tinting shows
  through; colored states stay opaque.

## 4. Window chrome

<!-- HIG: windows, toolbars, sidebars, materials -->

**Anatomy (unified toolbar, the default for a main window):** one 52 px band holding traffic lights, sidebar toggle,
title, items and search; below it a full-height translucent sidebar on the leading side and an opaque content area.

| Element | Value (approx.) |
|---|---|
| Traffic lights | 12 px circles, 8 px gap (20 px center-to-center), first center ≈ 20 px from left in a 52 px toolbar, vertically centered; ≈ 13 px from left / centered in a 28 px plain title bar |
| Active colors | close `#FF5F57`, minimize `#FEBC2E`, zoom `#28C840`, each with a 0.5 px darker rim (≈ `#E0443E`, `#DEA123`, `#1AAB29`) |
| Inactive colors | all three neutral gray: light ≈ `#DDDDDD` with `rgba(0,0,0,.12)` rim, dark ≈ `rgba(255,255,255,.18)` |
| Toolbar | 52 px; compact 38 px; title 15 px semibold (Title 3, emphasized), leading-aligned after the sidebar toggle; under 15 characters |
| Plain title bar | 28 px; title 13 px semibold, centered |
| Leading-edge reserve | ≈ 78 px for the three lights before the first toolbar item |
| Separator under toolbar | 0.5–1 px `--separator`, or none when content scrolls under (scroll-edge effect) |

- In Electron/Tauri the system draws the lights; only **reserve space** (`padding-left: 78px` in the toolbar). Draw
  them yourself only in a browser mockup.
- Title: the document or view name, not the app name. Toolbar groups: leading (sidebar toggle, back/forward, title),
  center (customizable common actions), trailing (inspector toggle, search, one prominent primary action).
- Every toolbar item must also be a menu command, since people can hide the toolbar.
- Sidebar sits on a material that extends under the toolbar (full-height sidebar); content area is opaque.
- On macOS 26 toolbar items sit in floating glass capsules over content and the sidebar is an inset floating panel;
  emulate with `backdrop-filter: blur(20px) saturate(180%)` on a translucent fill in mockups only.

**Inactive window.** When the window isn't key: lights turn gray, materials lose vibrancy (look flat and opaque),
selection becomes unemphasized gray, prominent buttons lose accent fill, title text dims to `--label-tertiary`.

```js
// Browser / Electron renderer / Tauri: toggle a class on window focus
const setActive = (on) => document.documentElement.classList.toggle('inactive', !on);
addEventListener('focus', () => setActive(true));
addEventListener('blur',  () => setActive(false));
setActive(document.hasFocus());
// Tauri alternative: getCurrentWindow().onFocusChanged(({ payload }) => setActive(payload));
```

```css
.inactive .sidebar { background: var(--window-bg); }          /* fake material only */
.inactive .window-title { color: var(--label-tertiary); }
.inactive .btn.default { background: var(--control-bg); color: var(--label); }  /* selection: see sidebar recipe */
```

**Drag regions.** The toolbar background must move the window; its controls must not.

```css
.toolbar            { -webkit-app-region: drag; }      /* Electron (Chromium); children inherit */
.toolbar :is(button, input, select, a, [role=button]) { -webkit-app-region: no-drag; }
```
```html
<header class="toolbar" data-tauri-drag-region>   <!-- Tauri: only the element itself drags, not its children -->
  <h1 class="window-title" data-tauri-drag-region>Inbox</h1>
  <button class="tb-btn" aria-label="New Message">…</button>
</header>
```
Double-click on the drag area must zoom/minimize per the user's setting; the native drag region handles this, so don't
reimplement it.

**Bottom bars:** avoid. People push windows partly below the screen edge; keep only small status info there (item
count, free space), never critical controls. Same for the bottom of a sidebar.

**Avoid:** app name as window title; toolbar backgrounds with color; borders around toolbar symbols; content hidden
under the camera housing at the top edge in full screen (use the system full-screen).

## 5. Interaction defaults: cursor, selection, focus, scrolling

<!-- HIG: pointing-devices, accessibility, keyboards, scroll-views -->

```css
html, body { height: 100%; margin: 0; overflow: hidden; overscroll-behavior: none; }   /* app shell never bounces */
body { background: transparent; cursor: default; -webkit-user-select: none; user-select: none; }
.content, .scroll { overflow: auto; overscroll-behavior: contain; }  /* elastic scrolling stays inside content */
:is(p, td, .selectable, input, textarea, [contenteditable]) { -webkit-user-select: text; user-select: text; }
img, svg { -webkit-user-drag: none; }

button, [role=button], select, summary, label { cursor: default; }   /* arrow, NOT the pointing hand */
a[href] { cursor: pointer; text-decoration: none; color: var(--link); } /* hand only for real links */
a[href]:hover { text-decoration: none; }
input[type=text], input[type=search], textarea { cursor: text; }

:focus { outline: none; }
:focus-visible { outline: var(--focus-ring-width) solid var(--focus-ring); outline-offset: 0; }
/* text fields: ring hugs the bezel; buttons: ring follows the button radius (outline follows border-radius in
   current Chromium and WebKit) */
```

- **Pointer shapes** (CSS ↔ macOS): `default` = arrow; `text` = I-beam; `pointer` = pointing hand (links only);
  `grab`/`grabbing` = open/closed hand (draggable canvas); `crosshair` = rectangular selection; `col-resize` /
  `row-resize` = split dividers; `ew-resize`/`ns-resize` etc. = frame edges; `not-allowed` = drop not permitted;
  `copy` = Option-drag copy; `alias` = drag link; `zoom-in`/`zoom-out`; `context-menu` only while Control is held.
- **Hover:** subtle fill change on borderless toolbar items only; push buttons don't change on hover. Always show a
  pressed state (`:active` darker fill). No hover underlines, no scale/lift animations.
- **Tooltips:** give every icon-only control a `title` (native tooltip) and an `aria-label`.
- **Scroll bars:** leave them native. Don't style `::-webkit-scrollbar`, don't force always-visible bars, since macOS shows
  overlay bars per the user's "Show scroll bars" setting. `color-scheme` makes them match Dark Mode.
- **Context menus:** right-click on any object offers its common commands: native menu in Electron/Tauri; in
  production suppress the webview's default menu everywhere else.
- **Touch-capable Macs:** controls revealed only on hover need a tap-to-reveal path and a context-menu equivalent.
- **Sizes:** default hit target 28×28, never below 20×20; ~12 px around bezeled controls, ~24 px around
  borderless ones.

## 6. Component recipes

<!-- HIG: buttons, toggles, segmented-controls, pop-up-buttons, search-fields, sidebars, lists-and-tables, toolbars, sheets, popovers, alerts -->

Prefer native form elements where they render as AppKit: in WKWebView (Tauri, Safari) `<input type=checkbox>`,
`<input type=radio>`, `<select>`, `<input type=search>`, `<input type=range>` look close to native with
`appearance: auto` and `accent-color: var(--accent)`. In Chromium (Electron) they look like Chrome controls, so style
them as below, but `<select>` still opens a **native macOS menu** there, so keep using it for pop-up buttons.

**Push button (bordered / default)**: label in title case starting with a verb; "…" if it opens more UI. One default
button per view, on the trailing side; it answers Return. Never make a destructive action the default.

```css
.btn { font: var(--t-body); height: var(--ctl-h-regular); padding: 0 12px; min-width: 64px;
  border: 0; border-radius: var(--ctl-r-regular); color: var(--label); background: var(--control-bg);
  box-shadow: 0 0 0 .5px var(--control-border), 0 .5px 1px rgba(0,0,0,.08); cursor: default; }
.btn:active { background: color-mix(in srgb, var(--control-bg), black 10%); }
.btn.default { background: var(--accent); color: var(--accent-text); box-shadow: none; }
.btn.default:active { background: color-mix(in srgb, var(--accent), black 15%); }
.btn.destructive { color: var(--red); }          /* only when the person didn't deliberately choose it */
.btn:disabled { color: var(--label-tertiary); }
.btn.small { height: var(--ctl-h-small); border-radius: var(--ctl-r-small); font-size: 11px; padding: 0 8px; }
```

**Checkbox**: 14 px square, title on the trailing side; supports mixed (`indeterminate`). Use for single on/off and
for hierarchies of settings (indent dependents).

```css
.checkbox { appearance: none; width: 14px; height: 14px; margin: 0 6px 0 0; vertical-align: -2px;
  border-radius: 3.5px; background: var(--control-bg); box-shadow: inset 0 0 0 .5px var(--control-border); }
.checkbox:checked, .checkbox:indeterminate { background: var(--accent) center/10px no-repeat; box-shadow: none; }
.checkbox:checked { background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 10'%3E%3Cpath d='M2 5.2l2 2 4-4.6' fill='none' stroke='white' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E"); }
.checkbox:indeterminate { background-image: linear-gradient(white, white); background-size: 8px 1.6px; }
```

**Switch**: for an emphasized setting that controls a group; don't swap existing checkboxes for switches; only in the
window body (never toolbar). Regular ≈ 38×22, mini ≈ 26×15 (use mini in grouped form rows).

```css
.switch { appearance: none; width: 38px; height: 22px; border-radius: 11px; position: relative;
  background: var(--label-quaternary); transition: background var(--dur) var(--ease); }
.switch::after { content: ""; position: absolute; top: 1px; left: 1px; width: 20px; height: 20px; border-radius: 50%;
  background: #fff; box-shadow: 0 1px 2px rgba(0,0,0,.25); transition: transform var(--dur) var(--ease); }
.switch:checked { background: var(--accent); }
.switch:checked::after { transform: translateX(16px); }
```

**Segmented control**: switches views in a toolbar or inspector, or picks one of a few modes; use a tab view for
switching content in the window body. Tooltip per segment if icon-only.

```html
<div class="segmented" role="radiogroup" aria-label="View">
  <button role="radio" aria-checked="true">Icons</button><button role="radio" aria-checked="false">List</button>
</div>
```
```css
.segmented { display: inline-flex; padding: 1px; gap: 1px; border-radius: var(--ctl-r-regular);
  background: var(--fill-hover); box-shadow: inset 0 0 0 .5px var(--control-border); }
.segmented > button { font: var(--t-body); height: calc(var(--ctl-h-regular) - 2px); padding: 0 10px; border: 0;
  border-radius: calc(var(--ctl-r-regular) - 1px); background: transparent; color: var(--label); cursor: default; }
.segmented > [aria-checked=true] { background: var(--control-bg); box-shadow: 0 .5px 1.5px rgba(0,0,0,.2); }
```

**Pop-up button**: choose one of a list of mutually exclusive options (more than ~5 radio buttons → pop-up).
Use `<select>` so the menu is native; draw only the closed state.

```css
.popup { appearance: none; font: var(--t-body); height: var(--ctl-h-regular); padding: 0 24px 0 10px;
  border: 0; border-radius: var(--ctl-r-regular); color: var(--label); background: var(--control-bg)
  url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 8 12'%3E%3Cpath d='M1 4.5L4 1.5 7 4.5M1 7.5L4 10.5 7 7.5' fill='none' stroke='gray' stroke-width='1.4' stroke-linecap='round'/%3E%3C/svg%3E")
  right 8px center/7px no-repeat; box-shadow: 0 0 0 .5px var(--control-border), 0 .5px 1px rgba(0,0,0,.08); }
```
(A pull-down menu of *commands* uses a single down-chevron and a fixed title instead.)

**Search field**: placeholder "Search", magnifier leading, clear button trailing when non-empty; in a toolbar it sits
at the trailing edge. `Opt-Cmd-F` focuses it; Esc clears.

```css
.search { font: var(--t-body); height: var(--ctl-h-regular); width: 200px; padding: 0 8px 0 26px;
  border: 0; border-radius: calc(var(--ctl-h-regular) / 2); color: var(--label); background: var(--fill-hover)
  url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 14 14'%3E%3Ccircle cx='6' cy='6' r='4.5' fill='none' stroke='gray' stroke-width='1.5'/%3E%3Cpath d='M9.5 9.5L13 13' stroke='gray' stroke-width='1.5' stroke-linecap='round'/%3E%3C/svg%3E")
  9px center/12px no-repeat; }
.search::placeholder { color: var(--placeholder); }
```

**Sidebar (source list)**: leading side, at most two levels, short section titles, 16 px symbols tinted with the
accent (fixed colors only when the color carries meaning). Selection: accent fill + white text when the list has focus
in the key window; unemphasized gray fill + label text otherwise.

```html
<nav class="sidebar material" aria-label="Sidebar">
  <div class="sb-section">Favorites</div>
  <ul role="listbox" tabindex="0">
    <li role="option" class="row selected" aria-selected="true"><svg class="sb-icon">…</svg>Inbox<span class="badge">12</span></li>
    <li role="option" class="row"><svg class="sb-icon">…</svg>Drafts</li>
  </ul>
</nav>
```
```css
.sidebar { width: var(--sidebar-w); padding: var(--toolbar-h) 10px 10px; background: var(--sidebar-bg);
  backdrop-filter: blur(30px) saturate(180%); }    /* fake only; drop when using real vibrancy */
.sb-section { font: 700 11px/14px var(--font); color: var(--label-tertiary); padding: 10px 8px 4px; }
.sidebar .row { display: flex; align-items: center; gap: 6px; height: var(--row-h-sidebar); padding: 0 8px;
  border-radius: var(--r-row); color: var(--label); }
.sb-icon { width: 16px; height: 16px; color: var(--accent); flex: none; }
.badge { margin-left: auto; font: var(--t-subheadline); color: var(--label-secondary); }
.row.selected { background: var(--sel-bg-unemph); }
[role=listbox]:focus-within .row.selected { background: var(--sel-bg); color: var(--sel-text); }
[role=listbox]:focus-within .row.selected .sb-icon,
[role=listbox]:focus-within .row.selected .badge { color: var(--sel-text); }
.inactive .row.selected { background: var(--sel-bg-unemph) !important; color: var(--label) !important; }
[role=listbox]:focus-visible { outline: none; }   /* selection itself shows focus in lists */
```

**Table**: sortable headers (click again to reverse), resizable columns, alternating rows in multicolumn tables,
outline view (disclosure triangles) for hierarchy. Header 11 px, cells 13 px, rows 24 px.

```css
.table { width: 100%; border-collapse: collapse; font: var(--t-body); background: var(--content-bg); }
.table th { position: sticky; top: 0; height: 28px; padding: 0 8px; text-align: left; font: 400 11px/14px var(--font);
  color: var(--label-secondary); background: var(--content-bg); border-bottom: 1px solid var(--separator);
  border-right: 1px solid var(--separator); }
.table th[aria-sort]::after { content: " ⌃"; font-size: 9px; }           /* or a chevron SVG */
.table th[aria-sort=descending]::after { content: " ⌄"; }
.table td { height: var(--row-h-table); padding: 0 8px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.table tbody tr:nth-child(even) { background: var(--row-alt); }
.table tr[aria-selected=true] { background: var(--sel-bg-unemph); }
.table:focus-within tr[aria-selected=true] { background: var(--sel-bg); color: var(--sel-text); }
.table td.num { text-align: right; font-variant-numeric: tabular-nums; }
```

**Toolbar items**: borderless symbols (no circle outlines), ~28×28 hit area, grouped by function; text-labelled
actions separated by fixed space; at most one prominent (accent) action, trailing.

```css
.toolbar { display: flex; align-items: center; gap: 8px; height: var(--toolbar-h); padding: 0 12px 0 78px;
  background: var(--toolbar-bg); border-bottom: .5px solid var(--separator); }
.tb-btn { width: 28px; height: 28px; display: grid; place-items: center; border: 0; border-radius: 6px;
  background: transparent; color: var(--label-secondary); cursor: default; }
.tb-btn:hover { background: var(--fill-hover); }
.tb-btn:active, .tb-btn[aria-pressed=true] { background: var(--fill-pressed); color: var(--label); }
.tb-btn svg { width: 17px; height: 17px; }
.toolbar .spacer { flex: 1; }
```
SF Symbols can't be loaded as a web font; export SVGs only as the SF Symbols license allows, otherwise use an outline
icon set of matching weight (~1.5 px stroke at 17 px).

**Sheet**: task-scoped modal attached to its window; parent is dimmed and blocked, other windows stay usable. In
Electron prefer a native sheet (`dialog` with a parent, or a modal child window); in Tauri/mockups:

```css
.sheet-backdrop { position: fixed; inset: var(--toolbar-h) 0 0 0; background: rgba(0,0,0,.10);
  display: grid; justify-items: center; align-items: start; }
.sheet { margin-top: 8px; width: min(520px, 90vw); padding: var(--sp-5); border-radius: var(--r-sheet);
  background: var(--window-bg); box-shadow: var(--shadow-sheet); animation: sheet-in var(--dur) var(--ease); }
.sheet footer { display: flex; justify-content: flex-end; gap: 8px; margin-top: var(--sp-5); }  /* Cancel, then default */
@keyframes sheet-in { from { transform: translateY(-12px); opacity: 0; } }
```
Esc / `Cmd-.` = Cancel; Return = default button; move focus into the sheet and restore it on close. Use a panel
(non-modal window) instead when people must repeatedly act and watch results (e.g. Find and Replace).

**Popover**: transient, anchored with an arrow to the control that opened it; closes on outside click or Esc.

`.popover { position: absolute; min-width: 220px; padding: 12px; border-radius: var(--r-popover); background:
var(--window-bg); box-shadow: var(--shadow-popover); }` plus a 12 px rotated-square arrow toward the anchor. Use the
native `popover` attribute or `<dialog>` for light-dismiss and focus handling.

**Alert**: in Electron/Tauri always use the native dialog. For mockups: ≈ 260 px wide, app icon 64 px centered on
top, bold 13 px title, 11 px informative text, buttons stacked full width (or side by side when two short titles),
default on top/trailing, Cancel bottom/leading. Titles are specific verbs ("Delete", "Replace"), "OK" only for purely
informational alerts, "Cancel" always for cancel. Caution symbol only for unexpected data loss. Optional suppression
checkbox ("Don't ask again") and Help button. Don't alert for common undoable actions.

**Avoid:** two prominent buttons side by side differing only in size; switches/checkboxes/radio buttons in a toolbar;
square/image/help buttons in the window frame; more than one help button per window; segmented controls as the main
window's tab strip; HTML dropdowns that replace native menus; modal overlays that cover the whole window including the
toolbar.

## 7. Keyboard

<!-- HIG: keyboards, the-menu-bar, focus-and-selection, accessibility -->

On Mac, **Command** is the primary modifier, so never ship `Ctrl+S` on macOS. Electron accelerators: `CmdOrCtrl+S`;
Tauri menu items take `accelerator: 'CmdOrCtrl+S'`. Put shortcuts on **menu items** (native menus fire even when the
webview has focus and show the glyphs), and don't also bind the same keys in page JS. In a browser mockup check
`event.metaKey`.

| Shortcut | Command | Shortcut | Command |
|---|---|---|---|
| `Cmd-N` | New *item* | `Cmd-Z` / `Shift-Cmd-Z` | Undo / Redo |
| `Cmd-O` | Open… | `Cmd-X` `Cmd-C` `Cmd-V` | Cut / Copy / Paste |
| `Cmd-S` | Save | `Opt-Shift-Cmd-V` | Paste and Match Style |
| `Shift-Cmd-S` | Duplicate / Save As… | `Cmd-A` | Select All |
| `Cmd-W` | Close window/tab | `Cmd-F` | Find |
| `Opt-Cmd-W` | Close all windows | `Cmd-G` / `Shift-Cmd-G` | Find Next / Previous |
| `Cmd-P` / `Shift-Cmd-P` | Print… / Page Setup… | `Cmd-E` | Use Selection for Find |
| `Cmd-,` | Settings… | `Opt-Cmd-F` | Focus search field |
| `Cmd-H` / `Opt-Cmd-H` | Hide app / Hide others | `Cmd-I` | Get Info (or Italic) |
| `Cmd-Q` | Quit | `Opt-Cmd-I` | Show inspector |
| `Cmd-M` / `Opt-Cmd-M` | Minimize / Minimize all | `Opt-Cmd-T` | Show/Hide toolbar |
| `Ctrl-Cmd-F` | Enter/Exit Full Screen | `Cmd-?` | Help menu |
| `` Cmd-` `` | Next window of app | `Cmd-T` | Fonts (or New Tab in tabbed apps) |
| `Esc`, `Cmd-.` | Cancel | `Return` | Default button |

Show/Hide Sidebar: Apple's own apps use `Ctrl-Cmd-S` (convention, not in the HIG table); keep it in the View menu.

**Rules**
- Don't repurpose standard shortcuts; don't make a new shortcut by adding a modifier to an unrelated existing one.
- Custom shortcuts only for frequent app commands; Command first, Shift as secondary, Option sparingly, avoid Control.
- Display modifiers in the order Control, Option, Shift, Command (`⌃⌥⇧⌘`); write `Cmd-?`, not `Shift-Cmd-/`.
- Leave Control-F1…F7, `Cmd-Space`, `Cmd-Tab`, screenshot shortcuts and other system chords alone.

**Focus management**
- Tab / Shift-Tab move through controls; Ctrl-Tab moves between groups or out of a table. Support Full Keyboard
  Access: every control reachable, visible `:focus-visible` ring (sec. 5).
- Lists, tables, sidebars: one tab stop each (roving `tabindex`), arrows move selection, Shift-arrow extends,
  `Cmd-A` selects all, type-to-select by first letters, Space for Quick Look-style preview if you offer one,
  `Cmd-Delete` / Delete to remove (with undo rather than a confirmation).
- On window open, focus the primary content (or the first field in a form/sheet). On sheet/popover close, return focus
  to the invoking control.
- Give icon-only controls `aria-label`s and lists proper roles (`listbox`/`option`, `grid`/`row`, `tree`); VoiceOver
  reads the web accessibility tree in both Electron and Tauri.

## 8. Pitfalls: web and iOS habits to drop

<!-- HIG: layout, typography, toolbars, sidebars, buttons, accessibility, the-menu-bar -->

| Web/iOS habit | Mac-native replacement |
|---|---|
| In-page fake menu bar | Native menu bar: Electron `Menu.setApplicationMenu`, Tauri `@tauri-apps/api/menu` (sec. 2) |
| 16–17 px base font size | 13 px body, 11 px secondary, 10 px minimum |
| `cursor: pointer` on buttons, hover underlines | Arrow cursor; pointing hand only on true links |
| Toast or snackbar library as the only feedback | Inline status, undo in the Edit menu, alert for irreversible actions, notification only when the app is in the background |
| Custom styled scrollbars (`::-webkit-scrollbar`) | System overlay scrollbars |
| Whole-page rubber-band bounce revealing white | `overscroll-behavior: none` on the shell; elasticity only in scroll views |
| Selectable UI labels, draggable icons | `user-select: none` on chrome, `-webkit-user-drag: none` on images |
| Browser default focus outline or `outline: none` everywhere | Accent focus ring on `:focus-visible` |
| Whole toolbar set to `-webkit-app-region: drag` | `drag` on the toolbar, `no-drag` on its buttons, inputs and links (sec. 4) |
| In-app light/dark toggle | Follow the system appearance with `prefers-color-scheme` |
| Webview default context menu (Reload, Inspect Element) | Suppress it and show native context menus (sec. 2) |
| Whole-UI page zoom (pinch, ⌘+ and ⌘− zooming the chrome) | Disable webview zoom (Electron `webContents.setVisualZoomLevelLimits(1, 1)`; in Tauri, check the window config of your version and leave zoom off); offer text size in View or Settings instead |
| White flash when the window opens | Create the window hidden and show it after the first paint (Electron `show: false` plus `ready-to-show`; Tauri `visible: false` plus `window.show()`), with a window background color that matches the appearance |
| `Ctrl` shortcuts (`event.ctrlKey`, `Ctrl+S`) | Command: `event.metaKey` in a mockup, `CmdOrCtrl` accelerators in Electron/Tauri (sec. 7) |

Generic layout and navigation habits (hamburger menus, bottom tab bars, hero headers, heavy cards, settings gear) are
listed once in SKILL.md; apply that list here too.

Final check before calling a web-based Mac UI done: switch light/dark, turn on Increase Contrast and Reduce
Transparency, click another app to see the inactive state, drive everything with the keyboard alone, and confirm each
toolbar and context-menu action also exists in the menu bar with its standard shortcut.
