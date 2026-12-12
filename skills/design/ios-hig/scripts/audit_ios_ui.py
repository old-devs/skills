#!/usr/bin/env python3
"""Heuristic HIG linter for iOS/iPadOS UI code.

Scans Swift (SwiftUI/UIKit), React Native (JS/TS), Flutter (Dart) and web (CSS/HTML/Vue/Svelte) sources
for patterns that usually break iOS conventions: fixed font sizes that ignore Dynamic Type, touch targets
under 44x44 pt, hard-coded colors, ignored safe areas, custom back buttons that break swipe-back,
macOS-isms, forced appearance, pointer-only interactions, blocked pinch zoom and similar. It also reports
project-level gaps (no accessibility labels, no haptics, oversized tab bars, no iPad adaptivity, no dark
mode). Findings are hints: verify each one against the HIG before changing code.

Usage:
    python3 audit_ios_ui.py <file-or-directory> [...] [--json] [--strict]

--json prints machine-readable output.
--strict exits with status 1 if any "warn" finding exists (useful in CI).
Standard library only. Skips build output, dependencies and VCS folders.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass

SKIP_DIRS = {".git", "node_modules", "build", "dist", "DerivedData", ".build", "Pods", "target",
             ".next", "out", "vendor", "__pycache__", ".venv", "venv", ".dart_tool", "Carthage"}
SWIFT_EXT = {".swift"}
JS_EXT = {".js", ".jsx", ".ts", ".tsx"}
DART_EXT = {".dart"}
STYLE_EXT = {".css", ".scss"}
MARKUP_EXT = {".html", ".vue", ".svelte"}
WEB_EXT = STYLE_EXT | MARKUP_EXT
ALL_EXT = SWIFT_EXT | JS_EXT | DART_EXT | WEB_EXT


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
    ("fixed-font-size", "hint",
     r"\.font\(\s*(?:Font)?\.system\(\s*size:\s*(\d+(?:\.\d+)?)|UIFont\.systemFont\(\s*ofSize:\s*(\d+(?:\.\d+)?)",
     "Fixed point size ignores Dynamic Type.",
     "Use a text style (.body, .headline, .caption...) or scale the value with @ScaledMetric (SwiftUI) / UIFontMetrics (UIKit)."),
    ("hardcoded-color", "hint",
     r"\bColor\(\s*(red:|\.sRGB|hex:)|\bColor\(hex|\bUIColor\(\s*(red:|hex:)|\bUIColor\(hex",
     "Hard-coded color in UI.",
     "Use semantic colors (.primary, .secondary, Color(.systemBackground), UIColor.label) or asset-catalog colors with "
     "light/dark/high-contrast variants so Dark Mode and Increase Contrast work."),
    ("uiscreen-main", "warn", r"\bUIScreen\.main\b",
     "UIScreen.main is deprecated and not adaptive.",
     "Read size from GeometryReader, the view's bounds, or the window scene's screen; it must work in iPad Split View, Slide Over and Stage Manager."),
    ("back-button-hidden", "warn", r"\.navigationBarBackButtonHidden\(\s*true\s*\)",
     "Hiding the system back button disables the edge swipe-back gesture in many setups.",
     "Keep the system back button. If a custom one is required, restore the gesture (UINavigationController interactivePopGestureRecognizer delegate) and keep a 44x44 pt target with an accessibility label."),
    ("ignores-safe-area", "hint", r"\.ignoresSafeArea\(|\.edgesIgnoringSafeArea\(",
     "Safe area ignored.",
     "Only extend backgrounds, images or materials under the status bar and home indicator; keep text and controls inside the safe area."),
    ("small-tap-target", "hint", r"\.frame\(\s*[^)]*\b(?:width|height):\s*(\d+(?:\.\d+)?)",
     "Frame smaller than the 44x44 pt minimum touch target on an interactive-looking view.",
     "Make the tappable area at least 44x44 pt: .frame(minWidth: 44, minHeight: 44) or .contentShape(Rectangle()) with padding."),
    ("tap-gesture-as-button", "hint", r"\.onTapGesture\b",
     "Tap gesture used for an action.",
     "If this performs an action, use Button so VoiceOver, Switch Control, Full Keyboard Access and highlight states work."),
    ("hover-only", "hint", r"\.onHover\b",
     "Hover has no touch equivalent.",
     "Hover only exists with a pointer on iPad. Never make it the only way to reveal content or actions; use .hoverEffect for feedback and provide a tap path."),
    ("status-bar-hidden", "hint", r"\.statusBarHidden\(\s*true\s*\)|isStatusBarHidden",
     "Status bar hidden.",
     "Hide the status bar only for immersive content (media, games, camera). Otherwise keep it so users can see time, battery and connectivity."),
    ("macos-api", "warn", r"\bNS(Color|Font)\b",
     "AppKit type in iOS UI code.",
     "Use UIColor/UIFont (or SwiftUI Color/Font). Guard macOS-only code with #if os(macOS)."),
    ("macos-checkbox", "warn", r"\.toggleStyle\(\s*\.checkbox\s*\)",
     "Checkbox toggle style does not exist on iOS.",
     "Use the default switch Toggle on iOS."),
    ("macos-menubarextra", "warn", r"(?<![\w.])MenuBarExtra\b",
     "MenuBarExtra is macOS-only.",
     "iOS has no menu bar extras. Use a Menu, a toolbar item, a widget or a Live Activity instead."),
    ("macos-settings-scene", "warn", r"(?<![\w.])Settings\s*\{",
     "Settings scene is macOS-only.",
     "On iOS, expose app settings in a screen inside the app (Form/List) and register defaults in a Settings.bundle only for rarely changed options."),
    ("macos-radiogroup", "warn", r"\.pickerStyle\(\s*\.radioGroup\s*\)",
     "Radio group picker style does not exist on iOS.",
     "Use .menu, .segmented, .inline or .navigationLink picker styles."),
    ("forced-color-scheme", "hint", r"\.preferredColorScheme\(",
     "Forcing an appearance overrides the user's Light/Dark choice.",
     "Remove it and support both appearances with semantic colors; force one only for inherently dark content such as a video player."),
    ("dynamic-type-cap", "hint", r"\.dynamicTypeSize\([^)]*\.\.\.",
     "Dynamic Type size range is capped.",
     "Capping the size locks out users who need large text. Justify it in a comment, cap only dense chrome (never body text), and prefer layouts that reflow (ViewThatFits, accessibility sizes stack vertically)."),
]

JS_LINE_RULES = [
    ("rn-no-font-scaling", "warn", r"allowFontScaling\s*(=\s*\{\s*false\s*\}|:\s*false)",
     "Font scaling disabled: ignores the user's Dynamic Type (Settings > Display & Brightness > Text Size).",
     "Remove allowFontScaling={false}; if layout breaks, cap with maxFontSizeMultiplier (1.5 or more) and let the layout reflow."),
    ("rn-max-font-multiplier", "hint", r"maxFontSizeMultiplier\s*(?:=\s*\{\s*|:\s*)(\d+(?:\.\d+)?)",
     "maxFontSizeMultiplier below 1.5 blocks most accessibility text sizes.",
     "Use 1.5 or higher (or leave it unset) for body text and fix the layout so it reflows at large sizes."),
    ("rn-fab", "hint", r"\bFAB\b|AnimatedFAB|FloatingActionButton|FloatingAction\b",
     "Floating action button is a Material pattern.",
     "On iOS put the primary action in the navigation bar (trailing button), a toolbar, or inline in the content."),
    ("rn-toast", "hint", r"\b(toast|snackbar)\b",
     "Toast/snackbar feedback is a Material pattern.",
     "On iOS prefer inline status, haptics, an alert for errors that need a decision, or an undo affordance."),
    ("rn-small-touch-target", "hint", r"<(TouchableOpacity|Pressable|TouchableHighlight|TouchableWithoutFeedback)\b",
     "Touchable smaller than the 44x44 pt minimum without hitSlop.",
     "Make it at least 44x44 pt (minWidth/minHeight: 44) or add hitSlop to extend the touch area."),
]

DART_LINE_RULES = [
    ("flutter-no-text-scaling", "warn",
     r"textScaleFactor:\s*1(\.0)?(?![\d.])|TextScaler\.noScaling|textScaler:\s*TextScaler\.linear\(\s*1(\.0)?\s*\)",
     "Text scaling pinned to 1: ignores the user's Dynamic Type setting.",
     "Remove the override and let MediaQuery.textScalerOf(context) apply; clamp with TextScaler.clamp(maxScaleFactor: 1.5 or more) only if needed."),
    ("flutter-fab", "hint", r"\bFloatingActionButton\b",
     "Floating action button is a Material pattern.",
     "On iOS put the primary action in a CupertinoNavigationBar trailing button, a toolbar, or inline in the content."),
    ("flutter-snackbar", "hint", r"\bSnackBar\b",
     "SnackBar is a Material pattern.",
     "On iOS prefer inline status, haptics, CupertinoAlertDialog for decisions, or an undo affordance."),
]

WEB_LINE_RULES = [
    ("web-no-zoom", "warn", r"user-scalable\s*=\s*(no|0)\b|maximum-scale\s*=\s*1(\.0)?(?![\d.])",
     "Pinch zoom is disabled.",
     "Remove user-scalable=no and maximum-scale=1 from the viewport meta tag; zoom is an accessibility feature and iOS Safari may ignore the block anyway."),
]

BODY_FONT_RE = re.compile(r"(?:^|[},\s])(?:html|body|:root)\s*\{([^}]*)\}", re.S)
SMALL_DIM_RE = re.compile(r"\b(?:width|height)\s*:\s*(\d+(?:\.\d+)?)(?![\d.%])")
HEX_STYLE_RE = re.compile(r"\b(?:color|backgroundColor|borderColor|tintColor|shadowColor)\s*:\s*['\"]#[0-9a-fA-F]{3,8}['\"]")


def iter_files(paths):
    for p in paths:
        if os.path.isfile(p):
            yield p
            continue
        for root, dirs, files in os.walk(p):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
            for f in sorted(files):
                yield os.path.join(root, f)


def mac_only_lines(lines):
    """Set of 1-based line numbers inside `#if os(macOS)` branches."""
    out, stack = set(), []
    for n, line in enumerate(lines, 1):
        s = line.strip()
        if s.startswith("#if"):
            stack.append(("os(macOS)" in s or "canImport(AppKit)" in s) and "!os(macOS)" not in s)
        elif s.startswith("#else") or s.startswith("#elseif"):
            if stack:
                stack[-1] = False
        elif s.startswith("#endif"):
            if stack:
                stack.pop()
        elif any(stack):
            out.add(n)
    return out


def window(lines, n, before, after):
    return "\n".join(lines[max(0, n - 1 - before):n + after])


def element_text(lines, n):
    """Text of the JSX opening tag starting on line n (up to the first closing > not part of =>)."""
    out = []
    for k in range(n - 1, min(len(lines), n + 7)):
        out.append(lines[k] if k > n - 1 else lines[k][lines[k].find("<"):])
        if re.search(r"(?<![=-])>", out[-1][1:] if k == n - 1 else out[-1]):
            break
    return "\n".join(out)


def is_comment(stripped):
    return stripped.startswith(("//", "/*", "*", "<!--"))


def suppressed(rid, lines, n, mac_lines):
    line = lines[n - 1]
    if rid in {"macos-api", "macos-checkbox", "macos-menubarextra", "macos-settings-scene", "macos-radiogroup"}:
        return n in mac_lines
    if rid == "fixed-font-size":
        return bool(re.search(r"ScaledMetric|UIFontMetrics|scaledFont|relativeTo", window(lines, n, 3, 3)))
    if rid == "ignores-safe-area":
        return bool(re.search(r"\b(Color|LinearGradient|RadialGradient|AngularGradient|Image|Material|background|ZStack)\b|\.(regularMaterial|thinMaterial|ultraThinMaterial|thickMaterial)",
                              window(lines, n, 3, 1)))
    if rid == "small-tap-target":
        ctx = window(lines, n, 2, 1)
        if not re.search(r"\b(Button|Image|Label)\b|onTapGesture", ctx):
            return True
        return bool(re.search(r"minWidth:\s*44|minHeight:\s*44|\.contentShape|\.accessibilityHidden\(\s*true", ctx)) \
            or bool(re.search(r"\b(Circle|Rectangle|RoundedRectangle|Capsule|Divider|Spacer|ProgressView)\b", line))
    if rid == "dynamic-type-cap":
        return "//" in line and re.search(r"//.*\S", line.split("...", 1)[-1]) is not None
    return False


def scan_lines(path, text, rules, findings, kind):
    compiled = [(rid, sev, re.compile(rx, re.I if rid in {"rn-toast"} else 0), msg, fix)
                for rid, sev, rx, msg, fix in rules]
    lines = text.splitlines()
    mac_lines = mac_only_lines(lines) if kind == "swift" else set()
    for n, line in enumerate(lines, 1):
        if is_comment(line.strip()):
            continue
        for rid, sev, rx, msg, fix in compiled:
            m = rx.search(line)
            if not m:
                continue
            if suppressed(rid, lines, n, mac_lines):
                continue
            if rid == "fixed-font-size":
                size = float(m.group(1) or m.group(2))
                if size < 11:
                    findings.append(Finding("warn", "font-below-minimum", path, n,
                                            f"Font size {size:g} pt is below the iOS minimum of 11 pt.",
                                            "Use at least 11 pt (body text is 17 pt) and prefer a text style that scales with Dynamic Type."))
                    continue
            if rid == "small-tap-target":
                dims = [float(x) for x in SMALL_DIM_RE.findall(line)]
                if not dims or all(d >= 44 for d in dims):
                    continue
            if rid == "rn-max-font-multiplier":
                val = float(m.group(1))
                if val == 0 or val >= 1.5:
                    continue
            if rid == "rn-small-touch-target":
                el = element_text(lines, n)
                dims = [float(x) for x in SMALL_DIM_RE.findall(el)]
                if not dims or all(d >= 44 for d in dims) or "hitSlop" in el:
                    continue
            findings.append(Finding(sev, rid, path, n, msg, fix))


def audit(paths):
    findings: list[Finding] = []
    counts = {"swift": 0, "js": 0, "dart": 0, "web": 0}
    swift_texts: list[tuple[str, str]] = []
    js_texts: list[tuple[str, str]] = []
    dart_texts: list[tuple[str, str]] = []
    web_texts: list[tuple[str, str]] = []

    for path in iter_files(paths):
        ext = os.path.splitext(path)[1].lower()
        if ext not in ALL_EXT:
            continue
        try:
            text = open(path, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        if ext in SWIFT_EXT:
            counts["swift"] += 1
            swift_texts.append((path, text))
            scan_lines(path, text, SWIFT_LINE_RULES, findings, "swift")
        elif ext in JS_EXT:
            counts["js"] += 1
            js_texts.append((path, text))
            scan_lines(path, text, JS_LINE_RULES, findings, "js")
        elif ext in DART_EXT:
            counts["dart"] += 1
            dart_texts.append((path, text))
            scan_lines(path, text, DART_LINE_RULES, findings, "dart")
        else:
            counts["web"] += 1
            web_texts.append((path, text))
            scan_lines(path, text, WEB_LINE_RULES, findings, "web")
            for m in BODY_FONT_RE.finditer(text):
                ff = re.search(r"font-family:\s*([^;]+)", m.group(1))
                if ff and not re.search(r"-apple-system|system-ui|BlinkMacSystemFont|SF Pro", ff.group(1)):
                    findings.append(Finding("hint", "web-font-family", path, text[:m.start()].count("\n") + 1,
                                            "Base font is not the system font.",
                                            "Use font-family: -apple-system, system-ui, sans-serif so text matches iOS and honors Dynamic Type via font: -apple-system-body."))

    # Swift project-level checks (only for a complete app target).
    allswift = "\n".join(t for _, t in swift_texts)
    if counts["swift"] and re.search(r"@main\s+(struct|final class|class)\s+\w+\s*:\s*App\b", allswift):
        app = "(project)"
        icon_only = re.search(r"\bButton\b[^{}]*\{\s*Image\(systemName:|label:\s*\{\s*Image\(systemName:", allswift)
        if icon_only and not re.search(r"\.accessibilityLabel\(", allswift):
            findings.append(Finding("warn", "no-accessibility-labels", app, 0,
                                    "Icon-only buttons exist but no .accessibilityLabel anywhere.",
                                    "Give every icon-only control .accessibilityLabel(\"...\") (and prefer Label so the title doubles as the label)."))
        if not re.search(r"sensoryFeedback|UIFeedbackGenerator|UIImpactFeedbackGenerator|UINotificationFeedbackGenerator|UISelectionFeedbackGenerator", allswift):
            findings.append(Finding("hint", "no-haptics", app, 0,
                                    "No haptic feedback found.",
                                    "Consider .sensoryFeedback(...) or UIFeedbackGenerator for confirmations, errors and selection changes; use it sparingly."))
        for path, text in swift_texts:
            if re.search(r"\bTabView\b", text):
                n = len(re.findall(r"(?<![\w.])Tab\s*\(", text)) + len(re.findall(r"\.tabItem\b", text))
                if n > 5:
                    findings.append(Finding("hint", "too-many-tabs", path, 0,
                                            f"TabView with {n} tabs.",
                                            "Tab bars hold a small set (5 or fewer on iPhone). Move the rest into a More tab, a sidebar (.sidebarAdaptable) or a list."))
        if not re.search(r"horizontalSizeClass|verticalSizeClass|NavigationSplitView|\.sidebarAdaptable|UISplitViewController", allswift):
            findings.append(Finding("hint", "no-size-class-handling", app, 0,
                                    "No size-class handling found (iPad support unknown).",
                                    "If the app runs on iPad, adapt to size classes: NavigationSplitView or .sidebarAdaptable for regular width, and test Split View and Stage Manager."))

    # React Native project-level checks.
    if counts["js"]:
        alljs = "\n".join(t for _, t in js_texts)
        if re.search(r"from\s+['\"]react-native['\"]|require\(['\"]react-native['\"]\)", alljs):
            hex_hits = [(p, t[:m.start()].count("\n") + 1) for p, t in js_texts for m in HEX_STYLE_RE.finditer(t)]
            if hex_hits and not re.search(r"PlatformColor|DynamicColorIOS|useColorScheme|Appearance\.", alljs):
                p, n = hex_hits[0]
                findings.append(Finding("hint", "rn-hardcoded-colors", p, n,
                                        f"{len(hex_hits)} hard-coded hex colors in styles and no PlatformColor, DynamicColorIOS or useColorScheme anywhere.",
                                        "Use PlatformColor('label'), DynamicColorIOS({light, dark}) or useColorScheme() so Dark Mode and Increase Contrast work."))

    # Flutter project-level checks.
    if counts["dart"]:
        alldart = "\n".join(t for _, t in dart_texts)
        if re.search(r"\bMaterialApp\b", alldart) and not re.search(r"Cupertino|\.adaptive\b", alldart):
            findings.append(Finding("hint", "flutter-no-cupertino", "(project)", 0,
                                    "MaterialApp with no Cupertino widgets or .adaptive constructors.",
                                    "Use Cupertino widgets or .adaptive constructors (Switch.adaptive, Slider.adaptive, showAdaptiveDialog) on iOS so controls, navigation and swipe-back feel native."))

    # Web project-level checks.
    if counts["web"]:
        allweb = "\n".join(t for _, t in web_texts)
        if not re.search(r"prefers-color-scheme|color-scheme\s*:", allweb):
            findings.append(Finding("warn", "web-no-dark-mode", "(project)", 0,
                                    "No dark mode handling found.",
                                    "Define light/dark tokens with @media (prefers-color-scheme: dark) and set color-scheme: light dark."))
        if not re.search(r"env\(\s*safe-area-inset", allweb):
            for path, text in web_texts:
                vm = re.search(r"<meta[^>]+name=['\"]viewport['\"][^>]*>", text)
                if vm and "viewport-fit=cover" not in vm.group(0):
                    findings.append(Finding("hint", "web-viewport-fit", path, text[:vm.start()].count("\n") + 1,
                                            "Viewport lacks viewport-fit=cover and no env(safe-area-inset-*) is used.",
                                            "Add viewport-fit=cover and pad edge-anchored UI with env(safe-area-inset-top/bottom/left/right) so content clears the notch, Dynamic Island and home indicator."))
                    break
    return findings, counts


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--strict", action="store_true", help="exit 1 when any warn-level finding exists")
    args = ap.parse_args()

    findings, counts = audit(args.paths)
    findings.sort(key=lambda f: (f.severity != "warn", f.path, f.line))
    if args.json:
        print(json.dumps([asdict(f) for f in findings], indent=2, ensure_ascii=False))
    else:
        print(f"Scanned {counts['swift']} Swift, {counts['js']} JS/TS, {counts['dart']} Dart and {counts['web']} web files: "
              f"{sum(f.severity == 'warn' for f in findings)} warnings, {sum(f.severity == 'hint' for f in findings)} hints.")
        for f in findings:
            loc = f.path if f.line == 0 else f"{f.path}:{f.line}"
            print(f"\n[{f.severity}] {f.rule}: {loc}\n  {f.message}\n  fix: {f.fix}")
    if args.strict and any(f.severity == "warn" for f in findings):
        sys.exit(1)


if __name__ == "__main__":
    main()
