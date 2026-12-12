# Gathering evidence for a design review

Platform-neutral rules for collecting evidence. The platform skill's `references/review-notes.md` holds the concrete recipes (which files to read, which scripts to run, how to drive a running app). A finding is only as good as its evidence, so settle this before the passes.

## Contents
- [What each input can show](#what-each-input-can-show)
- [Code](#code)
- [Screenshots](#screenshots)
- [A running app](#a-running-app)
- [Figma](#figma)
- [Web mockups](#web-mockups)
- [Written specs](#written-specs)
- [Asking for missing evidence](#asking-for-missing-evidence)

## What each input can show

| Input | Shows well | Can't show |
|---|---|---|
| Code | Structure, commands, shortcuts, control choice, colors and fonts as written, accessibility labels | Rendering, contrast, density, runtime behavior |
| Screenshots | Layout, hierarchy, appearance, control choice, density | Behavior, shortcuts, unseen menus, keyboard and screen-reader access |
| Running app | Almost everything, including menus, focus and window states | System-wide settings you must not change without asking |
| Figma | Layout, type and color values, states the designer drew | Behavior, commands, focus |
| Web mockup | Layout, CSS values, both color schemes, focus styles | Native menus, native materials, native dialogs |
| Written spec | Information architecture, commands, flows, control plans | Everything visual |

Anything an input can't show goes to "Not verified" in the report, never into a guessed finding.

## Code

Read scenes or entry points first, then commands and menus, then toolbars and context menus, then the main views. Run the platform skill's audit script if it has one, and treat its output as candidates. Mark rendering-dependent findings "likely" unless a screenshot or a run confirms them.

## Screenshots

Record for each image: which screen or window, light or dark, active or inactive, size, and which transient UI (menus, popovers) is visible. Judge sizes against known system elements rather than in pixels, using the reference sizes in the platform's review notes.

## A running app

Drive only the app under review, through the computer-use or simulator tools available. Ask before changing anything system-wide (appearance, accent, accessibility settings); ask for screenshots instead when in doubt. Read the accessibility tree where the tools allow it.

## Figma

Fetch frames with the Figma tools (screenshot plus design context for exact values). If the connector needs authorization, tell the user instead of guessing. Check that light and dark frames exist, and frames for empty, loading and error states.

## Web mockups

Open the page in a browser tool, check both color schemes and a narrow width, and read computed styles with a short script. Note which native surfaces the mockup only imitates, and review the plan for those.

## Written specs

Review the information architecture, the command list and where each command lives, the planned controls, presentation choices and settings. Propose the corrected structure (for example a menu bar table) when it helps; everything visual goes to "Not verified".

## Asking for missing evidence

When evidence for an important pass is missing, ask once, with a short list of specific artifacts (the platform's review notes list the usual ones), and continue with what you have.
