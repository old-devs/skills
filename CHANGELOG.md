# Changelog

All notable changes to the old-devs-skills plugin. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html):

- **major:** a skill is removed or renamed, or its contract changes (for example the files a platform skill must provide to ui-review);
- **minor:** a new skill, or new behavior in an existing one;
- **patch:** fixes and wording changes that keep behavior.

Add entries under **Unreleased** as you work; `scripts/release.sh` turns that section into the next version.

## [Unreleased]

## [0.3.0] - 2026-12-12

### Added

- `ios-hig`: design and build native iPhone and iPad app UI by Apple's Human Interface Guidelines (iOS and iPadOS 26 and later, Liquid Glass). Destinations-and-actions workflow, archetypes, impact ladder, the `docs/ios-ui.md` decisions file, references for navigation and structure, controls, foundations (Dynamic Type, safe areas, colors), input and system features (gestures, haptics, iPad keyboard, pointer and Pencil, widgets, Live Activities, notifications), patterns, SwiftUI app structure and API map, React Native/Expo, Flutter and HTML/PWA, plus `scripts/audit_ios_ui.py`.
- `apple-hig-core`: Apple-wide rules shared by the platform skills (writing and inclusion, privacy and permissions, SF Symbols, materials and Liquid Glass, states and feedback, system integration).

### Changed

- `ui-review` detects iOS and iPadOS input and loads `ios-hig`.
- `macos-hig` moved its Apple-wide sections to `apple-hig-core` and loads it for those rules; Mac-specific facts stay in `macos-hig`.
- Audits started from `macos-hig` or `ios-hig` now use ui-review's report format (S1/S2/S3 with `file:line` citations), and review notes ask for measured contrast ratios for hard-coded colors.

## [0.2.0] - 2026-12-12

### Changed

- Renamed the `design-review` skill to `ui-review` (invoke it as `ui-review`; its folder and docs page moved accordingly). The platform contract is unchanged: guideline skills still provide `review-checklist.md` and `review-notes.md`.

## [0.1.0] - 2026-12-12

### Added

- `macos-hig`: design and build native macOS app UI by Apple's Human Interface Guidelines (macOS 26 and later, Liquid Glass). Command-first workflow, app archetypes, impact ladder, the `docs/mac-ui.md` decisions file, and references for windows and navigation, menus and keyboard, controls, visual foundations, patterns, SwiftUI app structure, the SwiftUI/AppKit API map and Electron/Tauri. Swift APIs type-checked against the macOS 27 SDK.
- `macos-hig/scripts/audit_macos_ui.py`: heuristic HIG lint for Swift and web code, and a `--commands` mode that lists scenes, menu commands, shortcuts, toolbar and context-menu items with a parity check.
- `design-review`: platform-agnostic design review with S1/S2/S3 severity, evidence rules and a fixed report format; loads the platform guideline skill through its `review-checklist.md` and `review-notes.md` contract.
- Plugin packaging: `old-devs` marketplace, `old-devs-skills` plugin, docs pages, MIT license.

[Unreleased]: https://github.com/old-devs/skills/compare/v0.3.0...HEAD
[0.3.0]: https://github.com/old-devs/skills/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/old-devs/skills/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/old-devs/skills/releases/tag/v0.1.0
