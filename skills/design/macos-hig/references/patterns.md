# App-level patterns on macOS

Decisions for cross-cutting app behavior on the Mac: the Settings window, document handling, feedback and
loading, notifications, help, printing, accounts, sharing, charts, widgets and controls, AI features,
Mac Catalyst, launch and onboarding. Read the section you need while designing or coding; each rule is
imperative and macOS-only. Items marked *(convention)* are long-standing Mac practice not spelled out in
the current HIG text.

## Contents

- [Settings window](#settings-window)
- [Document-based apps](#document-based-apps)
- [Undo and redo](#undo-and-redo) (shared)
- [Feedback and status](#feedback-and-status) (shared)
- [Entering data](#entering-data) (shared)
- [Loading and progress](#loading-and-progress) (shared)
- [Launching and state restoration](#launching-and-state-restoration)
- [Onboarding](#onboarding) (shared)
- [Multitasking on the Mac](#multitasking-on-the-mac)
- [Notifications](#notifications)
- [Offering help](#offering-help)
- [Printing](#printing)
- [Accounts and sign-in](#accounts-and-sign-in)
- [Privacy and permissions](#privacy-and-permissions) (shared)
- [Sharing and collaboration](#sharing-and-collaboration) (shared)
- [iCloud](#icloud) (shared)
- [Charts](#charts) (shared)
- [Widgets on the Mac](#widgets-on-the-mac)
- [Control Center controls](#control-center-controls) (shared: App Intents)
- [Generative AI and machine learning](#generative-ai-and-machine-learning)
- [Mac Catalyst](#mac-catalyst)

## Settings window
<!-- HIG: settings, the-menu-bar, buttons (help buttons), toggles -->

**Opening it**

- Put **Settings…** in the App menu, directly after About *AppName* (About sits alone in the first group;
  Settings and any custom app-config items form the next group). Shortcut **Command-Comma**.
- The item was called "Preferences…" before macOS 13 *(convention)*; use "Settings…" now.
- Never put a Settings/gear button in a main window toolbar, because it wastes space reserved for frequent commands.
- Document-level options (apply to one document) go in the **File** menu, not in Settings.
- SwiftUI: declare a `Settings { … }` scene; the menu item and Command-Comma come for free. Open it from
  code with `SettingsLink` or the `openSettings` environment action. AppKit: a window controller whose
  content is an `NSTabViewController` with `tabStyle = .toolbar`.

**Window chrome and behavior**

| Aspect | Rule | Why |
|---|---|---|
| Minimize / zoom buttons | Dimmed (disabled); only close is active | Command-Comma reopens it instantly, so no Dock copy is needed; window sizes itself to the pane, so zoom is pointless |
| Toolbar | Pane-switching toolbar: always visible, **not customizable**, selected pane button always highlighted | People rely on a stable map of the settings areas |
| Title | Name of the current pane (e.g. "General", "Accounts"); single-pane window: "*AppName* Settings" | Title tells people where they are |
| Size | Window height animates to fit each pane; not user-resizable | Settings window accommodates the current pane |
| Reopen | Restore the last viewed pane | People tend to tweak related settings repeatedly |
| Apply | Changes take effect immediately; no OK/Apply/Cancel buttons *(convention)* | Mac settings windows are modeless |

- SwiftUI: `TabView` inside the `Settings` scene, each tab with `.tabItem { Label("General", systemImage: "gear") }`
  produces the toolbar panes. Persist the selected tab (e.g. `@AppStorage`) so it reopens on the last pane.
- AppKit: remove `.miniaturizable` and `.resizable` from the window's `styleMask`.

**What belongs in Settings**

- Only general, rarely changed, app-wide options (window behavior, accounts, default formats, sync).
- Keep the number of settings minimal; choose defaults that suit most people so nobody must visit Settings first.
- Task-specific options (show/hide parts of a view, sort, filter) stay in the view they affect (View menu,
  toolbar, or inline controls).
- Don't ask for setup data you can detect (Dark Mode, connected hardware, system locale).
- Don't duplicate systemwide settings (accessibility, scrolling, appearance, authentication, biometrics);
  that implies the system choice doesn't apply to your app. Link to System Settings instead if relevant.
- If you send notifications (including marketing ones), offer in-app controls for them here.

**Laying out a pane** (two accepted styles; pick one and use it in every pane)

1. **Grouped form** (System Settings look, macOS 13+): rounded inset sections of rows, label on the leading
   side, control trailing. SwiftUI `Form { Section { … } }.formStyle(.grouped)`.
   - In a grouped form use **mini switches** (`.toggleStyle(.switch).controlSize(.mini)`) so row heights
     match other controls; for a parent/child hierarchy use a regular switch for the parent and mini
     switches for subordinates.
2. **Classic columns** *(convention)*: a vertical alignment axis near the center of the pane; labels
   right-aligned to the axis and ending in a colon, controls left-aligned after it; checkbox groups and
   radio groups hang off the same axis under a single label. SwiftUI `.formStyle(.columns)`; AppKit
   `NSGridView`.
   - Use **checkboxes** (not switches) for hierarchies: align on the leading edge and indent dependents;
     show the parent's mixed state when children differ (`allowsMixedState`).
- Prefer a switch only for a setting that governs a whole group of functionality.
- A push button that opens another window/sheet gets a trailing ellipsis ("Edit…").
- Help button (if any): one per window, in the **lower-left or lower-right corner** of the pane, opening the
  help topic for that pane.

**Avoid**: gear button in the main toolbar; customizable or hideable settings toolbar; enabled zoom/minimize;
OK/Cancel on settings panes; settings that mirror system settings; opening on the first pane every time.

## Document-based apps
<!-- HIG: file-management, the-menu-bar (File menu), keyboards -->

**Creating and opening**

- New documents are titled **"Untitled"** (then "Untitled 2", …) until people name them.
- Provide New and Open in the File menu with standard shortcuts; also offer an Add (+) affordance where it
  fits, but the File menu is the canonical home.
- Use the standard open panel unless you have a strong reason; people know it from the Finder. If you build a
  custom browser, start in a sensible place (Documents, iCloud, last location) but allow browsing the whole
  file system, opening multiple files, and filtering.
- Retitle the open panel's default button to fit the task (e.g. "Insert" instead of "Open"): `NSOpenPanel.prompt`.
- Offer Quick Look previews for files you can't open, and ship a Quick Look preview/thumbnail extension for
  your custom file types so the Finder and Spotlight can preview them (`QLPreviewingController`,
  `QLThumbnailProvider`, in-app `QLPreviewPanel`).
- SwiftUI: `DocumentGroup` with `FileDocument`/`ReferenceFileDocument`; `.fileImporter`/`.fileExporter` for
  one-off panels. AppKit: `NSDocument` + `NSDocumentController`, `NSOpenPanel`, `NSSavePanel`.

**File menu items, in order** (include the ones you support)

| Item | Shortcut | Notes |
|---|---|---|
| New *Item* | Cmd-N | Name the item type ("New Event") |
| Open… | Cmd-O | Ellipsis when it shows a panel |
| Open Recent ▸ |: | File names only (no paths), most recent first, ends with **Clear Menu** |
| Close | Cmd-W | Option → Close All (Opt-Cmd-W); in tabbed windows becomes Close Tab (Option → Close Other Tabs); consider Close Window |
| Close File | Shift-Cmd-W | When one file can have several windows |
| Save | Cmd-S | First save of a new doc prompts for name/location; later saves create a version |
| Save All |: | |
| Duplicate | Shift-Cmd-S | Option → Save As…; prefer Duplicate over Save As/Export/Copy To, for a clearer relationship between files |
| Rename… |: | |
| Move To… |: | Choose new location |
| Export As… |: | Only for formats your app doesn't normally use; current doc stays open, export isn't opened |
| Revert To ▸ |: | With autosave on: recent versions + "Browse All Versions…" (version browser); chosen version replaces current |
| Page Setup… | Shift-Cmd-P | Only if you have per-document page parameters |
| Print… | Cmd-P | Standard Print panel |

**Saving**

- Autosave: save periodically while people edit, and when they close the document or switch apps. People
  shouldn't have to choose Save to keep work (`NSDocument.autosavesInPlace = true`).
- Hide filename extensions by default but honor the person's choice to show them in every open/save panel.
- Save panel: let people set name, location (default to a logical place), and (if you support several)
  **format via a pop-up menu** in the panel.
- Add an **accessory view** to the save (or open) panel for task-specific options (e.g. Mail's "Include
  attachments"): `NSSavePanel.accessoryView`.

**Unsaved-changes indicators**

| State | Close-button dot + dot in Window menu | "Edited" after title |
|---|---|---|
| Autosave **on** (default) | **Don't** show: it implies action is needed | Optional; remove as soon as autosave runs or people save |
| Autosave **off** (Desktop & Dock › "Ask to keep changes when closing documents") | **Show** | Optional, same removal rule |

- With autosave off, present a save dialog when people close the document, quit, log out, or restart.
- AppKit: `NSWindow.isDocumentEdited` drives the close-button dot; `NSDocument` manages this automatically.

**Finder Sync extensions** (apps that sync local/remote files; `FIFinderSync`)

- Badge Finder items with sync status; add context-menu items for file tasks (favorite, protect); add a
  toolbar button for global actions (start sync).

**Avoid**: custom file browsers that hide the file system; Save As as the primary "copy" command; showing
full paths in Open Recent; the unsaved dot when autosave is on; forcing explicit saves.

## Undo and redo
<!-- HIG: undo-and-redo -->

- Put Undo and Redo at the **top of the Edit menu**; shortcuts **Cmd-Z** and **Shift-Cmd-Z**.
- Name the action in the menu item: "Undo Typing", "Redo Bold" (`UndoManager.setActionName(_:)`).
- Show the result: if the undone change is off-screen, scroll to it/highlight it so people don't repeat undo.
- Don't cap undo depth needlessly; people expect to undo back to the document's open or last save.
- Consider coalescing related micro-changes (slider drags on one property) into one undo step, and offering
  "revert all changes since open/save" (Revert To).
- Add toolbar Undo/Redo buttons only if truly needed, using the standard symbols.
- SwiftUI: `@Environment(\.undoManager)`; AppKit: `NSResponder.undoManager`.

## Feedback and status
<!-- HIG: feedback, windows (bottom bar), alerts -->

- Match delivery to importance: passive status in place; interruption only for critical, actionable issues.
- Put status next to what it describes (a count in a toolbar/subtitle, a badge in a sidebar row). On Mac a
  window **bottom bar** (Finder's status bar: item count, selection, free space) may show small, non-critical
  info about the window's content, never critical controls, because windows are often dragged partly
  off-screen. For more info use an inspector.
- **Alerts sparingly**: only for critical, ideally actionable information; overuse trains people to dismiss them.
  Use an alert, not a notification, for errors in the foreground app.
- Warn before **unexpected, irreversible** data loss; don't warn when loss is the expected outcome (moving a
  file to the Trash).
- Confirm completion only for significant tasks; people assume success and need to hear about failure.
- When a command can't run, say why (and dim unavailable menu items rather than failing silently).
- Make feedback accessible: combine color with text/symbols/sound so it survives muted audio, VoiceOver, color
  blindness.

## Entering data
<!-- HIG: entering-data -->

- Get data from the system or by permission (contacts, location) instead of asking. Label fields or use a
  prompt ("name@example.com"); prefill sensible defaults.
- Prefer choices (pop-up button, menu, picker) over typing; accept drag and drop and paste.
- **Validate inline, when focus leaves a field**, not after submit and not on every keystroke (exception: new passwords and user names). Why: per-keystroke errors flash at people who are still typing. Use formatters for numbers, currency,
  percentages (SwiftUI `TextField(value:format:)`; AppKit `NumberFormatter`).
- Disable Continue/OK until required fields are filled.
- Error text names the cause and the fix ("Password needs 8 or more characters"), shown next to the field. Why: an error far from its field makes people hunt for it.
- On submit, move focus to the first invalid field (SwiftUI `@FocusState`; AppKit `window.makeFirstResponder(_:)`).
- Confirm before closing a sheet or window that holds unsaved input. Why: closing silently throws the work away.
- Support AutoFill with SwiftUI `.textContentType(_:)` (for example `.username`, `.password`, `.emailAddress`) and AppKit `NSTextField.contentType`.
- Mark the minority: label the optional fields when most are required, or the required ones when most are optional, and do it consistently across the app.
- Sensitive input: `SecureField` / `NSSecureTextField`. Never prefill a password field.
- Clipped text in a narrow field: show an **expansion tooltip** on hover (`NSTextField.allowsExpansionToolTips`).

## Loading and progress
<!-- HIG: loading, progress-indicators -->

- Show something immediately: placeholders (SwiftUI `.redacted(reason: .placeholder)`) that fill in as data
  arrives; a blank window reads as broken.
- Load in the background and keep the rest of the UI usable. Keep the main thread free: `async`/`await`, `Task`, background actors. Why: a blocked main thread shows the spinning beach ball.
- Respond to input within about 100 ms (show pressed, selected or busy state). Show a spinner only if the work lasts longer than about 1 s; use a progress bar for longer work of known size.
- Lists and tables with more than a few hundred rows rely on lazy reuse: `List`, `Table`, `NSTableView`, or `LazyVStack`. Don't use an eager `VStack` in a `ScrollView`. Why: eager stacks build every row up front.
- Long unavoidable waits: show useful content (tips, what's new) sized to the real wait.
- Download large assets after install/at quiet times (Background Assets framework).
- **Determinate** indicator when duration is knowable; switch indeterminate → determinate when you can. Keep
  progress honest and moving; a frozen bar looks like a hang.
- macOS has indeterminate **bar** and circular **spinner**. Use a spinner for background operations or
  tight spaces (inside a field, beside a button) and **don't label it**. Don't morph a spinner into a bar.
- Optional description must be specific ("Importing 12 of 40 photos"), not "Loading…".
- Keep the indicator in a consistent location. Offer **Cancel** (and Pause if cancel loses work); confirm if
  cancelling discards progress. Command-Period cancels an operation.
- APIs: `ProgressView`, `NSProgressIndicator`.

## Launching and state restoration
<!-- HIG: launching -->

- macOS has **no launch screen**. Show the first window fast: within a couple of seconds.
- **No splash screens on launch.** If branding is truly needed, put it at the start of onboarding (or right
  after launch if there's no onboarding), briefly.
- Restore prior state: open windows with the same frame, position, tabs, scroll position, selection.
  SwiftUI `@SceneStorage` and automatic window restoration; AppKit `NSWindow.isRestorable`,
  `encodeRestorableState(with:)`, `setFrameAutosaveName(_:)`.
- Request permissions at launch only if the app can't function without them.

## Onboarding
<!-- HIG: onboarding, offering-help (tips) -->

- Ideally none. If needed: short, interactive, optional. Prefer context-specific **tips** (TipKit
  `TipView`, `.popoverTip(_:)`) over an upfront tour.
- A tutorial must be skippable; once skipped, don't show it again on launch, but keep it reachable (Help menu
  or Settings). On Mac a "What's New"/welcome sheet over the main window is a common container.
- Teach your app, not macOS. Postpone non-essential setup; no license text; ask for ratings/purchases only
  after people have used the app.

## Multitasking on the Mac
<!-- HIG: multitasking -->

- Multiple apps and windows are the norm; expect to lose focus at any moment and always be able to restore context.
- Keep media playing when people switch to another window or app (unlike watch/iOS patterns); pause only
  things that demand active participation (games).
- Finish user-started tasks (exports, downloads) in the background; notify on completion only for important
  tasks people started and left, not routine work.
- Pause indefinitely for primary audio interruptions; duck or pause briefly for short ones, then resume.

## Notifications
<!-- HIG: notifications, managing-notifications -->

**Mac presentation.** A notification appears as a banner/alert at the top-right of the desktop and is kept
in Notification Center; an app-icon badge in the Dock is optional. People choose the style per app in
System Settings › Notifications *(macOS behavior)*: **Banners** disappear automatically; **Alerts** stay until
dismissed. Your app cannot choose the style: design content that works in both.

**When to notify**

- Only for timely, high-value information. Don't send several for the same thing.
- Don't notify for routine completions, things people can see in your open window, or errors while your app is
  frontmost (use an alert or inline UI).
- When your app is frontmost, its notifications aren't shown; integrate the update quietly (insert the row,
  bump a count). Override via `UNUserNotificationCenterDelegate.userNotificationCenter(_:willPresent:withCompletionHandler:)`
  only if it truly helps.
- No marketing without explicit opt-in, and provide an in-app setting to change it.
- Never put sensitive personal data in a notification.

**Interruption levels** (`UNNotificationInterruptionLevel`)

| Level | Use for | Breaks through Focus / scheduled summary |
|---|---|---|
| Passive | View-at-leisure info | No |
| Active (default) | Normal updates | No |
| Time Sensitive | Needs attention now or within an hour (security issue, delivery) | Yes |
| Critical | Health/safety emergencies; requires entitlement | Yes |

Never use Time Sensitive for marketing.

**Content**

- Title: short, Title Case, no ending punctuation; use it for useful context (subject, event). If you'd only
  write something generic, omit it and the system shows your app name.
- Body: complete sentences, sentence case, punctuation; don't truncate yourself. Hidden-previews placeholder:
  generic text like "New comment" (`hiddenPreviewsBodyPlaceholder`).
- Don't include your app name or icon (the system adds the icon). Optional short, distinctive sound
  (`UNNotificationSound`), never the only carrier of information.

**Actions** (`UNNotificationAction`, `UNNotificationCategory`)

- Up to **four** actions; short Title Case verb labels, no app name; add an SF Symbol icon per action.
- Offer time-saving actions (Reply, Snooze, Mark as Done); never an action that just opens the app (clicking
  the notification already does). Prefer nondestructive; mark destructive ones so the system styles them.

**Badges** (`NSApp.dockTile.badgeLabel`): only the count of unread notifications, not scores, dates, prices.
Keep it current; never the sole carrier of important info; don't fake badges in your own UI.

## Offering help
<!-- HIG: offering-help, the-menu-bar (Help menu), buttons (help buttons), keyboards -->

**Help menu**: last menu in the menu bar; **Command-?** opens it.

- Items: *AppName* Help (opens a **Help Book** in Help Viewer), then a separator, then a few extras (release
  notes, registration). Keep it short.
- Using the Help Book format makes macOS add a **search field** at the top of the Help menu that also finds
  menu commands. AppKit: `NSHelpManager`.

**Tooltips (help tags)**: shown on pointer hover; SwiftUI `.help("…")`, AppKit `toolTip`.

- Describe only the hovered control: what it does, starting with a verb ("Restore default settings"); don't
  repeat the control's name.
- **60–75 characters max**; fragments fine, omit articles; sentence case, no trailing period on fragments.
  Vary text by state if useful. Needing long text means the UI is too complex.
- Every icon-only toolbar button should have one *(convention)*.

**Help buttons** (round "?"; AppKit `NSButton` bezel `.helpButton`, SwiftUI `HelpLink`)

| Context | Placement |
|---|---|
| Dialog with OK/Cancel | Lower corner opposite the dismissal buttons, vertically aligned with them |
| Dialog without dismissal buttons | Lower-left or lower-right corner |
| Settings window or pane | Lower-left or lower-right corner |

- Max one per window; open the topic for the current context (else the help home). Inside content only:
  never in a toolbar or status bar; no introductory text next to it.

**Tips and in-app help**

- TipKit tips: popover tip (keeps flow), inline annotation tip (points at UI), inline hint tip (no specific UI).
- Only for features doable in ≤3 actions; 1–2 sentences, action-oriented, not promotional.
- Gate with eligibility rules; space tips out (e.g. one per 24 h); prefer filled symbol variants; don't repeat
  the icon the tip points at. Add a button to jump to related settings.
- Use Mac terms ("click", "choose", "menu"). Never "tap". Don't explain standard controls.

## Printing
<!-- HIG: printing, the-menu-bar -->

- Put **Print…** (Cmd-P) in the File menu; a toolbar Print button is optional, ideally only in the toolbar
  customization palette. Dim Print when there's nothing to print or no printers.
- Use the system Print panel for page range, copies, two-sided etc.; don't reimplement orientation or reverse order.
- App-specific options → a **custom category (pane) in the Print panel**, named after your app (Keynote: presenter
  notes, backgrounds, skipped slides). `NSPrintPanel.addAccessoryController(_:)`.
- Per-document page size/orientation/scaling → **Page Setup…** (Shift-Cmd-P, `NSPageLayout`). Global or
  frequently changed parameters (printer, copies) stay in the Print panel.
- Make option interdependencies obvious (disable incompatible choices); put advanced options behind a
  disclosure labeled "Advanced Options"; preview the effect (thumbnail).
- Remember print settings at least until the document closes; ideally store them with the document
  (`NSPrintInfo`, `NSPrintOperation`).

## Accounts and sign-in
<!-- HIG: managing-accounts, sign-in-with-apple, privacy -->

- Require an account only if core functionality needs it; otherwise let people use the app without one.
- Delay sign-in until it delivers value (let people browse first; in commerce, offer account creation after
  purchase). Explain benefits briefly on the sign-in view.
- Prefer **Sign in with Apple** and/or **passkeys**; if passwords remain, add two-factor authentication.
  Never invent custom auth schemes; store secrets in the Keychain, never plain-text files.
- Name the method on the button ("Sign In with Touch ID"), and reference only methods the Mac has
  (`LABiometryType`). Don't add an in-app toggle for biometrics. Don't say "passcode".
- After sign-in, welcome people and let them start; show the current method ("Using Sign in with Apple")
  in the account area (often a Settings pane).
- Account deletion: must be initiable in-app (or a clearly visible direct link), not just deactivation; same
  effort as on the web; allow scheduling plus immediate; report completion; explain that App Store
  subscriptions continue until cancelled. Revoke Sign in with Apple tokens on deletion.
- Don't assume who is signed in: fast user switching means multiple people may be active on one Mac.

**Sign in with Apple button** (`SignInWithAppleButton` / `ASAuthorizationAppleIDButton`)

- Titles: "Sign in with Apple", "Sign up with Apple", "Continue with Apple": use one consistently. Styles:
  white (dark backgrounds), white with outline or black (light backgrounds).
- At least as large as other sign-in buttons; no scrolling to reach it. Corner radius may match your buttons.
- Minimum **140×30 pt**, margin ≥ **1/10 of button height**. Custom buttons: title font ≈ 43% of button
  height; ≥8% of width as trailing margin; logo-only buttons are 1:1; use only Apple-provided logo artwork;
  black or white only.
- Don't ask for a password or a personal email when people chose a private relay address; mark extra data as
  required vs optional.

## Privacy and permissions
<!-- HIG: privacy, onboarding -->

- Request only what a feature needs, at the moment people use it; at launch only if the app can't work without it.
- Purpose strings (`NS…UsageDescription`): one short, active, specific sentence, sentence case, ending with a
  period ("The app records during the night to detect snoring sounds.").
- Optional pre-permission view: one button titled "Continue"/"Next" that leads to the system prompt: no
  Cancel/Close, never "Allow". No incentives or fake alerts before tracking prompts.
- Mac specifics: sign with **Developer ID** if distributing outside the Mac App Store; adopt the **App Sandbox**
  (required for the Mac App Store); process data on-device where possible.

## Sharing and collaboration
<!-- HIG: collaboration-and-sharing, activity-views -->

- macOS has **no activity view / share sheet**. Sharing happens through a **Share button in the toolbar**
  (opens the sharing popover/menu) and a **Share** item in context menus (and commonly the File menu
  *(convention)*). SwiftUI `ShareLink`; AppKit `NSSharingServicePicker`, `NSSharingServicePickerToolbarItem`.
- Use the standard Share symbol and only one entry point per surface; don't duplicate system services (e.g. a
  second Print): give app-specific variants distinct names ("Print Transaction").
- Your app can provide **share extensions** (appear in Share menus) and **action extensions** (appear on hover
  over embedded content, as toolbar buttons, or as Finder Quick Actions). Keep them to a few steps; no extra
  modal on top; prefer the system compose view; action extensions show your app name and a clear symbol.
  Long tasks continue in the main app; don't notify just for completion.
- Collaboration (macOS 13+ sharing popover): summarize permissions in short phrases ("Only invited people can
  edit"); keep custom options few and grouped; show the **Collaboration button** next to Share once sharing
  starts (`SWCollaborationView`); its popover has collaborators/contact buttons, your few custom items, and a
  manage button ("Manage Shared File" by default). Post collaboration events to Messages
  (`SWHighlightEvent`); custom backends need universal links.

## iCloud
<!-- HIG: icloud -->

- Work with iCloud automatically when it's on; if offering a choice, ask once: all data in iCloud or none.
  Don't make people pick per document. Store only user-created content, not caches or regenerable assets.
- If iCloud is unavailable, don't alert; unobtrusively note that changes won't sync yet.
- Sync app state and cross-device settings (`NSUbiquitousKeyValueStore`): only settings people want everywhere.
- Warn that deleting a document removes it from all devices. Resolve conflicts automatically when possible;
  otherwise offer an unobtrusive way to pick a version. Include iCloud content in search.

## Charts
<!-- HIG: charting-data -->

- Use a chart only to convey insight; plain data belongs in a sortable, searchable table.
- Prefer familiar types (bar, line); teach novel ones. Keep it simple; reveal detail progressively.
- Add a title/summary headline and annotations for key takeaways; size the chart to its role (small
  glanceable preview vs large explorable view).
- Be consistent across charts; for one dataset shown several ways keep type, colors, annotations the same.
- Accessibility labels for values and elements are mandatory; a summary doesn't replace them.
- API: Swift Charts `Chart`, `.accessibilityChartDescriptor(_:)`.

## Widgets on the Mac
<!-- HIG: widgets -->

- Mac widgets live on the **desktop** and in **Notification Center**. Sizes: system **small, medium, large,
  extra large** (no accessory/Lock Screen families on Mac; extra large portrait is visionOS-only).
- Rendering on Mac: **full-color** (desktop and Notification Center) and **vibrant** (desktop, when
  desktop widgets are de-emphasized); accented mode is not listed for Mac. In vibrant mode content is
  desaturated: use opaque grayscale, bright values for primary content, darker for secondary.
- One clear idea tied to the app's main purpose; dynamic, glanceable content; useful deep links (`widgetURL`,
  `Link`). Don't just replicate the app icon.
- Offer several sizes only when each adds information; don't stretch small content to fill large.
- Interactivity: buttons and toggles only (`Button(intent:)`, `Toggle(isOn:intent:)`); clicking elsewhere opens
  the app at the relevant place. Keep targets comfortable; avoid app-like layouts.
- Layout: standard margin **16 pt** (11 pt for tight groupings); Mac desktop uses smaller margins; let SwiftUI
  padding handle it. Match inner corners with `ContainerRelativeShape`.
- Text: system font, text styles, SF Symbols; nothing smaller than **11 pt**; never rasterize text.
- Color: support light and dark; don't encode meaning by color alone; use full-color images sparingly.
- Updates are budgeted, not real-time; let the system render dates/timers; show "updated at" when staleness
  matters; animate changes (≤ **2 s**).
- Gallery: realistic preview; placeholder shapes while loading; one description for all sizes starting with a
  verb ("See the current weather…"), no "This widget…". Optional brand-colored Add button.
- Mention when signing in unlocks more ("Sign in to view reservations"). Don't mimic a widget inside your app.
- APIs: WidgetKit `Widget`, `.supportedFamilies`, `AppIntentConfiguration`, `.containerBackground(for: .widget)`,
  `WidgetRenderingMode`.

## Control Center controls
<!-- HIG: controls, app-shortcuts -->

- Controls (WidgetKit `ControlWidget`, `ControlWidgetButton`, `ControlWidgetToggle`) are supported on macOS in
  **Control Center**; Lock Screen placement and the Action button don't exist on Mac.
- Anatomy: SF Symbol + title + optional value; small sizes show only the symbol: make it self-explanatory, and
  give toggles distinct on/off symbols (`door.garage.open` / `door.garage.closed`).
- Animate state changes with symbol effects; animate during long actions and stop on completion.
- Tint the on state with your brand color. Update state after interaction, completion, or push.
- Prompt for configuration when added (`promptsForUserConfiguration()`); give placeholders for variable titles.
- Require authentication for security-sensitive actions (`IntentAuthenticationPolicy`).
- **App Shortcuts are not supported on macOS**, but App Intents actions are: people combine them in the
  Shortcuts app on Mac. Expose your key actions as `AppIntent`s; consider app schemas for Apple Intelligence.
- Writing: "Shortcuts" and "App Shortcuts" are Title Case and plural; an individual "shortcut" is lowercase.

## Generative AI and machine learning
<!-- HIG: generative-ai, machine-learning -->

**Principles**

- Keep people in control: offer dismiss, **Undo**, **Retry**, **Edit/Adjust** next to generated content;
  acknowledge corrections visibly.
- Label where AI is used; never pass AI output off as human. State capabilities and limits up front; seed open
  prompts with example inputs.
- Provide a non-AI path when AI is complementary or unavailable (e.g. Foundation Models needs a compatible Mac
  with Apple Intelligence on; check `SystemLanguageModel.default.availability`).
- Prefer on-device models (private, fast, offline); if data goes to a server, say so and minimize it. Ask
  permission for personal data; state whether it's used for training.
- Don't request facts the model may hallucinate where errors cause harm; tell people output may be wrong.
- Confirm before irreversible or consequential actions; never automate destructive ones (deleting, purchasing).
- When blocked, explain and suggest a better request.

**Latency and results**

- Generation is slow: show a loading state or generate in the background; use specific progress text
  ("Summarizing key themes from your notes"), not "Processing…".
- Offer several distinct results when interpretation varies; list the most likely first.
- Voluntary, unobtrusive feedback (thumbs up/down) with an option for detail.

**ML patterns (condensed)**

- Explicit feedback: optional, consequence-describing labels ("Suggest less pop music"); act immediately, persist.
- Implicit feedback: protect privacy, combine signals, favor recent behavior, avoid filter bubbles, withhold
  sensitive suggestions on shared Macs. Calibration: only if essential, once, quick, cancellable, editable later.
- Corrections: familiar tools, instant effect, guided over freeform. Confidence: express as actionable language
  ("Good time to buy"); hide low-confidence proactive results. Attribution: factual ("Because you've read
  nonfiction"), never emotional, no jargon.

## Mac Catalyst
<!-- HIG: mac-catalyst -->

- Good candidates already support drag and drop, keyboard shortcuts/navigation, multitasking resizing, and
  multiple scenes (→ multiple Mac windows). Apps depending on gyroscope, rear camera, ARKit, HealthKit, or
  handwriting may not suit the Mac.
- Catalyst gives you menu bar, toolbars, window management, pointer/keyboard focus, file management, and a
  Mac look for split views, file browser, color picker, and context menus.

**Idiom choice**

| Setting | Effect | Use when |
|---|---|---|
| Scale Interface to Match iPad (default) | UI scaled to **77%** (17 pt body → 13 pt) | First port; layout stays as-is; slightly soft text/art |
| **Optimize Interface for Mac** (Mac idiom) | Renders at 100%, sharper text/art, more Mac-like controls, better performance | App feels at home and shows lots of text, detailed art, or animation, then audit every layout, adjust font sizes (use text styles, not fixed sizes), use a separate Mac asset catalog |

- Mac idiom: limit appearance customization to what macOS controls support.

**Making it Mac-like**

- Replace a tab bar with a sidebar split view (preferred) or a segmented control for flat hierarchies; list
  top-level sections in the **View** menu.
- Add Next/Previous buttons wherever iPad relies on swipes between pages.
- Expose every command in the menu bar (`UIMenuBuilder`, `UICommand`, `UIKeyCommand`); add context menus to
  every object.
- Move bottom/side-edge buttons into the window toolbar; prefer top-down flow; split single columns into
  multiple; use inspectors instead of popovers for detail editing.
- Provide a macOS-style app icon.
