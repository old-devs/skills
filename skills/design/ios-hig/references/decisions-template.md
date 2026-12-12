# iOS UI decisions file template

Copy this into the project as `docs/ios-ui.md` and keep it current. It is the project's memory of UI decisions: ios-hig reads it before building, and ui-review reads it as intent, so a departure listed here becomes a question in a review instead of a finding. Keep it short and factual; update it whenever a decision changes.

```markdown
# iOS UI decisions

## App
- Archetype: <tab-based | hierarchical | document-based | single-screen utility | immersive>
- Stack: <SwiftUI | UIKit | SwiftUI + UIKit | React Native/Expo | Flutter | PWA>, minimum iOS <17 | 18 | 26>
- Devices: <iPhone only | iPhone and iPad>; orientations: <portrait | all>

## Navigation
- Tabs (in order): <Tab: symbol, root screen>
- Stacks: <root → detail → ...>
- iPad: <sidebar via .sidebarAdaptable | NavigationSplitView with N columns | same as iPhone (reason)>
- Search: <search tab | search field on <screen>>

## Actions
| Action | Screen | Placement | Gesture | iPad shortcut |
|---|---|---|---|---|
| New <item> | <list> | toolbar trailing | none | ⌘N |

## Presentation
- <task>: <sheet (detents) | full screen | popover on iPad | alert | confirmation dialog>

## Settings and permissions
- In-app settings: <where>; Settings app bundle: <yes | no>
- Permissions: <permission: moment it is requested, purpose string>

## System features
- <widgets sizes | Live Activity | App Shortcuts | Control Center control | notifications>

## Deliberate departures from the HIG
- <decision>: <reason>, decided <date>

## Accessibility and states
- <custom controls and their accessibility treatment; Dynamic Type limits and why; empty, loading, error and offline states; undo coverage>
```
