# iOS and iPadOS review checklist

The pass-by-pass checklist ui-review runs on an iPhone or iPad UI. Each item is a yes/no question; a "no" is a candidate finding, confirmed against the evidence before it is reported. Severity comes from ui-review's rubric (S1 blocker, S2 major, S3 minor), with the iOS examples in `review-notes.md`: an accessibility "no" is S1 when it blocks a core feature for VoiceOver, Switch Control or Dynamic Type users, and S2 otherwise. The sections follow the review passes in order (structure, commands and actions, controls, presentation, visuals, states, accessibility, platform specifics). Items are one per line, so `rg -n '<topic>'` finds them.

## Contents
- [Structure and navigation](#structure-and-navigation)
- [Actions and gestures](#actions-and-gestures)
- [Controls](#controls)
- [Presentation and modality](#presentation-and-modality)
- [Layout and visuals](#layout-and-visuals)
- [States, feedback and permissions](#states-feedback-and-permissions)
- [Accessibility](#accessibility)
- [iPad](#ipad)
- [System features](#system-features)
- [Cross-platform stacks](#cross-platform-stacks)

## Structure and navigation
- [ ] The archetype fits the app: tab-based, hierarchical, document-based, single-screen utility or immersive.
- [ ] Top-level destinations are in a tab bar (or a sidebar on iPad), not in a hamburger drawer or a home screen of tiles.
- [ ] Tabs are destinations, never actions; none are hidden or disabled when their content is empty (explain the empty state instead).
- [ ] The tab bar stays visible when people move between sections, and the number of tabs avoids the More overflow on iPhone.
- [ ] Each tab keeps its own navigation stack and state when people switch tabs.
- [ ] Hierarchy uses navigation pushes with the system back button; swipe back from the leading edge works on every pushed screen.
- [ ] Top-level screens use large titles where content scrolls; deeper screens use inline titles.
- [ ] Search is where people expect it (a search tab, or a search field in the navigation bar of the screen it searches).
- [ ] The app launches to content with a launch screen matching the first view, and restores where people left off.

## Actions and gestures
- [ ] The primary action of each screen is visible and reachable (navigation bar or toolbar trailing item, or a prominent button in content), not a floating action button.
- [ ] Item actions are available through context menus and swipe actions, and also through visible UI (edit mode, buttons or menus).
- [ ] Trailing swipe actions put Delete as the outermost (first) action, the one a full swipe triggers; context menus put destructive items last.
- [ ] Custom gestures don't conflict with system gestures (edge swipes, swipe down on sheets, Control Center, Notification Center, Home).
- [ ] Every gesture-only action has a visible alternative.
- [ ] Destructive actions use the destructive role; undo is offered where possible instead of confirmation for routine deletions.

## Controls
- [ ] On/off settings use switches; there are no checkboxes or radio buttons.
- [ ] 2-5 exclusive options use a segmented control; longer choices use a menu, picker or selection list with checkmarks.
- [ ] Text fields use the right keyboard type, return key label and `textContentType` for AutoFill; secure fields for secrets.
- [ ] Labels and placeholders are distinct: placeholders don't replace labels for important fields.
- [ ] Date and time use system date pickers in a suitable style (compact, inline or wheel).
- [ ] Lists use the system styles (inset grouped for settings-like content, plain for content lists) with standard row heights.
- [ ] Buttons use system styles; there is at most one prominent (primary) button per view.
- [ ] Menus and context menus are short, grouped, and use the same titles as other places the action appears.
- [ ] Sharing uses the system share sheet.

## Presentation and modality
- [ ] Short scoped tasks use sheets with appropriate detents; full-screen covers are reserved for immersive or long, focused tasks.
- [ ] Sheets have a clear way to finish and to cancel (Done and Cancel, or swipe down), and dismissing a sheet with unsaved edits asks first.
- [ ] Alerts are rare, for critical information or a decision; titles are specific, buttons are verbs, Cancel is present when the action can be abandoned.
- [ ] Destructive confirmations use an action sheet or confirmation dialog anchored to the triggering control.
- [ ] On iPad, transient options appear in popovers anchored to their control, adapting to sheets on iPhone.
- [ ] No modal is stacked on top of another modal without need, and toasts or snackbars are not the feedback mechanism.

## Layout and visuals
- [ ] Content stays inside the safe area (Dynamic Island, notch, home indicator, rounded corners); only backgrounds extend under bars.
- [ ] Layout adapts to size classes and orientation, including iPhone landscape and large iPhones.
- [ ] Every tappable element is at least 44×44 pt, with enough spacing between adjacent targets.
- [ ] Text uses Dynamic Type text styles (Body 17 pt at default), nothing smaller than 11 pt, and custom sizes scale with `@ScaledMetric` or font metrics.
- [ ] Layouts reflow at accessibility text sizes (stack horizontally arranged content vertically, no clipped essential text).
- [ ] Colors are semantic system colors or asset colors with dark variants; nothing is hard-coded for text, backgrounds or separators.
- [ ] Dark Mode works, with elevated backgrounds in sheets and popovers; the app doesn't force an appearance without reason.
- [ ] Liquid Glass and materials appear only on bars and controls, never on content; custom glass is rare.
- [ ] SF Symbols scale with text and match its weight; tab and toolbar items use symbols with labels.
- [ ] The app icon provides default, dark, clear and tinted appearances.

## States, feedback and permissions
- [ ] Empty states explain what to do and offer the primary action.
- [ ] Loading shows content or placeholders quickly; no blocking full-screen spinners for background work; pull to refresh where content updates.
- [ ] Errors appear inline with the cause and a way to recover; offline mode is handled.
- [ ] Input is saved continuously, and leaving a screen never silently loses it.
- [ ] Permissions are requested in context, when the feature is first used, with purpose strings that explain the benefit; denial is handled gracefully with a path to Settings.
- [ ] There is no splash screen or onboarding carousel blocking first use; sign-in is deferred until needed.
- [ ] Haptics confirm meaningful events only, using the standard feedback types.
- [ ] Notifications are timely and personal; permission is asked when their value is clear.

## Accessibility
- [ ] Every control has an accessibility label; icon-only buttons in particular.
- [ ] No control has an empty label; hide labels visually with `.labelsHidden()` instead.
- [ ] VoiceOver reading order follows the visual order; custom controls expose roles, values and actions (`accessibilityAction`, `accessibilityRepresentation`).
- [ ] Text contrast is at least 4.5:1 up to 17 pt and 3:1 for larger or bold text, in light and dark.
- [ ] Meaning never depends on color alone.
- [ ] Reduce Motion, Reduce Transparency, Bold Text, Button Shapes and Increase Contrast are honored.
- [ ] Dynamic Type works up to AX5 for content screens.

## iPad
- [ ] Universal apps have an iPad layout: sidebar or split view in regular width, not a stretched iPhone layout.
- [ ] The app supports multitasking sizes and window resizing without breaking layout.
- [ ] Frequent actions have keyboard shortcuts, and they appear in the iPadOS menu bar.
- [ ] Pointer hover effects appear on custom interactive elements; nothing relies on hover.
- [ ] Drag and drop works within the app and between apps where content can move.
- [ ] Text input works with Scribble; drawing apps support Apple Pencil features where relevant.

## System features
- [ ] Widgets, if any, show glanceable, relevant content in each supported size and deep-link to the right place.
- [ ] Live Activities, if any, cover the compact, minimal and expanded Dynamic Island presentations and the Lock Screen, and end when the activity ends.
- [ ] Home Screen quick actions, App Shortcuts or Control Center controls exist where the app has quick tasks.
- [ ] Settings people change often are in the app; rarely changed ones may live in the Settings app.

## Cross-platform stacks
- [ ] React Native/Expo and Flutter apps use native or Cupertino navigation (native stack, native tab bar) so large titles, swipe back and Liquid Glass work.
- [ ] Font scaling is not disabled (`allowFontScaling={false}`, `TextScaler.noScaling`).
- [ ] Alerts, action sheets, menus, date pickers and share use system components, not Material ones.
- [ ] Web and PWA layouts use `viewport-fit=cover` with safe-area insets and don't disable zoom.
