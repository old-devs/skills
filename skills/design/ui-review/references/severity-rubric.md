# Severity rubric

Severity answers one question: how much does this hurt someone who uses the platform every day? Judge by impact on people, not by distance from the guideline text. Concrete examples per area live in the platform skill's `references/review-notes.md`.

## Contents
- [Levels](#levels)
- [Boundary cases](#boundary-cases)
- [Questions versus findings](#questions-versus-findings)
- [Confidence](#confidence)

## Levels

| Level | Meaning | Test |
|---|---|---|
| **S1 Blocker** | Breaks a convention people rely on, blocks a group of users, or risks data loss | Would an experienced user of this platform get stuck, lose work, or be unable to use the feature by keyboard or screen reader? |
| **S2 Major** | Visibly non-native or inconsistent; people can work around it, but it costs trust and speed | Would a user say "this feels like a port", or need an extra step compared with other apps on the platform? |
| **S3 Minor** | Polish: wording, capitalization, spacing, small inconsistencies | Would only a careful reviewer notice? |

Order findings by severity and, within a level, by how much of the app each one affects.

## Boundary cases

- **Same issue, many places:** report it once at the severity of its worst instance and list every location.
- **Accessibility floors at S2:** a problem that blocks keyboard or screen-reader use of a core feature is S1.
- **Data loss raises severity:** anything that can lose work without undo is S1, even when it looks like a control-choice issue.
- **Frequency matters:** the same flaw in the main window outranks it in a rarely opened panel.
- **OS minimum:** a fix that needs an API newer than the app's minimum OS isn't a fix without a fallback.

## Questions versus findings

Put an item under **Questions** when the input suggests the departure is deliberate and defensible, and always when the project's decisions file lists it. Phrase it neutrally: what you saw, the guideline default, and what would make the choice work (for example "keep it, and add the commands to the menu bar"). The platform's review notes list the usual cases.

## Confidence

When the evidence is indirect (code without screenshots, one screenshot of a complex flow), mark the finding "likely" and say what would confirm it. Don't promote a likely finding to S1 without confirming it.
