# System integration: sharing, iCloud, App Intents and charts

Rules for sharing and collaboration, iCloud, exposing the app to Siri, Spotlight and Shortcuts through App Intents, and charts, on every Apple platform. Platform skills hold the concrete placements, extension types and availability.

## Contents
- [Sharing and collaboration](#sharing-and-collaboration)
- [iCloud](#icloud)
- [App Intents, App Shortcuts and Siri](#app-intents-app-shortcuts-and-siri)
- [Charts](#charts)

## Sharing and collaboration
<!-- HIG: collaboration-and-sharing, activity-views -->
- Put the Share button where it is easy to reach, such as a toolbar. iOS has a share sheet; macOS 13+ and iPadOS 16+ show a similar sharing popover with ways to choose a file-sharing method and set permissions. SwiftUI: `ShareLink`.
- Customize the sheet or popover to offer the types of sharing your app supports. With CloudKit, pass both the file and your collaboration object so "send a copy" appears automatically.
- Use the standard Share symbol and one entry point per surface. Don't duplicate system services (a second Print): give app-specific variants distinct names ("Print Transaction").
- Summarize permissions in short phrases ("Only invited people can edit", "Everyone can make changes"). Keep custom options few: who has access, edit versus read-only, whether collaborators can add people.
- Show the **Collaboration button** as soon as collaboration starts, next to Share (`SWCollaborationView`). Its popover has collaborators and contact buttons on top, your few custom items in the middle, and a manage button at the bottom ("Manage Shared File" by default; customizable). CloudKit sharing supplies the management view, otherwise build your own.
- Post collaboration events (changes, membership, mentions) to Messages with `SWHighlightEvent`; custom backends need universal links.
- Share and action extensions: keep them to a few steps, no extra modal on top, prefer the system compose view. Long tasks continue in the main app; don't notify just for completion.
- SharePlay covers real-time shared activities. watchOS uses `ShareLink`. visionOS streams a shared window in the Shared Space and pauses in a Full Space.
- Mac: no share sheet, toolbar and context-menu entry points and extension surfaces are in the macOS skill.

## iCloud
<!-- HIG: icloud -->
- Work with iCloud automatically when it's on; if offering a choice, ask once on first launch: all data in iCloud or none. Don't make people pick per document. Store only user-created content, not caches or regenerable assets. iCloud backups include every app's Documents folder, so be picky even without iCloud support.
- For very large documents, let people decide when updates download.
- If iCloud is unavailable (turned off, Airplane Mode), don't alert; unobtrusively note that changes won't reach other devices yet.
- Sync app state and cross-device settings (`NSUbiquitousKeyValueStore`): only settings people want everywhere. A reader app can store the last page so another device resumes there.
- Warn that deleting a document removes it from all devices, and ask to confirm.
- Resolve conflicts automatically when possible; otherwise offer an unobtrusive way to pick a version, early. Include iCloud content in search.
- Games: consider GameSave for progress.

## App Intents, App Shortcuts and Siri
<!-- HIG: app-shortcuts, siri -->
- The system knows nothing of your app's abilities until you declare them with **App Intents**: actions (intents) and content (entities) become available to Siri, Spotlight and the Shortcuts app, so people can also build their own shortcuts from your actions.
- Apps in common domains (email, music, photos) should adopt **app schemas** so Apple Intelligence and Siri reach their features contextually. Use App Shortcuts for unique features outside the schemas.
- Offer App Shortcuts for the app's most common, important tasks, ideally doable without leaving the current context. They are available as soon as install finishes, before first launch, and can also run from the Action button on supported devices.
- Allow one optional parameter at most ("Start [morning, daily, sleep] meditation"), with familiar values. Ask for missing information, defaulting to the likely option (last used, time of day). Keep phrases simple enough to say aloud.
- Make shortcuts discoverable with occasional in-app tips (`SiriTipUIView`).
- Give the system context: annotate on-screen content with app entities, donate relevant entities to the on-device Spotlight index (recent, favorite, wishlist items, not the whole catalog unless the category is mail or messaging), and donate performed actions as intents.
- Responses: clear, descriptive and short dialogue that works audibly and visually, device-independent, with no app name, ads or humor, and with the critical details in the spoken text for audio-only devices (AirPods, HomePod). Use snippets for static or confirming views and Live Activities for timers. Avoid pronouns people did not use ("Who should I send it to?"). Ask an open-ended question when the list of options is too long. Make errors specific ("Sorry, we're out of chicken noodle soup").
- Use familiar terms for actions and content (track, song or podcast); use built-in responses unless they fall short.
- Editorial: activation phrases are brief and must include the app name; "App Shortcuts" and "Shortcuts" are title case and plural, an individual "shortcut" is lowercase. Refer to Siri by name, never with a pronoun; never imitate Siri or use reserved phrases such as "Call 911" or "Hey Siri". Translate only "Hey" in "Hey Siri"; "Siri" is never translated.
- iOS/iPadOS: App Shortcuts show in Spotlight's Top Hit and Shortcuts areas, each with an SF Symbol or an item preview. Order them by importance; the system then promotes the most used.
- Mac: App Shortcuts are not supported on macOS, but App Intents actions are and appear in the Shortcuts app.

## Charts
<!-- HIG: charting-data -->
- Use a chart only to convey insight; plain data belongs in a sortable, searchable list or table.
- Prefer familiar types (bar, line); teach novel ones (for example by animating Activity rings one by one). Keep it simple; reveal detail progressively. Look at the data at several levels (totals, subsets, single points) to decide what to show.
- Add a title or summary headline and annotations for key takeaways; size the chart to its role (small glanceable preview versus large explorable view).
- Be consistent across charts; for one dataset shown several ways keep type, colors, annotations and layout the same.
- Accessibility labels for values and elements are mandatory, plus accessibility elements for interaction; a summary doesn't replace them.
- API: Swift Charts `Chart`, `.accessibilityChartDescriptor(_:)`.
