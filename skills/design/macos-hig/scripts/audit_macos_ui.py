#!/usr/bin/env python3
"""Heuristic HIG linter for macOS app UI code (SwiftUI/AppKit and web tech: CSS/HTML/JS/TS).

It flags patterns that usually mean an iOS-ism or web-ism in a Mac app, plus app-level gaps
(no Settings scene, no menu commands, no keyboard shortcuts, no dark mode). Findings are hints:
verify each one against the HIG before changing code.

Usage:
    python3 audit_macos_ui.py <file-or-directory> [...] [--json] [--strict]
    python3 audit_macos_ui.py <file-or-directory> [...] --commands [--json]

--strict exits with status 1 if any "warn" finding exists (useful in CI).
--commands switches from linting to a command inventory of the SwiftUI/AppKit sources, as compact
Markdown (or JSON with --json): scenes, menu commands with shortcuts (including `Commands` structs
referenced from `.commands { }`), toolbar items, context menu items, and a parity check that lists
toolbar and context menu titles with no matching menu command. It is a regex and brace-matching
heuristic, not a parser: check the rows against the source before relying on them.
Standard library only. Skips build output, dependencies and VCS folders.
"""
from __future__ import annotations

import argparse
import bisect
import json
import os
import re
import sys
from dataclasses import asdict, dataclass

SKIP_DIRS = {".git", "node_modules", "build", "dist", "DerivedData", ".build", "Pods", "target",
             ".next", "out", "vendor", "__pycache__", ".venv", "venv"}
SWIFT_EXT = {".swift"}
STYLE_EXT = {".css", ".scss", ".sass", ".less"}
MARKUP_EXT = {".html", ".htm", ".vue", ".svelte"}
SCRIPT_EXT = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}
WEB_EXT = STYLE_EXT | MARKUP_EXT | SCRIPT_EXT


@dataclass
class Finding:
    severity: str  # "warn" or "hint"
    rule: str
    path: str
    line: int
    message: str
    fix: str


# (rule id, severity, regex, message, fix)
SWIFT_LINE_RULES = [
    ("ios-nav-bar-api", "warn",
     r"\.navigationBar(Title|Items|TitleDisplayMode|Hidden|BackButtonHidden)\b",
     "iOS-only navigation bar API.",
     "Use .navigationTitle/.navigationSubtitle and .toolbar items; the Mac window title bar is not a navigation bar."),
    ("ios-list-style", "warn", r"\.listStyle\(\s*\.(insetGrouped|grouped)\b",
     "iOS grouped list style.",
     "Use .sidebar for source lists, .inset/.plain for content lists, or Form with .formStyle(.grouped) for settings."),
    ("uikit-api", "warn", r"\b(UIColor|UIFont|UIApplication|UIScreen|UIImage|UIViewController)\b",
     "UIKit type in a macOS UI file.",
     "Use the AppKit/SwiftUI equivalent (NSColor, NSFont, NSApplication, Color, Font, Image) unless this is a Mac Catalyst target."),
    ("hardcoded-color", "warn",
     r"Color\(\s*(red:|\.sRGB|hex:|#)|NSColor\(\s*(red:|calibratedRed:|srgbRed:|deviceRed:)|Color\(\s*hex",
     "Hard-coded color in UI.",
     "Use semantic colors (.primary/.secondary, Color(nsColor: .labelColor/.separatorColor/.windowBackgroundColor), .tint) "
     "so Dark Mode, Increase Contrast and inactive windows work. Brand colors belong in the asset-catalog AccentColor or in content."),
    ("fixed-font-size", "hint", r"\.font\(\s*\.system\(\s*size:\s*(\d+(?:\.\d+)?)",
     "Fixed point size instead of a text style.",
     "Prefer .body (13 pt), .callout, .subheadline, .headline, .title3... macOS text styles; never below 10 pt."),
    ("ios-44pt-target", "hint", r"\.frame\([^)]*\b(width|height|minWidth|minHeight):\s*44\b",
     "44 pt sizing is an iOS touch target.",
     "macOS controls default to 28x28 pt (minimum 20x20). Use standard control sizes (.controlSize)."),
    ("tap-gesture-as-button", "hint", r"\.onTapGesture\s*(\(|\{)",
     "Tap gesture used for an action.",
     "If this performs an action, use Button (keyboard focus, Return/Space, accessibility, menu parity). Use gestures only for canvas-like content."),
    ("settings-in-toolbar", "hint", r"(gearshape|gear\b|\"slider\.horizontal\.3\")",
     "Gear/settings symbol inside a toolbar.",
     "Settings belong in the App menu (Settings..., Cmd-,) via the Settings scene, not a toolbar button."),
    ("menubarextra-window", "hint", r"\.menuBarExtraStyle\(\s*\.window\s*\)",
     "Menu bar extra shows a window/popover.",
     "The HIG prefers a menu when the extra is clicked; use .window only when the content can't work as a menu."),
    ("heavy-shadow", "hint", r"\.shadow\([^)]*radius:\s*(\d+)",
     "Shadow on custom UI.",
     "Mac UI is flat and layered by the system; avoid card-style drop shadows on content (radius >= 8 is usually too heavy)."),
    ("glass-on-content", "hint", r"\.glassEffect\(",
     "Custom Liquid Glass effect.",
     "Use glass only in the navigation/control layer floating above content, sparingly; never on content rows, cards or backgrounds."),
    ("switch-toggle", "hint", r"\.toggleStyle\(\s*\.switch\s*\)",
     "Switch toggle style.",
     "On macOS prefer checkboxes for individual settings; use a switch for an emphasized setting that controls a group (mini switch in grouped forms)."),
    ("custom-alert-window", "hint", r"\bNSAlert\(\)\.runModal\(\)",
     "Application-modal alert.",
     "Prefer a window-modal sheet (beginSheetModal / .alert on the view) so other windows stay usable."),
]

