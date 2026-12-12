# Working in this repo

This repo holds the old-devs agent skills and ships them as one Claude Code plugin, `old-devs-skills`, from its own marketplace, `old-devs` (`.claude-plugin/marketplace.json`).

## Layout

Skills live in bucket folders under `skills/`:

- `design/`: designing and reviewing app interfaces (macOS HIG today)
- `in-progress/`: beta, public on purpose, feedback wanted, not shipped in the plugin
- `deprecated/`: no longer used

`design/` is the promoted bucket. Every skill in it must have:

1. an entry in `.claude-plugin/plugin.json`'s `skills` array (the plugin ships exactly the promoted set);
2. a line in the top-level `README.md` and in `skills/design/README.md`, with the skill name linked to its `SKILL.md`, grouped under **Model-invoked** or **User-invoked**;
3. a human-facing docs page at `docs/design/<skill-name>.md`, written by [.agents/writing-docs.md](./.agents/writing-docs.md);
4. an `agents/openai.yaml` next to its `SKILL.md` with Codex UI metadata (`interface.display_name`, `interface.short_description`).

Skills in `in-progress/` and `deprecated/` appear in none of these.

Run `claude plugin validate . --strict` after touching either manifest.

## Skills

- A skill folder holds `SKILL.md` (frontmatter `name` and `description`, body under about 300 lines) plus optional `references/` (loaded on demand, each with a Contents list when longer than 100 lines), `scripts/` (executable helpers, standard library only) and `evals/` (test cases in the `claude plugin eval` layout).
- **Invocation.** A skill is either model-invoked (the default: the `description` is model-facing and carries rich trigger phrasing) or user-invoked (`disable-model-invocation: true` in the frontmatter and `policy.allow_implicit_invocation: false` in `agents/openai.yaml`; the `description` is a one-line human summary). Keep both harnesses in sync.
- **Dependencies between skills** are explicit instructions to call the Skill tool with the other skill's name (`Call the Skill tool with "macos-hig"`), never a relative path into another skill's folder. Shared reference material lives inside the skill that owns it.
- **Sources.** Guidance derived from Apple's Human Interface Guidelines is paraphrased and condensed, never copied verbatim beyond API names, menu titles and short labels. Each section of a reference file ends with an `<!-- HIG: page -->` comment naming its source page, so it can be re-verified when Apple updates the HIG.
- **APIs.** Every SwiftUI, AppKit, Electron or Tauri API named in a skill must exist. Verify Swift APIs by type-checking against the installed SDK (`xcrun swiftc -typecheck`); mark anything unverified with "(verify)".
- Every skill that dispatches a subagent says to start it with a fresh context window.

## Platform skill contract

`ui-review` is platform-agnostic. Each platform guideline skill (`macos-hig` and `ios-hig` today; `web-ui` planned) must provide `references/review-checklist.md` (checklist sections in the shared pass order: structure, commands, controls, presentation, visuals, states, accessibility, archetype specifics) and `references/review-notes.md` (severity examples per area, usual questions, evidence recipes per input type), and say so in its SKILL.md. Apple-wide material (writing, inclusion, privacy and permissions, SF Symbols, Liquid Glass concepts, states and feedback, sharing, iCloud, App Intents) lives once in the model-invoked reference skill `apple-hig-core`; platform skills keep only platform specifics and point to it. When a rule applies to every Apple platform, put it in the core, not in a platform skill. Guideline skills are named `<platform>-hig` (or `web-ui`), never with "design" in the name.

## Prose

- English everywhere in skills and docs. Trigger phrases in other languages may appear inside a `description`.
- No em-dashes in prose (`SKILL.md`, references, docs, `README.md`, `CHANGELOG.md`, code comments). Rewrite the sentence with a comma, colon, period, parentheses or a conjunction, whichever it actually wants; never do a blind character substitution.
- Explain the why behind a rule instead of shouting MUST.

## Releases

Semantic versioning, one version for the whole plugin, kept in `.claude-plugin/plugin.json` (Claude Code offers an update only when it changes):

- **major:** a skill is removed or renamed, or a contract changes (such as the files a platform skill provides to ui-review);
- **minor:** a new skill or new behavior;
- **patch:** fixes and wording that keep behavior.

Add a line under `## [Unreleased]` in `CHANGELOG.md` with every user-visible change. To release, from a clean `main`, run `scripts/release.sh patch|minor|major --push`: it bumps the version, turns Unreleased into the new section, runs `claude plugin validate . --strict`, commits `chore: release vX.Y.Z`, tags `vX.Y.Z` and pushes. The Release workflow (`.github/workflows/release.yml`) checks that the tag matches `plugin.json` and publishes a GitHub Release with the changelog section as notes.

## Local install for development

`scripts/link-skills.sh` symlinks every skill outside `deprecated/` into the local skill directories (`~/.claude/skills`, `~/.agents/skills`, and `$CLAUDE_CONFIG_DIR/skills` when that variable is set). A `git pull` then keeps them current; re-run the script after adding, removing or renaming a skill. Pick either the plugin or the symlinks, never both, or every skill shows up twice.
