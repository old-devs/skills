# old-devs skills

Agent skills from old developers who still care how software feels. The first set teaches coding agents to build and review **native macOS, iPhone and iPad app interfaces** by Apple's Human Interface Guidelines, so a "Mac app" stops coming out as an iPhone app in a window and an iPhone app stops coming out as a website or an Android app. Websites come next.

The skills are small, composable and plain Markdown. They work in Claude Code, Codex and any harness that reads Agent Skills. Fork them, adapt them, make them yours.

## Installation

The plugin updates itself. The symlink route gives you editable files that a `git pull` keeps current. Pick one per agent, because installing both gives you every skill twice.

<details open>
<summary><strong>Claude Code</strong></summary>

```bash
claude plugin marketplace add old-devs/skills
claude plugin install old-devs-skills@old-devs
```

Or inside a session: `/plugin marketplace add old-devs/skills`, then `/plugin install old-devs-skills@old-devs`.

</details>

<details>
<summary><strong>Codex</strong></summary>

```bash
codex plugin marketplace add old-devs/skills
codex plugin add old-devs-skills@old-devs
```

</details>

<details>
<summary><strong>Any other agent, or editable files</strong> (manual updates)</summary>

```bash
npx skills@latest add old-devs/skills
```

Or clone the repo and run `scripts/link-skills.sh`, which symlinks every skill into `~/.claude/skills`, `~/.agents/skills` and `$CLAUDE_CONFIG_DIR/skills` (when set).

</details>

## Versions and updates

Releases follow [semantic versioning](https://semver.org): the version is in `.claude-plugin/plugin.json`, each release has a `vX.Y.Z` tag, a [GitHub Release](https://github.com/old-devs/skills/releases) and an entry in [CHANGELOG.md](./CHANGELOG.md).

See which version you have, then update:

```bash
claude plugin list
```

```bash
claude plugin marketplace update old-devs && claude plugin update old-devs-skills@old-devs
```

Restart Claude Code after an update to load the new version.

## Skills

### Design

#### Model-invoked

Model- or user-reachable: type the name, or the agent reaches for it when a task fits.

- **[macos-hig](./skills/design/macos-hig/SKILL.md)**: Design and build native macOS app UI by Apple's Human Interface Guidelines (macOS 26+, Liquid Glass), SwiftUI and AppKit first, with Electron, Tauri and HTML mockups as a secondary path. Command-first workflow, archetype-based window structure, and references for menus and shortcuts, controls, typography and color, patterns, and implementation. [Docs](./docs/design/macos-hig.md)
- **[ios-hig](./skills/design/ios-hig/SKILL.md)**: Design and build native iPhone and iPad app UI by Apple's Human Interface Guidelines (iOS and iPadOS 26+, Liquid Glass), SwiftUI and UIKit first, with React Native/Expo, Flutter and HTML/PWA as secondary paths. Destinations-and-actions workflow, archetypes, Dynamic Type, safe areas, iPad adaptation, widgets and Live Activities. [Docs](./docs/design/ios-hig.md)
- **[apple-hig-core](./skills/design/apple-hig-core/SKILL.md)**: Apple-wide rules shared by the platform skills: writing, inclusion, privacy and permissions, SF Symbols, Liquid Glass concepts, states and feedback, sharing, iCloud, App Intents. [Docs](./docs/design/apple-hig-core.md)
- **[ui-review](./skills/design/ui-review/SKILL.md)**: Review an app's UI against its platform's guidelines and return prioritized, evidence-backed findings with concrete fixes. Works from code, screenshots, a running app, Figma or a written spec. Covers macOS, iOS and iPadOS today; web is planned. [Docs](./docs/design/ui-review.md)

## How they fit together

```
build:   macos-hig / ios-hig ──▶ (apple-hig-core for shared rules) ──▶ app UI
review:  ui-review ──▶ loads the platform skill ──▶ report ──▶ fix plan ──▶ platform skill
```

`ui-review` is platform-agnostic: it detects the platform and loads that platform's guideline skill, which supplies the review checklist and review notes. Building and reviewing therefore share one source of truth, and adding a platform (web next) means adding a guideline skill, not another review skill.

## Sources

The guidance is condensed and paraphrased from Apple's [Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/) (December 2026 edition, macOS 26 and later). Each section of a reference file names the HIG page it came from, so it can be re-checked when Apple updates the guidelines. Swift APIs were verified by type-checking against the macOS 27 SDK. Apple, macOS, SF Symbols and Liquid Glass are trademarks of Apple Inc. This project is not affiliated with Apple.

## Contributing

Repo conventions live in [AGENTS.md](./AGENTS.md). Each skill keeps its test cases in `evals/` in the `claude plugin eval` layout. To run them, from a skill's folder (these are real, billed model runs):

```bash
claude plugin eval . --allow-tools Write,Edit,Bash --scaffold
```