WEB_LINE_RULES = [
    ("pointer-cursor", "warn", r"cursor:\s*pointer|cursor-pointer\b",
     "Pointing-hand cursor.",
     "On macOS buttons and controls use the arrow (cursor: default); reserve the pointing hand for real links."),
    ("ctrl-shortcut", "warn", r"\bctrlKey\b(?![^\n]*\bmetaKey\b)|['\"]Ctrl\+",
     "Ctrl-based shortcut without Cmd.",
     "On Mac the primary modifier is Command (metaKey / 'CmdOrCtrl' in Electron)."),
    ("focus-outline-removed", "warn", r"outline:\s*(none|0)\b",
     "Focus outline removed.",
     "Keep a visible macOS-style focus ring (e.g. :focus-visible { outline: 3px solid color-mix(in srgb, AccentColor 50%, transparent) })."),
    ("custom-scrollbar", "hint", r"::-webkit-scrollbar",
     "Custom scrollbar styling.",
     "Let the system draw overlay scroll bars; they follow the user's Show scroll bars setting."),
    ("hamburger", "hint", r"hamburger|menu-toggle|☰",
     "Hamburger menu.",
     "Use the real menu bar (Electron Menu / Tauri menu) plus a sidebar."),
    ("js-alert", "warn", r"(?<![\w.])(alert|confirm|prompt)\(",
     "Browser alert/confirm/prompt.",
     "Use native dialogs (Electron dialog.showMessageBox, Tauri dialog plugin) or an in-window sheet styled per the HIG."),
    ("toast", "hint", r"\b(toast|snackbar)\b",
     "Toast/snackbar feedback.",
     "Mac apps give feedback inline, in a status area, via undo, or through notifications for out-of-app events."),
    ("frameless-window", "hint", r"frame:\s*false",
     "Frameless window.",
     "Prefer titleBarStyle: 'hiddenInset' (Electron) or titleBarStyle: 'Overlay' (Tauri) to keep real traffic lights and window behaviors."),
    ("heavy-box-shadow", "hint", r"box-shadow:[^;]*\b([2-9]\d)px",
     "Large blur box-shadow.",
     "Avoid web-style elevated cards; group with separators, boxes or background color steps."),
    ("large-radius", "hint", r"border-radius:\s*(1[6-9]|[2-9]\d)px",
     "Large corner radius on custom UI.",
     "Fine for capsule-shaped buttons (macOS 26 glass buttons are capsules), but large-radius content cards and panels read as "
     "iOS/web; group content with lists, forms, boxes and separators instead."),
]

BODY_FONT_RE = re.compile(r"(?:^|[},\s])(?:html|body|:root)\s*\{([^}]*)\}", re.S)


def iter_files(paths):
    for p in paths:
        if os.path.isfile(p):
            yield p
            continue
        for root, dirs, files in os.walk(p):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
            for f in files:
                yield os.path.join(root, f)


def block_ranges(text, opener):
    """Line ranges (1-based, inclusive) of `opener {...}` blocks, found by brace matching."""
    ranges = []
    for m in re.finditer(opener, text):
        i = text.find("{", m.end() - 1)
        if i < 0:
            continue
        depth, j = 0, i
        while j < len(text):
            depth += {"{": 1, "}": -1}.get(text[j], 0)
            if depth == 0:
                break
            j += 1
        ranges.append((text[:i].count("\n") + 1, text[:j].count("\n") + 1))
    return ranges


def css_selector_before(lines, n):
    """Best-effort CSS selector owning line n (1-based)."""
    chunk = "\n".join(lines[max(0, n - 40):n])
    k = chunk.rfind("{")
    if k < 0:
        return ""
    start = max(chunk.rfind("}", 0, k), chunk.rfind(";", 0, k))
    return chunk[start + 1:k].strip().lower()


def suppressed(rid, path, text, lines, n, toolbar_ranges):
    line = lines[n - 1]
    if rid == "settings-in-toolbar":
        return not any(a <= n <= b for a, b in toolbar_ranges)
    if rid == "ctrl-shortcut":
        window = "\n".join(lines[max(0, n - 3):n + 2])
        return "metaKey" in window or "Cmd" in window or "Command" in window
    if rid == "focus-outline-removed":
        return ":focus-visible" in text or ":focus-within" in text
    if rid == "pointer-cursor":
        sel = css_selector_before(lines, n) if not path.endswith((".js", ".jsx", ".ts", ".tsx")) else ""
        return bool(re.search(r"(^|[\s,>+~])a([\[.:#\s,]|$)|link|href", sel))
    if rid in {"heavy-box-shadow", "large-radius"}:
        sel = css_selector_before(lines, n)
        return bool(re.search(r"window|menu|popover|sheet|dialog|alert|capsule|pill|toolbar|glass", sel))
    return False


