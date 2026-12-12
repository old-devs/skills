# Navigation, structure and presentation on iOS and iPadOS

Use this file to choose how an iPhone or iPad app is organized and how it presents content: tab bars, navigation stacks and bars, toolbars, sidebars and split views, sheets, popovers, alerts, action sheets, full-screen modes, page controls, search placement, iPad windows and multitasking, the iPadOS menu bar, and launch. SwiftUI APIs come first, UIKit second.

Read when: deciding an app's top-level navigation, adding a screen, presenting a task modally, confirming an action, placing search, adapting a layout to iPad widths or windows, or designing the launch experience.

## Contents

- [Quick decision table](#quick-decision-table)
- [iPhone and iPad context](#iphone-and-ipad-context)
- [Tab bars](#tab-bars)
- [Navigation stacks and navigation bars](#navigation-stacks-and-navigation-bars)
- [Toolbars](#toolbars)
- [Sidebars and split views on iPad](#sidebars-and-split-views-on-ipad)
- [Size classes and adaptive structure](#size-classes-and-adaptive-structure)
- [Modality rules](#modality-rules)
- [Sheets](#sheets)
- [Full-screen modal presentation](#full-screen-modal-presentation)
- [Popovers](#popovers)
- [Alerts](#alerts)
- [Action sheets and confirmation dialogs](#action-sheets-and-confirmation-dialogs)
- [Share sheet placement](#share-sheet-placement)
- [Scroll views and page controls](#scroll-views-and-page-controls)
- [Searching](#searching)
- [iPad windows and multitasking](#ipad-windows-and-multitasking)
- [The menu bar on iPad](#the-menu-bar-on-ipad)
- [Launching and state restoration](#launching-and-state-restoration)
- [Going full screen and hiding the status bar](#going-full-screen-and-hiding-the-status-bar)

## Quick decision table

| I need | Use | SwiftUI / UIKit |
|---|---|---|
| Top-level sections people switch between often (3–5) | Tab bar | `TabView` + `Tab` / `UITabBarController` |
| Drill down through a hierarchy (list → detail) | Navigation stack with a navigation bar and Back button | `NavigationStack` + `navigationDestination(for:destination:)` / `UINavigationController` |
| iPad app with many sections or a deep, content-rich hierarchy | Sidebar in a split view (2 or 3 columns) | `NavigationSplitView` / `UISplitViewController` (`.tripleColumn` for 3) |
| Tabs on iPhone that people can turn into a sidebar on iPad | Adaptive tab bar | `TabView` + `.tabViewStyle(.sidebarAdaptable)` / `UITabBarController.Mode.tabSidebar` |
| Sidebar only, never a tab bar | Split view, not a tab view | `NavigationSplitView` + `.listStyle(.sidebar)` |
| Actions on the current screen's content | Toolbar items (top bar or bottom toolbar), not tabs | `.toolbar { ToolbarItem(placement:) }` / `UIBarButtonItem`, `UIToolbar` |
| A short, scoped task tied to the current context | Sheet, with detents on iPhone | `.sheet` + `.presentationDetents([.medium, .large])` / `UISheetPresentationController` |
| Tools that edit the parent view while it stays usable | Nonmodal sheet | `.presentationBackgroundInteraction(.enabled(upThrough: .medium))` / `largestUndimmedDetentIdentifier` |
| Transient options anchored to a control on iPad | Popover (becomes a sheet in compact width) | `.popover(isPresented:attachmentAnchor:arrowEdge:content:)` / `UIPopoverPresentationController` |
| Choices about an action the person started (Delete Draft / Save Draft) | Action sheet | `.confirmationDialog(_:isPresented:titleVisibility:actions:message:)` / `UIAlertController(.actionSheet)` |
| Critical information or an irreversible, uncommon action that needs confirmation | Alert | `.alert(_:isPresented:actions:message:)` / `UIAlertController(.alert)` |
| Immersive media, camera, or a complex multistep editing task | Full-screen modal | `.fullScreenCover(isPresented:onDismiss:content:)` / `UIModalPresentationStyle.fullScreen` |
| Peer pages in a flat, ordered list (≤ about 10) | Paging view with a page control | `TabView` + `.tabViewStyle(.page)` / `UIPageControl` |
| App-wide search with suggestions and browsing | Search tab | `Tab(role: .search)` / `UISearchTab` |
| Search scoped to one list or screen | Search field in the toolbar, or inline above the list | `.searchable(text:placement:prompt:)` / `UISearchController` |
| Content in a second window on iPad | New window from a context menu or File menu command | `OpenWindowAction` / `UIWindowScene.ActivationInteraction` |
| Share content | Share button in a toolbar opening the share sheet | `ShareLink` / `UIActivityViewController` |

<!-- HIG: tab-bars, sidebars, split-views, sheets, popovers, action-sheets, alerts, modality, going-full-screen, page-controls, searching, search-fields, windows -->

## iPhone and iPad context

| Aspect | iPhone | iPad |
|---|---|---|
| Display and distance | Medium screen, held at 1–2 ft | Large screen, within about 3 ft, often on a stand |
| Input | Touch, virtual keyboard, voice | Touch plus hardware keyboard, trackpad or mouse, Apple Pencil, often combined |
| Reach | Middle and bottom of the screen are easiest; swipe back and row swipe actions matter | Controls easy to reach but out of the content's way |
| Sessions | Often a minute or two, sometimes an hour | Quick actions up to hours of productivity or media |
| Structure default | Tab bar at the bottom + navigation stacks | Tab bar near the top (convertible to a sidebar) or a split view |
| Modality | Sheets and full-screen covers are common | Minimize modal views and full-screen transitions; prefer popovers, inspectors, extra columns or windows |
| Multitasking | Picture in Picture only | Full screen or resizable windows, multiple windows per app, menu bar |

- Keep onscreen controls few and put secondary actions one step away (menus, More menu, context menus).
- Adapt to orientation, Dark Mode, Dynamic Type and, on iPad, window size, without losing functionality.

<!-- HIG: designing-for-ios, designing-for-ipados -->

## Tab bars

A tab bar moves between top-level sections and keeps each section's navigation state. It is for navigation only; actions on the current view go in a toolbar.

**iOS 26 appearance.** On iPhone the tab bar floats above content at the bottom on Liquid Glass, and content scrolls underneath. On iPad it sits near the top of the screen, sharing the horizontal space with the toolbar, either fixed (`.tabViewStyle(.tabBarOnly)`) or with a button that converts it into a sidebar (`.sidebarAdaptable`).

| Topic | Rule |
|---|---|
| Number of tabs | Use as few as the app's structure needs; fewer tabs are easier to navigate. Aim for 3–5 on iPhone. When tabs don't fit, the trailing tab becomes a More tab with a list of the rest; avoid this, because hidden tabs are hard to find. For customizable iPad tab bars, keep the default set to five or fewer so compact and regular widths stay continuous. |
| Labels | Always label tabs, one word where possible. Labels sit under icons in compact width and beside them in regular width. |
| Icons | Prefer SF Symbols, filled variants; they adapt between compact and regular bars automatically (see apple-hig-core for symbols). |
| Availability | Never disable or hide a tab when its content is unavailable; show the section with an explanation (empty state) instead. |
| Badges | Red badge with a number or `!` only for critical, new information in that section. SwiftUI `.badge(_:)`, UIKit `UITabBarItem.badgeValue`. |
| Visibility | Keep the tab bar visible as people navigate inside a tab, including pushed detail screens. Only a modal view may cover it. Don't call `.toolbar(.hidden, for: .tabBar)` on pushed screens. |
| Color | If content is colorful, keep tab items monochrome or pick an accent clearly distinct from the content. |
| Search tab | A dedicated search tab sits at the trailing end, visually separated: `Tab(role: .search)` / `UISearchTab`. See [Searching](#searching). |
| Minimize on scroll | Optional on iPhone: the bar shrinks to the current tab while scrolling down and restores on tap or scroll to top. `.tabBarMinimizeBehavior(.onScrollDown)` / `UITabBarController.MinimizeBehavior`. |
| Bottom accessory | A persistent accessory (like the Music MiniPlayer) above the bar, moving inline with the minimized bar: `.tabViewBottomAccessory(content:)` / `UITabBarController.bottomAccessory`. |
| Customization (iPad) | In apps with many sections, let people add or remove tabs (Music lets people pin a playlist): `TabViewCustomization` with `.tabViewCustomization(_:)`, `TabSection` for sidebar groups / `UITab.Placement`. |
| iPad menu bar | Consider listing each tab in the View menu with a keyboard shortcut. |

Avoid: a tab that performs an action (compose, add, scan) instead of showing a section; a hamburger or side drawer in place of a tab bar on iPhone; hiding the tab bar on push; tab-dependent disabled states; more than five tabs on iPhone.

<!-- HIG: tab-bars, tab-views, sidebars, the-menu-bar -->

## Navigation stacks and navigation bars

A navigation bar is the top toolbar of a navigation stack: title, Back button on the leading edge, actions and search on the trailing edge.

**Titles.**
- Give every screen a useful title that tells people where they are; keep it under 15 characters so controls fit. Leave it empty only when content makes it obvious (Notes leaves a single note untitled).
- Never use the app name as a title.
- Use a large title on top-level screens (Mail's Inbox). It collapses to the standard inline title while scrolling and returns at the top. SwiftUI `.navigationBarTitleDisplayMode(.large)` or `.inline`; UIKit `prefersLargeTitles` on the bar and `largeTitleDisplayMode` per item. Use inline titles on detail screens and in sheets.
- `navigationSubtitle(_:)` / `UINavigationItem.subtitle` (iOS 26) can add a short secondary line.

**Back button.**
- Use the system Back button: the standard chevron symbol in its circular glass button. Don't add a "Back" text label, and don't build a capsule with the symbol plus "Back".
- Keep the edge swipe back working. People rely on it, especially one-handed. The Back button stays the primary path; the swipe is the shortcut, so provide both.
- Don't replace the Back button with `.navigationBarBackButtonHidden(true)` plus a custom "< Back" button: hiding the system button also disables the interactive swipe back. If you must intercept back navigation (unsaved edits), present the edit screen as a sheet instead, or confirm on save. UIKit: leave `interactivePopGestureRecognizer` enabled; tune the label with `backButtonDisplayMode` only.
- In right-to-left languages the Back chevron points right; system components flip it automatically.

**Trailing items.**
- Place the screen's main actions (Add, Share, Edit, More) at the trailing edge, with symbols; use text only for actions symbols don't express well (Edit).
- One primary action at most, at the trailing end, styled prominent: SwiftUI `ToolbarItem(placement: .confirmationAction)` or `.buttonStyle(.glassProminent)`; UIKit `UIBarButtonItem.Style.prominent`.
- Put overflow actions in a More menu (`ellipsis` symbol) rather than crowding the bar.

**Structure.**
- Use one `NavigationStack` per tab, never one stack wrapping the `TabView`, so each tab keeps its own path.
- Keep hierarchies shallow and predictable; a person should always be able to answer "where am I, how do I go back".

<!-- HIG: toolbars, gestures, designing-for-ios, right-to-left -->

## Toolbars

Toolbars hold the view title, navigation controls, search, and actions (buttons and menus). On iPhone they appear at the top (navigation bar) and optionally at the bottom; on iPad at the top, next to the tab bar when there is one.

**Grouping (Liquid Glass).** Items sit in glass groups. The system groups adjacent symbol buttons; separate groups with `ToolbarSpacer` (SwiftUI) or `UIBarButtonItem.fixedSpace(_:)` (UIKit). Opt an item out of the shared glass with `.sharedBackgroundVisibility(.hidden)`.

| Area | Contents |
|---|---|
| Leading edge | Back, sidebar toggle, then the title; optionally a document menu (Duplicate, Rename, Move, Export). Not customizable, always present. |
| Center (iPad) | Frequent controls; the title if not leading. Customizable on iPad and collapses into the system overflow menu as the window narrows. |
| Trailing edge | Important always-visible items, inspector toggles, search, the More menu, and the primary action (Done). Visible at all widths. |

- Group by function and frequency; give navigation and critical actions (Done, Close, Save) their own distinct groups. Aim for at most three groups.
- Keep a text-labeled button in its own group, separated from symbol buttons, so a label and a neighbouring symbol don't read as one control and adjacent text buttons don't run together.
- Prefer system symbols without borders (no circled variants); the glass group is the container and the system draws pressed states.
- Prefer standard components; a custom control needs a corner radius concentric with the bar.
- Don't add custom bar backgrounds or tints; let content show through and use a scroll edge effect if separation is needed (see [Scroll views](#scroll-views-and-page-controls)).
- iPhone: space is tight. Keep only essential items in the bar and put the rest in a More menu. A bottom toolbar (`ToolbarItem(placement: .bottomBar)` / `UIToolbar`) suits screens whose main actions benefit from thumb reach (Mail, Notes).
- iPad: the system adds an overflow menu automatically when items don't fit; don't add one yourself and don't design a default layout that already overflows. Consider letting people customize the toolbar in apps used for long sessions (`toolbar(id:content:)`, `UINavigationItem.customizationIdentifier`).
- iPad windowed: window controls appear at the toolbar's leading edge; move leading buttons inward so they aren't covered.
- Keep groupings and placement consistent between your iPhone, iPad and Mac versions.
- You may hide toolbars contextually for distraction-free reading or media, as long as a tap or swipe reliably brings them back.

<!-- HIG: toolbars, windows -->

## Sidebars and split views on iPad

A sidebar lists top-level areas or collections (folders, playlists) on the leading side. It needs a lot of space, so prefer a tab bar first and offer the sidebar through `.sidebarAdaptable`; use a pure sidebar (`NavigationSplitView`) when the app has more areas than a tab bar can hold or a deep library structure (Mail, Files, Notes).

**Sidebars.**
- Show at most two levels of hierarchy; group the second level under short, descriptive section titles, with disclosure controls when there are many items. Deeper data goes into a middle content column, not the sidebar.
- Use SF Symbols for items; icons use the app accent color by default. Use a fixed color only sparingly and for meaning (Mail's yellow VIP star).
- Let people customize sidebar contents and order when practical.
- Let people hide the sidebar with the system edge swipe and toggle button; don't hide it by default.
- Let visually rich content extend under the floating glass sidebar: horizontal scrolling or `backgroundExtensionEffect()` / `UIBackgroundExtensionView`.
- Outside SwiftUI, get the correct look with `UICollectionLayoutListConfiguration.Appearance.sidebar`; in SwiftUI `.listStyle(.sidebar)`.
- With `.sidebarAdaptable` you choose whether the app opens showing the tab bar or the sidebar; both include the button to switch, and the control adapts to rotation and window width.

**Split views.**

| Layout | Use | API |
|---|---|---|
| Two columns | Sidebar or list + detail (Mail-like with folders in a list) | `NavigationSplitView { sidebar } detail: { }` / `UISplitViewController(style: .doubleColumn)` |
| Three columns | Sidebar + content list + detail (Mail, Keynote) | `NavigationSplitView { } content: { } detail: { }` / `.tripleColumn` |
| Inspector | Supplementary details on the trailing side | `.inspector(isPresented:content:)` |

- Persistently highlight the selection in every column that leads to the detail view.
- Support drag and drop between columns where moving items makes sense.
- Use split views in regular width only. In compact width (iPhone portrait, narrow iPad windows) the split view collapses into a single navigation stack; make sure every column is reachable in a logical order. SwiftUI collapses automatically (control the starting column with `preferredCompactColumn`); UIKit provides `UISplitViewController.Column.compact` for a dedicated compact view controller.
- Design for narrow, intermediate and wide iPad window widths; columns can be hidden with `NavigationSplitViewVisibility` and sized with `navigationSplitViewColumnWidth(min:ideal:max:)`.
- Give each column its own scroll edge effect of consistent height.

<!-- HIG: sidebars, split-views, tab-bars, scroll-views -->

## Size classes and adaptive structure

- Size classes (compact or regular, horizontal and vertical) describe the space available. Base layout on them (`@Environment(\.horizontalSizeClass)`, UIKit trait collection via `UITraitChangeObservable`), never on device model or orientation.
- iOS and iPadOS apps can run in any combination: full screen, resizable iPad windows, Slide Over, iPhone Mirroring on Mac, or an iPad app resized on Mac. Test the smallest and largest layouts first.
- Keep functionality identical across size classes; only the amount shown changes. Typical adaptations: tab bar ↔ sidebar, split view ↔ stack, popover ↔ sheet, overflow menu ↔ visible toolbar items.
- The idiom never changes when resizing: an iPad window shrunk to iPhone width still behaves like an iPad app.
- Respect safe areas and layout margins (status bar, Dynamic Island, home indicator, bars); let backgrounds extend under bars and sidebars, never controls or text. Numbers and margins: `references/foundations.md`.

<!-- HIG: layout, multitasking -->

## Modality rules

- Present modally only when it clearly helps: to deliver critical information, confirm or adjust the last action, focus on a narrow task, or immerse in content. Everything else is navigation.
- Keep modal tasks short and simple. Don't build an app within the app: if a modal must have subviews, give it a single linear path, and don't add buttons that look like the dismiss button.
- Name the task with a title, so people who come back later know where they are.
- Always provide an obvious dismissal: a button in the top toolbar, plus swipe down for sheets.
- Before closing a view that would lose user-generated content, by button or gesture, explain and offer a way out: on iOS an action sheet with Save, Discard (destructive) and Cancel.
- Show one modal at a time. Close a sheet before presenting another; only an alert may appear on top of other modals, and never two alerts at once.
- iPad: prefer nonmodal options (popover, inspector, extra column, new window) where the large screen allows.

<!-- HIG: modality, sheets, designing-for-ipados -->

## Sheets

A sheet handles a scoped task closely related to the current context (attach a file, edit details, choose options). On iOS and iPadOS a sheet may be modal or nonmodal.

**Buttons.**

| Button | Placement | Meaning |
|---|---|---|
| Cancel / Close | Leading edge of the sheet's top toolbar | Dismiss without saving. SwiftUI `ToolbarItem(placement: .cancellationAction)` or `Button(role: .cancel)` / `.close` (iOS 26 shows the close symbol) |
| Done | Trailing edge, prominent | Finish the task or save. `.confirmationAction` or `Button(role: .confirm)` |
| Back | Leading edge, in later steps of a multistep sheet | Previous step; never dismisses |

- Never offer Done alone: pair it with Cancel (single step or first step) or Back (later steps). Never show Cancel, Back and Done together.
- Multistep sheet: first step Cancel + Done (Done disabled until valid); later steps Back + Done; final step Back + enabled Done.

**Detents and resizing (iPhone first).**
- Detents are resting heights: large (full height) is always supported; medium is about half. Custom detents are allowed. Medium only prevents full expansion. SwiftUI `.presentationDetents([.medium, .large])`, `.fraction(_:)`, `.height(_:)`; UIKit `UISheetPresentationController.detents`.
- Support the medium detent for progressive disclosure (share sheet shows top items at medium). Skip it when content needs full height (Mail and Messages compose).
- Show a grabber on every resizable sheet; it also lets VoiceOver users resize. `.presentationDragIndicator(.visible)` / `prefersGrabberVisible`.
- Nonmodal sheet (Notes formatting): let the parent stay interactive up to a detent with `.presentationBackgroundInteraction(.enabled(upThrough: .medium))` / `largestUndimmedDetentIdentifier`.

**Dismissal.**
- Support swipe down to dismiss. If there are unsaved changes, block the silent dismissal and confirm with an action sheet: SwiftUI `.interactiveDismissDisabled(hasChanges)` plus a confirmation dialog; UIKit `isModalInPresentation` and `presentationControllerDidAttemptToDismiss(_:)`.
- Close the first sheet before showing a second; re-present the first afterwards if needed.

**iPad.** Prefer the form or page sheet styles: centered, default size, dimmed background. `.presentationSizing(.form)` or `.page`; UIKit `.formSheet` / `.pageSheet`. Consider a popover or inspector instead when the task relates to one control or selection.

Avoid: long or complex flows in a sheet (use a full-screen modal or, on iPad, a window), stacked sheets, Done-only sheets, sheets that can't be swiped away without a reason.

<!-- HIG: sheets, modality -->

## Full-screen modal presentation

- Use a full-screen modal for in-depth content or complex tasks that benefit from no distractions: video, photos, camera, document markup, photo editing, multistep creation. SwiftUI `.fullScreenCover(isPresented:onDismiss:content:)`; UIKit `UIModalPresentationStyle.fullScreen`.
- A full-screen cover has no swipe-to-dismiss, so always give it a visible Close or Done button in the top toolbar.
- Don't use it for short tasks a sheet handles; on iPad avoid it unless the content is truly immersive.

<!-- HIG: modality, sheets -->

## Popovers

A popover is a transient view anchored to the control or area that revealed it, for a small amount of information or a few related tasks (an event's date, a filter, a formatting palette).

- iPad and regular width only. In compact width present the same content as a sheet. SwiftUI adapts `.popover` to a sheet automatically on iPhone; force the popover with `.presentationCompactAdaptation(.popover)` only for tiny content. UIKit `UIPopoverPresentationController` (set `sourceItem` or `sourceView`).
- Point the arrow directly at its source; don't cover the source or content people need while using the popover.
- It closes on a tap outside or when people pick an item. Keep it open while multiple selections are possible. Add Cancel/Done only when it clarifies saving versus discarding.
- Always save work when a nonmodal popover closes automatically; discard only on an explicit Cancel.
- One popover at a time; no popover from a popover; nothing on top of a popover except an alert. Let a single tap close one popover and open another (several bar buttons each with a popover).
- Size it to its content; animate size changes so it doesn't look replaced.
- Never use a popover for a warning; use an alert. In help text, name the task, not "the popover".

<!-- HIG: popovers -->

## Alerts

An alert interrupts with critical information people need right away: a problem, a warning before destroying data, confirmation of an important action they started.

**When.**
- Use sparingly; every alert must carry essential information and useful actions.
- Not for information alone: show it in context (Mail's status indicator).
- Not for common, undoable actions, even destructive ones (deleting an email). Do alert before an uncommon destructive action that can't be undone.
- Never alert at launch. Show cached or placeholder content with an unobtrusive status label instead (no network).
- To offer choices about an action the person deliberately started, use an action sheet, not an alert.

**Content.**
- Title: specific description of what happened, where and why, at most two lines. Not "Error" or an error code. Complete sentence: sentence case with ending punctuation; fragment: title case, no punctuation.
- Message only if it adds value; short complete sentences. Don't explain the buttons. Keep text short so the alert doesn't scroll at large text sizes.
- A text field only when input is needed to resolve the situation (a password, with a secure field).

**Buttons (up to three).**
- One or two words naming the result: Delete, Erase, Reply, View All. Title case, no punctuation. "OK" only in purely informational alerts; never Yes/No. A cancel button is always titled "Cancel".
- Order: the most likely button on the trailing side of a row or at the top of a stack; the default button always there; Cancel on the leading side of a row or at the bottom of a stack. SwiftUI places buttons by `role`; UIKit uses `preferredAction` for the default.
- Destructive style (`ButtonRole.destructive` / `UIAlertAction.Style.destructive`) only when the button destroys something the person didn't deliberately choose. If they chose Empty Trash, the confirming button isn't styled destructive.
- Any destructive alert includes Cancel. Never make Cancel the default. To force reading, make no button default. A single-button alert that is also the default uses "Done", not "Cancel".
- People can also dismiss with Escape or Command-Period on a hardware keyboard, or by going to the Home Screen.

<!-- HIG: alerts, modality -->

## Action sheets and confirmation dialogs

An action sheet offers choices related to an action the person initiated (canceling a Mail draft: Delete Draft, Save Draft, Cancel). SwiftUI `.confirmationDialog(...)` (adds Cancel automatically); UIKit `UIAlertController` with `.actionSheet`.

- Use it instead of an alert for choices about an intentional action, and instead of a menu when the choices appear as a consequence of an action rather than on request.
- Use sparingly; keep the title to one line and add a message only when needed.
- Destructive choices use the destructive style and sit at the top, where they are most noticeable.
- Include Cancel at the bottom whenever the action could destroy data.
- Few buttons; never let it scroll (scrolling risks accidental taps).
- On iPad a confirmation dialog appears as a popover anchored to its source control; give it a source (SwiftUI attaches it to the view with the modifier; UIKit needs `popoverPresentationController.sourceItem`).

<!-- HIG: action-sheets, alerts -->

## Share sheet placement

- Put the Share button where people expect it: a toolbar, usually trailing. Use the standard Share symbol and nothing else to open the share sheet. SwiftUI `ShareLink`; UIKit `UIActivityViewController`.
- The share sheet appears as a sheet on iPhone and a popover on iPad (anchor it to the button). Once collaboration starts, show the Collaboration button next to Share.
- Activity content, custom actions and collaboration setup: see apple-hig-core.

<!-- HIG: collaboration-and-sharing, activity-views -->

## Scroll views and page controls

**Scroll views.**
- Keep standard scrolling physics, elastic bounce and indicators; custom scrolling must match.
- Hint that more content exists (a partially visible item at the edge).
- Never nest scroll views with the same axis; a horizontal carousel inside a vertical list is fine.
- Paging when content comes in fixed units: `.scrollTargetBehavior(.paging)` (`PagingScrollTargetBehavior`) / `isPagingEnabled`.
- Auto-scroll only as much as needed to reveal a hidden selection, search match or insertion point.
- Set sensible minimum and maximum zoom scales.
- Scroll edge effects separate floating bars from content scrolling under them. Use the default automatic style, only behind floating elements, one per view (one per split view column, equal height). `.scrollEdgeEffectStyle(_:for:)` / `UIScrollEdgeEffect`. Don't put an opaque color behind bars.

**Page controls.**
- For an ordered, flat set of peer pages (Weather locations, onboarding). Not for hierarchy; use a sidebar or split view there.
- Center it near the bottom. More than about 10 dots are hard to count; use a grid instead.
- When a scroll view pages and shows a page control, hide the scroll indicator on that axis.
- Interaction: tap either side of the current dot for next or previous; scrub (touch and drag) to move quickly; on iPad the pointer can target a dot. Animate transitions on tap only, not while scrubbing.
- Background style: automatic (shown while interacting; default when the control isn't primary navigation), prominent (always; only when it is the primary navigation), minimal (never; then don't support scrubbing). `UIPageControl.backgroundStyle`; SwiftUI `.indexViewStyle(.page(backgroundDisplayMode:))`.
- Custom indicator images: simple symbols, at most two kinds (a default plus one special page, like `location.fill`), never custom colors.
- SwiftUI: `TabView` + `.tabViewStyle(.page)`; UIKit `UIPageControl` (`preferredIndicatorImage`, `setIndicatorImage(_:forPage:)`).

<!-- HIG: scroll-views, page-controls -->

## Searching

- If search matters, give it a primary position. Aim for one search location that finds everything; add local search (filters within a view, like Music's library) only for distinct sections.
- Show the scope: descriptive placeholder (`prompt`), scope bar, or title (Mail names the mailbox searched).
- Start searching as people type; show recent searches before typing and suggestions while typing (`.searchSuggestions(_:)`). Let people clear search history, and consider privacy before showing it.
- Put the most relevant results first; group results into categories when helpful.
- Scope bar: clearly defined categories, defaulting to the broadest (`.searchScopes(_:scopes:)` / `UISearchBar.scopeButtonTitles`).
- Tokens: common terms or filters as editable chips, paired with suggestions so people discover them (`.searchable(text:tokens:placement:prompt:token:)` / `UISearchTextField.tokens`).
- Make content findable in Spotlight with Core Spotlight indexing (see apple-hig-core).

**iPhone placement.**

| Placement | When | API |
|---|---|---|
| Search tab, standard style | Discovery-rich apps: landing page with suggestions and categories before typing (TV, Photos) | `Tab(role: .search)`, field at top of the landing page |
| Search tab, button appearance | Quick lookups: tapping focuses the field and shows the keyboard, then returns to the previous tab | `Tab(role: .search)` + `.tabViewSearchActivation(_:)` (verify the value names) |
| Bottom toolbar | Search is a priority and there's room (Settings alone, Mail and Notes with other controls); expands into a field above the keyboard | `.searchable(placement: .toolbar)`, `.searchToolbarBehavior(_:)`; UIKit `searchBarPlacementAllowsToolbarIntegration` |
| Top toolbar (nav bar) button | No bottom toolbar, or bottom content must stay visible (Wallet's passes) | `.searchable` on a stack; UIKit `navigationItem.searchController` |
| Inline field | Filtering one list, or when the field's location defines its scope; place above the list and consider pinning to the top bar on scroll | `.searchable(placement: .navigationBarDrawer)` |

**iPad placement.**
- Trailing side of the toolbar for search across split view columns or results in the detail view (Mail, Notes, Freeform).
- Top of the sidebar when it filters the sidebar itself (Settings): `.searchable(placement: .sidebar)`.
- A search item in the sidebar or tab bar for a dedicated discovery area (Music, TV).
- In a dedicated search area, focus the field on arrival, except when only the virtual keyboard is available (it would cover the view).
- When the window becomes compact, keep search where it is useful (Mail and Notes move it above the content list column).
- Keep iPad and Mac search experiences consistent.

<!-- HIG: searching, search-fields, tab-bars -->

## iPad windows and multitasking

**Every app must multitask well.** People switch apps constantly and may think the app is broken if it doesn't. Apps never learn which configuration people choose, so adapt purely to size.

- Pause games and media when people switch away; resume as if they never left.
- Audio interruptions: pause indefinitely for primary audio (calls, music started by Siri); duck or pause briefly for short interruptions (navigation prompts) and restore afterwards.
- Finish user-started work (downloads, exports) in the background. Notify on completion only for important or time-sensitive tasks.
- Be ready to save and restore context at any moment.

**iPadOS 26 windowing.** People choose in Multitasking & Gestures settings:

| Mode | Behavior | Design impact |
|---|---|---|
| Full screen | Each window fills the screen; switch windows and apps in the app switcher | Classic full-width layout; menu bar holds window controls when revealed |
| Windowed | Freely resizable, overlapping windows like macOS; system tiling, full screen, minimize and close controls; frontmost window has colored controls and a shadow; size and position are remembered | Support every width from compact to full; keep leading toolbar items clear of the window controls |
| Picture in Picture | Video and FaceTime float above any app in either mode | Support PiP for video playback |

The HIG pages for iPadOS 26 describe full screen and windowed modes rather than Split View or Stage Manager by name; Slide Over still appears as a size-class context. Treat all of them as "a window of arbitrary size".

**Windows in your app.**
- Primary windows hold the main navigation; auxiliary windows hold one task (Mail's compose window) with a close button and no navigation elsewhere.
- Support multiple windows, but don't open new ones by default unless it helps (Compose). Offer "Open in New Window" in a context menu or the File menu (`OpenWindowAction`, `openWindow(id:)`; UIKit scene activation requests).
- Consider a pinch gesture to open an item in a new window (Notes): `UIWindowScene.ActivationInteraction`, or `collectionView(_:sceneActivationConfigurationForItemAt:point:)` for collection items.
- To show a single file, `QLPreviewSceneActivationConfiguration` presents it without your own window, but the app must still support multiple windows.
- Use the system window frame and controls; no custom window chrome. Say "window" in UI text, never "scene".
- Give each window a title that distinguishes it from others (first line of a note, document name).

<!-- HIG: multitasking, windows, layout -->

## The menu bar on iPad

On iPadOS 26 a menu bar appears when people move the pointer to the top edge or swipe down from it; it uses the status bar's space, is centered, and shows window controls when the app is full screen.

- Adopt the Mac order: *AppName*, File, Edit, Format, View, app-specific menus, Window, Help. Remove File if the app handles no files and Format if it has no formatted text. iPad has no Apple menu and no menu bar extras; the app menu lacks About, Services and hide items.
- Keep the same items visible at all times; disable unavailable items instead of hiding them.
- Support the standard keyboard shortcuts of the standard items (Copy, Paste, Undo, Find, New, Close); add custom shortcuts only when needed (see `references/input-and-system.md`).
- Use one-word menu titles; use the system's standard icons for common actions.
- Reserve *AppName* > Settings for opening the app's page in the iPadOS Settings app (the HIG's wording). If the app has its own in-app preferences, link them with a separate menu item right below it in the same group. The HIG also says people commonly press Command-Comma to open an app's settings; it does not say which of the two items carries that shortcut, so put ⌘, on the in-app preferences item when you have one.
- Put app-specific commands in custom menus between View and Window, ordered general to specific and mirroring the app's hierarchy.
- With tab navigation, list each tab in the View menu with a shortcut. Show/Hide Sidebar belongs in View.
- Rows are taller than on Mac, so group related items into submenus more readily.
- The menu bar is often hidden, and modifier-key (dynamic) items need a hardware keyboard, so every function must also be reachable in the UI. Don't use the menu bar as a dumping ground.
- SwiftUI `.commands { CommandMenu(_:) / CommandGroup(...) }` and `.keyboardShortcut(_:modifiers:)`; UIKit `UIMenuBuilder` and `UIKeyCommand`.

<!-- HIG: the-menu-bar -->

## Launching and state restoration

- Launch instantly; people won't wait more than a couple of seconds.
- Provide a launch screen (required on iOS and iPadOS) that is nearly identical to the first screen, so the switch is invisible. If the app first shows a solid color, the launch screen is just that color. Match the current orientation and light or dark appearance.
- No text on the launch screen (it is never localized), no logos or branding unless they are a fixed part of the first screen, no splash screen look. A launch screen is not onboarding or advertising.
- If branding is required, show a splash at the start of onboarding, or right after launch if there is no onboarding.
- Launch in the device's current orientation when both are supported. A landscape-only app must work with the device rotated left or right.
- Restore the previous state: tab, navigation path, scroll position, drafts, and on iPad each window's state. SwiftUI `@SceneStorage` and `Codable` navigation paths; UIKit `stateRestorationActivity(for:)` with `NSUserActivity`.
- No alerts at launch; see [Alerts](#alerts). Configure the launch screen in Info.plist (`UILaunchScreen`) or a storyboard.

<!-- HIG: launching, alerts -->

## Going full screen and hiding the status bar

- Offer a full-screen, distraction-free mode for games, media and in-depth tasks. Keep essential controls available or easy to reveal (playback controls) so people never need to leave the mode to finish the task.
- Hide bars and navigation temporarily when content is the focus (full-screen photos, reading), and restore them with a familiar gesture: tap, swipe down. Keep controls needed for navigation visible.
- Let people decide when to leave full screen; don't exit automatically when a video ends or a level finishes.
- After people switch away and return, resume where they left off; pause games and slideshows automatically.
- Adjust layout proportions for the extra space without changing which items appear; avoid jarring transitions.
- Home indicator: it auto-hides shortly after your full-screen app comes forward and returns when people touch the bottom; keep the default single swipe to exit. Only if that causes accidental exits (games), defer the system gesture so two swipes are needed: SwiftUI `.defersSystemGestures(on: .bottom)` (iOS 16), UIKit `preferredScreenEdgesDeferringSystemGestures`. `persistentSystemOverlays(.hidden)` / `prefersHomeIndicatorAutoHidden` hide the indicator.
- iPad: let people reveal the Dock in full-screen apps, except in games.
- Status bar: never let content behind it look interactive; keep it legible with the scroll edge effect. Hide it only temporarily for full-screen media (Photos), restore it with a simple tap, and never hide it permanently, because people need the time and connectivity. SwiftUI `.statusBarHidden(_:)`; UIKit `prefersStatusBarHidden`, `preferredStatusBarStyle`.

<!-- HIG: going-full-screen, status-bars, gestures -->
