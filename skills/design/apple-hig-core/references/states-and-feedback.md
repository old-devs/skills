# States and feedback

Principles for feedback, loading and progress, onboarding, entering data and undo on every Apple platform. Platform skills add menu placements, shortcuts, thresholds and platform APIs.

## Contents
- [Feedback](#feedback)
- [Loading and progress](#loading-and-progress)
- [Onboarding](#onboarding)
- [Entering data](#entering-data)
- [Undo and redo](#undo-and-redo)

## Feedback
<!-- HIG: feedback, alerts -->
- Match delivery to importance: passive status in place; interruption only for critical, actionable issues.
- Put status next to what it describes, such as a count in a toolbar or a badge in a list row. Mail on iOS shows the last update and unread count in the mailbox toolbar for this reason.
- **Alerts sparingly**: only for critical, ideally actionable information; overuse trains people to dismiss them. Use an alert, not a notification, for errors in the foreground app.
- Warn before **unexpected, irreversible** data loss; don't warn when loss is the expected outcome (moving a file to the Trash).
- Confirm completion only for significant tasks (a payment); people assume success and need to hear about failure.
- When a command can't run, say why.
- Make feedback accessible: combine color with text, symbols, sound and haptics so it survives muted audio, VoiceOver, color blindness and looking away.
- watchOS: avoid indeterminate progress indicators; reassure people they'll be notified on completion.

## Loading and progress
<!-- HIG: loading, progress-indicators -->
- The best loading finishes before people notice it. Show something immediately: placeholders (SwiftUI `.redacted(reason: .placeholder)`) that fill in as data arrives; a blank screen reads as broken.
- Load in the background and keep the rest of the UI usable. Keep the main thread free (`async`/`await`, `Task`, background actors).
- Don't build eager stacks for long lists: use lazy containers (`List`, `LazyVStack`, `Table`).
- Long unavoidable waits: show useful content (tips, what's new) sized to the real wait. Estimate the wait as accurately as you can so placeholder content neither runs out nor repeats.
- Download large assets after install, during updates or at quiet times (Background Assets framework).
- **Determinate** indicator when duration is knowable; switch indeterminate to determinate when you can. Keep progress honest and moving; a frozen bar looks like a hang.
- Spinners for background operations and tight spaces, without a label. Don't morph a spinner into a bar.
- Optional description must be specific ("Importing 12 of 40 photos"), not "Loading…".
- Keep the indicator in a consistent location. Offer **Cancel** (and Pause if cancel loses work); confirm if cancelling discards progress.
- Games may use a custom loading view that fits their style.
- API: `ProgressView`.
- Mac: input response and spinner thresholds, `NSProgressIndicator` and the Command-Period shortcut are in the macOS skill.

## Onboarding
<!-- HIG: onboarding, offering-help -->
- Ideally none: people should grasp the app by using it. If needed, make it fast, interactive and optional, and let people try the action rather than read about it.
- Prefer context-specific **tips** (TipKit `TipView`, `.popoverTip(_:)`) over an upfront tour: one new action at a time, next to the UI it concerns.
- A tutorial must be skippable; once skipped, don't show it again on launch, but keep it reachable (help, account or settings area).
- Teach your app, not the system or the device. Postpone nonessential setup and give defaults that work. No license text (the App Store shows agreements). Ask for ratings or purchases only after people have used the app.
- If the app can't work without a permission, the onboarding flow may host the request and show its benefit; otherwise ask in context (see `privacy-and-permissions.md`).
- Onboarding starts after launch finishes; it is not part of launch. If a splash screen is truly needed, show it briefly, and don't make people wait for large downloads before they can begin.

## Entering data
<!-- HIG: entering-data -->
- Get data from the system or by permission (contacts, location) instead of asking. Label fields or use a prompt ("name@example.com"); prefill sensible defaults.
- Prefer choices (picker, menu, selection control) over typing; accept drag and drop and paste.
- **Validate dynamically, as soon as a value is entered**, so mistakes are fixed before a long form is finished. Best moment: when focus leaves a field, not on every keystroke (exception: new passwords and user names). Why: per-keystroke errors flash at people who are still typing. Use number formatters for numbers, currency and percentages (SwiftUI `TextField(value:format:)`).
- Make required data clear and disable Continue/OK until required fields are filled.
- Error text names the cause and the fix ("Password needs 8 or more characters"), shown next to the field. Why: an error far from its field makes people hunt for it.
- On submit, move focus to the first invalid field (SwiftUI `@FocusState`).
- Confirm before closing a sheet or window that holds unsaved input. Why: closing silently throws the work away.
- Support AutoFill with SwiftUI `.textContentType(_:)` (for example `.username`, `.password`, `.emailAddress`).
- Mark the minority: label the optional fields when most are required, or the required ones when most are optional, and do it consistently across the app.
- Sensitive input: `SecureField`, which hides characters. Never prefill a password field.
- Mac: expansion tooltips for clipped text and the AppKit equivalents are in the macOS skill (iOS and iPadOS apps running on a Mac can use them too).

## Undo and redo
<!-- HIG: undo-and-redo -->
- People try undo repeatedly until something changes, so help them predict the result: name the action in the label ("Undo Typing", "Redo Bold") (`UndoManager.setActionName(_:)`).
- Show the result: if the undone change is off-screen, scroll to it or highlight it so people don't repeat undo.
- Don't cap undo depth needlessly; people expect to undo back to the document's open or last save.
- Consider coalescing related micro-changes (slider drags on one property) into one undo step, and offering to revert all changes since open or save.
- Add dedicated Undo/Redo buttons only if truly needed, in a toolbar, with the standard symbols (see `sf-symbols.md`).
- SwiftUI: `@Environment(\.undoManager)`.
- iOS/iPadOS: don't redefine the standard gestures (shake on iPhone, three-finger swipe on iPad). The shake alert title is "Undo " or "Redo " plus a word or two you supply that names the operation ("Undo Name", "Redo Address Change"); keep it brief and exact.
- Mac: Edit menu placement, shortcuts and AppKit APIs are in the macOS skill.