def scan_lines(path, text, rules, findings):
    compiled = [(rid, sev, re.compile(rx, re.I if rid in {"hamburger", "toast"} else 0), msg, fix)
                for rid, sev, rx, msg, fix in rules]
    lines = text.splitlines()
    toolbar_ranges = block_ranges(text, r"\.toolbar\s*(\(id:[^)]*\))?\s*\{") if path.endswith(".swift") else []
    for n, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("//") or stripped.startswith("/*") or stripped.startswith("*"):
            continue
        for rid, sev, rx, msg, fix in compiled:
            m = rx.search(line)
            if not m:
                continue
            if suppressed(rid, path, text, lines, n, toolbar_ranges):
                continue
            if rid == "fixed-font-size":
                size = float(m.group(1))
                if size < 10:
                    findings.append(Finding("warn", "font-below-minimum", path, n,
                                            f"Font size {size:g} pt is below the macOS minimum of 10 pt.",
                                            "Use at least 10 pt; body text is 13 pt."))
                    continue
            if rid == "heavy-shadow" and int(m.group(1)) < 8:
                continue
            findings.append(Finding(sev, rid, path, n, msg, fix))


def audit(paths):
    findings: list[Finding] = []
    swift_text, web_text, style_text = [], [], []
    swift_files = web_files = 0
    for path in iter_files(paths):
        ext = os.path.splitext(path)[1].lower()
        if ext not in SWIFT_EXT | WEB_EXT:
            continue
        try:
            text = open(path, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        if ext in SWIFT_EXT:
            swift_files += 1
            swift_text.append(text)
            scan_lines(path, text, SWIFT_LINE_RULES, findings)
        else:
            web_files += 1
            web_text.append(text)
            if ext in STYLE_EXT | MARKUP_EXT:
                style_text.append(text)
            scan_lines(path, text, WEB_LINE_RULES, findings)
            for m in BODY_FONT_RE.finditer(text):
                block = m.group(1)
                fs = re.search(r"font-size:\s*(\d+(?:\.\d+)?)px", block)
                if fs and float(fs.group(1)) > 14:
                    line = text[:m.start()].count("\n") + 1
                    findings.append(Finding("warn", "web-body-size", path, line,
                                            f"Base font size {fs.group(1)}px is web-sized.",
                                            "macOS body text is 13 px/pt (16 px line height)."))
                ff = re.search(r"font-family:\s*([^;]+)", block)
                if ff and not re.search(r"-apple-system|system-ui|BlinkMacSystemFont|SF Pro", ff.group(1)):
                    line = text[:m.start()].count("\n") + 1
                    findings.append(Finding("warn", "web-font-family", path, line,
                                            "Base font is not the system font.",
                                            "Use font-family: -apple-system, BlinkMacSystemFont, system-ui, sans-serif for UI chrome."))

    # App-level checks (only when the scan looks like an app, not a single snippet).
    allswift = "\n".join(swift_text)
    if swift_files and re.search(r"@main\s+(struct|final class|class)\s+\w+\s*:\s*App\b", allswift):
        app = "(project)"
        agent_app = bool(re.search(r"\bMenuBarExtra\b", allswift)) and not re.search(
            r"\b(WindowGroup|DocumentGroup)\b|\bWindow\s*\(", allswift)
        if not re.search(r"\bSettings\s*\{", allswift):
            findings.append(Finding("warn", "no-settings-scene", app, 0,
                                    "No Settings scene found.",
                                    "If the app has any preferences, add `Settings { ... }` so App menu > Settings... (Cmd-,) works."))
        if not re.search(r"\.commands\s*\{", allswift) and agent_app:
            findings.append(Finding("hint", "agent-app-commands", app, 0,
                                    "Menu-bar-only app: it has no menu bar of its own.",
                                    "Put every command (incl. Settings... Cmd-, and Quit Cmd-Q) in the MenuBarExtra menu; consider a Dock menu if a Dock icon exists."))
        elif not re.search(r"\.commands\s*\{", allswift):
            findings.append(Finding("warn", "no-commands", app, 0,
                                    "No .commands { } found: the menu bar only has default items.",
                                    "Add CommandMenu/CommandGroup so every app command is in the menu bar with shortcuts."))
        if not re.search(r"\.keyboardShortcut\(", allswift):
            findings.append(Finding("warn", "no-shortcuts", app, 0,
                                    "No keyboard shortcuts defined.",
                                    "Give frequent commands shortcuts (Cmd-based, standard ones for standard commands)."))
        if re.search(r"\bNavigationStack\b", allswift) and not re.search(r"\bNavigationSplitView\b|HSplitView|NSSplitView", allswift) \
                and not re.search(r"\bMenuBarExtra\b", allswift):
            findings.append(Finding("hint", "stack-only-navigation", app, 0,
                                    "Navigation uses NavigationStack without a split view.",
                                    "Library-style Mac apps use NavigationSplitView (sidebar + content [+ detail]); drill-down alone feels like iOS."))
        if re.search(r"\.toolbar\s*\{", allswift) and re.search(r"Image\(systemName:", allswift) \
                and not re.search(r"\.help\(", allswift):
            findings.append(Finding("warn", "no-tooltips", app, 0,
                                    "Toolbar/icon buttons but no .help() tooltips anywhere.",
                                    "Add .help(\"...\") to icon-only controls; also give them accessibility labels."))
        if re.search(r"\bTabView\b", allswift) and re.search(r"\.tabItem\b", allswift) \
                and not re.search(r"Settings\s*\{[\s\S]*TabView", allswift):
            findings.append(Finding("hint", "tabview-navigation", app, 0,
                                    "TabView with .tabItem outside Settings.",
                                    "TabView is right for Settings panes or an in-body tab view; don't use it as the app's main navigation (use a sidebar)."))

    if web_files:
        allweb = "\n".join(web_text)
        allstyle = "\n".join(style_text) or allweb
        if not re.search(r"prefers-color-scheme|nativeTheme|color-scheme:", allweb):
            findings.append(Finding("warn", "no-dark-mode", "(project)", 0,
                                    "No dark mode handling found.",
                                    "Define light/dark tokens with @media (prefers-color-scheme: dark) and set color-scheme: light dark."))
        if not re.search(r"user-select:\s*none", allstyle):
            findings.append(Finding("hint", "selectable-chrome", "(project)", 0,
                                    "No user-select: none found.",
                                    "Make chrome (toolbar, sidebar, buttons, labels) non-selectable; keep content selectable."))
        if re.search(r"new\s+BrowserWindow\(", allweb) and not re.search(r"Menu\.setApplicationMenu|Menu\.buildFromTemplate", allweb):
            findings.append(Finding("warn", "electron-no-menu", "(project)", 0,
                                    "Electron app without an application menu.",
                                    "Build the full standard menu bar with Menu.buildFromTemplate and roles (appMenu, fileMenu, editMenu, viewMenu, windowMenu, help)."))
    return findings, swift_files, web_files


# ---------------------------------------------------------------------------------------------
# --commands mode: command inventory (scenes, menu commands, toolbar, context menus, parity)
# ---------------------------------------------------------------------------------------------

IDENT = re.compile(r"[A-Za-z_]\w*")
CONTROL_RE = re.compile(r"(?<![\w.])(Button|Toggle|Menu|Picker|Link|ShareLink|SettingsLink|Slider|Stepper|TextField)(?=\s*[({])")
SCENE_RE = re.compile(r"(?<![\w.])(WindowGroup|Window|UtilityWindow|DocumentGroup|Settings|MenuBarExtra)\s*(?=[({])")
BUILTIN_COMMANDS = {"SidebarCommands": "View", "ToolbarCommands": "View", "InspectorCommands": "View",
                    "TextEditingCommands": "Edit", "TextFormattingCommands": "Format",
                    "ImportFromDevicesCommands": "File"}
PLACEMENT_MENU = {"appInfo": "App", "appSettings": "App", "systemServices": "App", "appVisibility": "App",
                  "appTermination": "App", "newItem": "File", "saveItem": "File", "importExport": "File",
                  "printItem": "File", "undoRedo": "Edit", "pasteboard": "Edit", "textEditing": "Edit",
                  "textFormatting": "Format", "toolbar": "View", "sidebar": "View", "windowSize": "Window",
                  "windowList": "Window", "singleWindowList": "Window", "windowArrangement": "Window",
                  "help": "Help"}
KEY_NAMES = {"defaultAction": "Return", "cancelAction": "Esc", "return": "Return", "escape": "Esc",
             "delete": "⌫", "deleteForward": "⌦", "space": "Space", "tab": "Tab",
             "upArrow": "↑", "downArrow": "↓", "leftArrow": "←", "rightArrow": "→",
             "home": "Home", "end": "End", "pageUp": "PgUp", "pageDown": "PgDn", "clear": "Clear"}
MOD_GLYPHS = [("control", "⌃"), ("option", "⌥"), ("shift", "⇧"), ("command", "⌘")]


class Src:
    """A Swift file with comments and string contents masked out (same offsets as the original)."""

    def __init__(self, path, text):
        self.path, self.text = path, text
        self.strings = []  # (start, end) of top-level string literals, quotes included
        self.masked = self._mask(text)
        self.nl = [i for i, c in enumerate(text) if c == "\n"]

    def line(self, pos):
        return bisect.bisect_left(self.nl, pos) + 1

    def literals(self, a, b):
        return [self.text[s + 1:e - 1] for s, e in self.strings if a <= s < b]

    def _mask(self, t):
        n, out, i = len(t), list(t), 0

        def blank(a, b, ch=" "):
            for k in range(a, b):
                if out[k] != "\n":
                    out[k] = ch

        def interp(j):  # j just after "\(" ; returns index after the matching ")"
            depth = 1
            while j < n and depth:
                c = t[j]
                if c == '"':
                    j = string(j, record=False)
                    continue
                depth += (c == "(") - (c == ")")
                j += 1
            return j

        def string(j, record=True):  # t[j] == '"'; returns index after the closing quote
            k = j + 1
            while k < n:
                c = t[k]
                if c == "\\":
                    k = interp(k + 2) if t[k + 1:k + 2] == "(" else k + 2
                    continue
                if c == '"' or c == "\n":
                    break
                k += 1
            end = min(k + 1, n) if k < n and t[k] == '"' else k
            blank(j + 1, max(j + 1, end - 1), "_")
            if record:
                self.strings.append((j, end))
            return end

        while i < n:
            c = t[i]
            if t.startswith("//", i):
                k = t.find("\n", i)
                k = n if k < 0 else k
                blank(i, k)
                i = k
            elif t.startswith("/*", i):
                k, depth = i + 2, 1
                while k < n and depth:
                    if t.startswith("/*", k):
                        depth, k = depth + 1, k + 2
                    elif t.startswith("*/", k):
                        depth, k = depth - 1, k + 2
                    else:
                        k += 1
                blank(i, k)
                i = k
            elif t.startswith('"""', i):
                k = t.find('"""', i + 3)
                k = n if k < 0 else k + 3
                blank(i + 3, max(i + 3, k - 3), "_")
                self.strings.append((i, k))
                i = k
            elif c == '"':
                i = string(i)
            else:
                i += 1
        self.strings.sort()
        return "".join(out)


def skip_balanced(m, i):
    """m[i] opens a group; return the index just after its matching closer."""
    depth, n = 0, len(m)
    while i < n:
        c = m[i]
        if c in "({[":
            depth += 1
        elif c in ")}]":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return n


def skip_ws(m, i):
    while i < len(m) and m[i].isspace():
        i += 1
    return i


def call_extent(m, i):
    """End offset of the expression starting at identifier m[i]: call parens, trailing closures, modifier chain."""
    n = len(m)
    im = IDENT.match(m, i)
    j = im.end() if im else i + 1
    k = skip_ws(m, j)
    if k < n and m[k] == "(":
        j = skip_balanced(m, k)
    label = re.compile(r"[A-Za-z_]\w*\s*:\s*\{")
    while True:
        k = skip_ws(m, j)
        if k >= n:
            break
        if m[k] == "{":
            j = skip_balanced(m, k)
        elif label.match(m, k):
            j = skip_balanced(m, label.match(m, k).end() - 1)
        elif m[k] == "." and k + 1 < n and (m[k + 1].isalpha() or m[k + 1] == "_"):
            j = IDENT.match(m, k + 1).end()
            if j < n and m[j] == "(":
                j = skip_balanced(m, j)
        else:
            break
    return j


def split_args(m, open_idx):
    """Top-level argument spans (a, b) inside the parens opening at open_idx."""
    close = skip_balanced(m, open_idx) - 1
    spans, a, i = [], open_idx + 1, open_idx + 1
    while i < close:
        if m[i] in "({[":
            i = skip_balanced(m, i)
            continue
        if m[i] == ",":
            spans.append((a, i))
            a = i + 1
        i += 1
    if m[a:close].strip():
        spans.append((a, close))
    return spans


def arg_label(m, a, b):
    mm = re.match(r"\s*([A-Za-z_]\w*)\s*:(?!:)", m[a:b])
    return mm.group(1) if mm else None


def block_after(m, i):
    """Skip an optional (...) group after position i, then return the {...} span (a, b) or None."""
    j = skip_ws(m, i)
    if j < len(m) and m[j] == "(":
        j = skip_ws(m, skip_balanced(m, j))
    if j < len(m) and m[j] == "{":
        return j, skip_balanced(m, j)
    return None


def norm_title(t):
    t = t.replace("…", "").replace("...", "")
    return re.sub(r"\s+", " ", t).strip().lower()


def render_shortcut(src, ext_a, ext_b):
    """Render the first .keyboardShortcut(...) inside the span as glyphs, or ''."""
    m = src.masked
    sm = re.compile(r"\.keyboardShortcut\s*\(").search(m, ext_a, ext_b)
    if not sm:
        return ""
    op = sm.end() - 1
    args = split_args(m, op)
    if not args:
        return ""
    a, b = args[0]
    lits = src.literals(a, b)
    km = re.match(r"\s*\.(\w+)\s*$", m[a:b])
    key = None
    default_mods = True
    if arg_label(m, a, b) is None and lits:
        key = lits[0].upper() if len(lits[0]) == 1 else lits[0]
    elif km:
        key = KEY_NAMES.get(km.group(1), km.group(1))
        default_mods = km.group(1) not in ("defaultAction", "cancelAction")
    if key is None:
        return "(custom)"
    mods = None
    for a2, b2 in args[1:]:
        if arg_label(m, a2, b2) == "modifiers":
            names = set(re.findall(r"\.(command|shift|option|control)\b", m[a2:b2]))
            mods = names
    if mods is None:
        mods = {"command"} if default_mods else set()
    return "".join(g for n, g in MOD_GLYPHS if n in mods) + key


def control_info(src, s):
    """Title, icon, help, shortcut and extent of the control call starting at s."""
    m = src.masked
    name = IDENT.match(m, s).group(0)
    end = call_extent(m, s)
    j = skip_ws(m, s + len(name))
    title, alts, icon, close = None, [], None, j
    if j < end and m[j] == "(":
        close = skip_balanced(m, j)
        for idx, (a, b) in enumerate(split_args(m, j)):
            lab, lits = arg_label(m, a, b), src.literals(a, b)
            if lab in ("systemImage", "image") and lits:
                icon = " / ".join(lits) if "?" in m[a:b] else lits[0]
            elif idx == 0 and lab is None and name != "Slider":
                if lits:
                    alts = lits if "?" in m[a:b] else lits[:1]
                    title = " / ".join(alts)
                else:
                    title = "(" + " ".join(src.text[a:b].split()) + ")"
    if title is None:
        lab_m = re.compile(r"\blabel\s*:\s*\{").search(m, close, end)
        for lm in re.compile(r"(?<![\w.])(Label|Text)\s*\(").finditer(m, lab_m.end() if lab_m else close, end):
            largs = split_args(m, lm.end() - 1)
            if largs and src.literals(*largs[0]):
                alts = src.literals(*largs[0])[:1]
                title = alts[0]
                for a, b in largs[1:]:
                    if arg_label(m, a, b) == "systemImage" and src.literals(a, b) and not icon:
                        icon = src.literals(a, b)[0]
                break
    if title is None:
        am = re.compile(r"\.accessibilityLabel\s*\(").search(m, close, end)
        if am:
            aargs = split_args(m, am.end() - 1)
            if aargs and src.literals(*aargs[0]):
                alts = src.literals(*aargs[0])[:1]
                title = alts[0]
    if not icon:
        im = re.compile(r"(?<![\w.])Image\s*\(").search(m, close, end)
        if im:
            for a, b in split_args(m, im.end() - 1):
                if arg_label(m, a, b) == "systemName" and src.literals(a, b):
                    icon = " / ".join(src.literals(a, b))
    return {"title": title, "alts": alts, "icon": icon, "end": end,
            "help": bool(re.compile(r"\.help\s*\(").search(m, s, end)),
            "shortcut": render_shortcut(src, s, end)}


def top_controls(src, a, b):
    """Controls in m[a:b] that are not nested inside another control's extent."""
    out, last = [], a
    for mm in CONTROL_RE.finditer(src.masked, a, b):
        if mm.start() < last:
            continue
        info = control_info(src, mm.start())
        info["pos"], info["kind"] = mm.start(), mm.group(1)
        out.append(info)
        last = info["end"]
    return out


class Project:
    def __init__(self, srcs):
        self.srcs = srcs
        self.structs, self.funcs = {}, {}
        for src in srcs:
            m = src.masked
            for mm in re.finditer(r"\bstruct\s+(\w+)[^{;]*\{", m):
                self.structs.setdefault(mm.group(1), (src, mm.end() - 1, skip_balanced(m, mm.end() - 1)))
            for mm in re.finditer(r"\bfunc\s+(\w+)\s*(?:<[^>(]*>)?\s*\(", m):
                k = m.find("{", skip_balanced(m, mm.end() - 1))
                if k > 0:
                    self.funcs.setdefault(mm.group(1), (src, k, skip_balanced(m, k)))

    def regions(self, src, a, b, depth=0, seen=None):
        """Yield (src, a, b) for the span plus the structs/functions it references by name."""
        seen = set() if seen is None else seen
        yield src, a, b
        if depth >= 4:
            return
        own = [(c["pos"], c["end"]) for c in top_controls(src, a, b)]
        for mm in re.finditer(r"(?:^|[;{}])[ \t]*([A-Za-z_]\w*)[ \t]*\(", src.masked[a:b], re.M):
            name, pos = mm.group(1), a + mm.start(1)
            if name in seen or any(x <= pos < y for x, y in own):
                continue
            target = self.structs.get(name) or self.funcs.get(name)
            if target:
                seen.add(name)
                yield from self.regions(*target, depth + 1, seen)


def commands_report(paths):
    srcs = []
    for path in sorted(iter_files(paths)):
        if os.path.splitext(path)[1].lower() in SWIFT_EXT:
            try:
                srcs.append(Src(path, open(path, encoding="utf-8", errors="replace").read()))
            except OSError:
                pass
    root = os.path.commonpath([os.path.dirname(os.path.abspath(s.path)) for s in srcs]) if srcs else ""

    def loc(src, pos):
        return f"{os.path.relpath(os.path.abspath(src.path), root)}:{src.line(pos)}"

    proj = Project(srcs)
    scenes, commands, toolbar, context = [], [], [], []

    # 1. Scenes
    for src in srcs:
        if "some Scene" not in src.text:
            continue
        m = src.masked
        for mm in SCENE_RE.finditer(m):
            kind, j = mm.group(1), skip_ws(m, mm.end())
            ext = call_extent(m, mm.start())
            title = sid = None
            if m[j] == "(":
                for idx, (a, b) in enumerate(split_args(m, j)):
                    lab, lits = arg_label(m, a, b), src.literals(a, b)
                    if idx == 0 and lab is None and lits:
                        title = lits[0]
                    elif lab == "id" and lits:
                        sid = lits[0]
            style = re.search(r"\.menuBarExtraStyle\s*\(\s*(\.\w+)", m[mm.start():ext])
            scenes.append({"scene": kind, "title": title, "id": sid, "style": style.group(1) if style else None,
                           "location": loc(src, mm.start())})

    # 2. Menu commands: `.commands { }` blocks, referenced Commands structs, MenuBarExtra menus
    def menu_rows(src, a, b, inherit, source):
        m, rows = src.masked, []
        containers = []
        for cm in re.finditer(r"(?<![\w.])(CommandMenu|CommandGroup)\s*\(", m[a:b]):
            o = a + cm.end() - 1
            blk = block_after(m, o)
            if not blk:
                continue
            args = split_args(m, o)
            if cm.group(1) == "CommandMenu":
                label = (src.literals(*args[0]) or ["?"])[0] if args else "?"
            else:
                label, place = "CommandGroup", ""
                for a2, b2 in args:
                    lab = arg_label(m, a2, b2)
                    if lab in ("replacing", "before", "after"):
                        place = re.search(r"\.(\w+)", m[a2:b2])
                        place = place.group(1) if place else "?"
                        label = f"({lab} .{place})"
                        if place in PLACEMENT_MENU:
                            label = f"{PLACEMENT_MENU[place]} {label}"
            containers.append((blk[0], blk[1], label))
        for c in top_controls(src, a, b):
            inner = [x for x in containers if x[0] <= c["pos"] < x[1]]
            label = min(inner, key=lambda x: x[1] - x[0])[2] if inner else (inherit or "(top level)")
            rows.append({"menu": label, "item": c["title"] or "(unnamed)", "alts": c["alts"],
                         "shortcut": c["shortcut"], "location": loc(src, c["pos"]), "source": source})
        for bm in re.finditer(r"(?<![\w.])(" + "|".join(BUILTIN_COMMANDS) + r")\s*\(\s*\)", m[a:b]):
            rows.append({"menu": BUILTIN_COMMANDS[bm.group(1)], "item": f"({bm.group(1)}, built in)", "alts": [],
                         "shortcut": "", "location": loc(src, a + bm.start()), "source": source})
        return rows

    seen_rows = set()

    def add(rows, into):
        for r in rows:
            key = (r["location"], r["item"])
            if key not in seen_rows:
                seen_rows.add(key)
                into.append(r)

    for src in srcs:
        for mm in re.finditer(r"\.commands\s*(?=\{)", src.masked):
            blk = block_after(src.masked, mm.end())
            for rs, ra, rb in proj.regions(src, *blk):
                add(menu_rows(rs, ra, rb, None, "commands"), commands)
        for mm in re.finditer(r"(?<![\w.])MenuBarExtra\s*(?=\()", src.masked):
            blk = block_after(src.masked, mm.end())
            if blk:
                for rs, ra, rb in proj.regions(src, *blk):
                    add(menu_rows(rs, ra, rb, "MenuBarExtra", "menubarextra"), commands)
        # AppKit
        m = src.masked
        for mm in re.finditer(r"(?<![\w.])NSMenuItem\s*(?=\()", m):
            op = skip_ws(m, mm.end())
            args = split_args(m, op)
            title = key = None
            for a, b in args:
                lab, lits = arg_label(m, a, b), src.literals(a, b)
                if lab == "title" and lits:
                    title = lits[0]
                elif lab == "keyEquivalent" and lits:
                    key = lits[0]
            if title is None:
                continue
            tail_end = src.text.find("\n", src.text.find("\n", skip_balanced(m, op)) + 1)
            tail = m[skip_balanced(m, op):tail_end if tail_end > 0 else len(m)]
            sc = ""
            if key:
                mk = re.search(r"keyEquivalentModifierMask\s*=\s*(\[[^\]]*\]|\.\w+)", tail)
                mods = set(re.findall(r"\.(command|shift|option|control)\b", mk.group(1))) if mk else {"command"}
                sc = "".join(g for n, g in MOD_GLYPHS if n in mods) + (key.upper() if len(key) == 1 else key)
            add([{"menu": "(AppKit)", "item": title, "alts": [title], "shortcut": sc,
                  "location": loc(src, mm.start()), "source": "appkit"}], commands)

    # 3 and 4. Toolbar and context menus
    seen_t, seen_c = set(), set()
    for src in srcs:
        m = src.masked
        for mm in re.finditer(r"\.toolbar(?=\s*[({])", m):
            blk = block_after(m, mm.end())
            if not blk:
                continue
            for rs, ra, rb in proj.regions(src, *blk):
                rm = rs.masked
                items = [(x.start(), call_extent(rm, x.start()), x.group(1))
                         for x in re.finditer(r"(?<![\w.])(ToolbarItemGroup|ToolbarItem)\s*(?=[({])", rm[:rb]) if x.start() >= ra]
                ctl = top_controls(rs, ra, rb)
                for c in ctl:
                    holders = [h for h in items if h[0] < c["pos"] < h[1]]
                    holder = min(holders, key=lambda h: h[1] - h[0]) if holders else None
                    placement, help_ = None, c["help"]
                    if holder:
                        pm = re.search(r"placement\s*:\s*(\.[\w.]+)", rm[holder[0]:holder[1]])
                        placement = pm.group(1) if pm else None
                        solo = sum(1 for o in ctl if holder[0] < o["pos"] < holder[1]) == 1
                        help_ = help_ or (solo and bool(re.search(r"\.help\s*\(", rm[holder[0]:holder[1]])))
                    key = (rs.path, c["pos"])
                    if key in seen_t:
                        continue
                    seen_t.add(key)
                    title = c["title"]
                    toolbar.append({"item": title or f"unnamed ({c['icon'] or 'no icon'})", "named": bool(title),
                                    "alts": c["alts"], "icon": c["icon"], "placement": placement, "help": bool(help_),
                                    "location": loc(rs, c["pos"])})
        for mm in re.finditer(r"\.contextMenu\b", m):
            blk = block_after(m, mm.end())
            if not blk:
                continue
            for rs, ra, rb in proj.regions(src, *blk):
                for c in top_controls(rs, ra, rb):
                    key = (rs.path, c["pos"])
                    if key not in seen_c:
                        seen_c.add(key)
                        context.append({"item": c["title"] or "(unnamed)", "alts": c["alts"], "location": loc(rs, c["pos"])})

    # 5. Parity
    menu_titles = {norm_title(t) for r in commands for t in (r["alts"] or [r["item"]])}
    parity = {"toolbar_without_menu_command": [], "context_menu_without_menu_command": [], "verify_by_hand": []}
    for t in toolbar:
        if not t["named"]:
            parity["verify_by_hand"].append({"item": t["item"], "location": t["location"]})
        elif t["alts"] and not any(norm_title(a) in menu_titles for a in t["alts"]):
            parity["toolbar_without_menu_command"].append({"item": t["item"], "location": t["location"]})
    for c in context:
        if c["alts"] and not any(norm_title(a) in menu_titles for a in c["alts"]):
            parity["context_menu_without_menu_command"].append({"item": c["item"], "location": c["location"]})
    return {"scenes": scenes, "menu_commands": commands, "toolbar_items": toolbar, "context_menu_items": context,
            "parity": parity, "swift_files": len(srcs)}


def cell(s):
    return str(s).replace("|", "\\|") if s else "-"


def print_commands(r):
    print("# macOS command inventory (heuristic)\n")
    print("> Regex and brace-matching extraction, not a Swift parser: dynamic titles, conditional items and "
          "custom wrappers can be missed or misread. Verify rows against the source.\n")
    print(f"Scanned {r['swift_files']} Swift files.\n")
    print("## Scenes\n")
    for s in r["scenes"] or []:
        extra = "".join([f' "{s["title"]}"' if s["title"] else "", f' (id: {s["id"]})' if s["id"] else "",
                         f' style {s["style"]}' if s["style"] else ""])
        print(f"- `{s['scene']}`{extra} - {s['location']}")
    if not r["scenes"]:
        print("None found.")
    print("\n## Menu commands\n")
    if r["menu_commands"]:
        print("| Menu | Item | Shortcut | Location |\n|---|---|---|---|")
        for c in r["menu_commands"]:
            print(f"| {cell(c['menu'])} | {cell(c['item'])} | {cell(c['shortcut'])} | {c['location']} |")
    else:
        print("None found.")
    print("\n## Toolbar items\n")
    if r["toolbar_items"]:
        print("| Item | Icon | Placement | .help | Location |\n|---|---|---|---|---|")
        for t in r["toolbar_items"]:
            icon = t["icon"] if t["named"] else None
            print(f"| {cell(t['item'])} | {cell(icon)} | {cell(t['placement'])} | {'yes' if t['help'] else 'no'} | {t['location']} |")
    else:
        print("None found.")
    print("\n## Context menu items\n")
    if r["context_menu_items"]:
        print("| Item | Location |\n|---|---|")
        for c in r["context_menu_items"]:
            print(f"| {cell(c['item'])} | {c['location']} |")
    else:
        print("None found.")
    p = r["parity"]
    print("\n## Parity check (hints)\n")
    if not (r["toolbar_items"] or r["context_menu_items"]):
        print("Nothing to compare.")
    elif not any(p.values()):
        print("Every named toolbar and context menu item has a menu command with a matching title.")
    for label, key in (("Toolbar items with no matching menu command", "toolbar_without_menu_command"),
                       ("Context menu items with no matching menu command", "context_menu_without_menu_command"),
                       ("Icon-only toolbar items without a title (verify by hand)", "verify_by_hand")):
        if p[key]:
            print(f"\n**{label}:**")
            for x in p[key]:
                print(f"- {x['item']} - {x['location']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--commands", action="store_true",
                    help="print a command inventory (scenes, menu commands, toolbar, context menus, parity) instead of linting")
    ap.add_argument("--strict", action="store_true", help="exit 1 when any warn-level finding exists")
    args = ap.parse_args()

    if args.commands:
        report = commands_report(args.paths)
        if args.json:
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print_commands(report)
        return

    findings, nswift, nweb = audit(args.paths)
    findings.sort(key=lambda f: (f.severity != "warn", f.path, f.line))
    if args.json:
        print(json.dumps([asdict(f) for f in findings], indent=2))
    else:
        print(f"Scanned {nswift} Swift and {nweb} web files: "
              f"{sum(f.severity == 'warn' for f in findings)} warnings, {sum(f.severity == 'hint' for f in findings)} hints.")
        for f in findings:
            loc = f.path if f.line == 0 else f"{f.path}:{f.line}"
            print(f"\n[{f.severity}] {f.rule}: {loc}\n  {f.message}\n  fix: {f.fix}")
    if args.strict and any(f.severity == "warn" for f in findings):
        sys.exit(1)


if __name__ == "__main__":
    main()
