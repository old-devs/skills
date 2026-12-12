# Mac UI decisions file template

Copy this into the project as `docs/mac-ui.md` and keep it current. It is the project's memory of UI decisions: macos-hig reads it before building, and design-review reads it as intent, so a departure listed here becomes a question in a review instead of a finding. Keep it short and factual; update it whenever a decision changes.

```markdown
# Mac UI decisions

## App
- Archetype: <library | document-based | editor | menu bar utility | single-purpose utility>
- Stack: <SwiftUI | AppKit | SwiftUI + AppKit | Electron | Tauri>, minimum macOS <14 | 15 | 26>
- Scenes: <main WindowGroup/Window/DocumentGroup, Settings, MenuBarExtra (menu style), auxiliary windows>
- Dock icon: <yes | no (LSUIElement)>

## Window
- Regions: <sidebar sections / content / inspector>
- Default size <w×h>, minimum <w×h>; sidebar collapses below <width>
- Title: <what the window title shows>; subtitle: <if any>
- Toolbar (leading → trailing): <items>; customizable: <yes | no>

## Commands
| Menu | Item | Shortcut | Toolbar | Context menu |
|---|---|---|---|---|
| File | New <Item> | ⌘N | yes | no |

## Settings
- Panes: <General, ...>; layout: <grouped form | columns>

## Deliberate departures from the HIG
- <decision>: <reason>, decided <date>

## Accessibility and states
- <custom controls and their accessibility treatment; empty, loading and error states; undo coverage>
```
