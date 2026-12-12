# App-level patterns on iOS and iPadOS

Decisions for cross-cutting app behavior on iPhone and iPad: launch, onboarding, permissions, settings, accounts, purchases, loading, data entry, files, multitasking, media, sharing, help, ratings, printing, charts and AI features.

**Read when** you design or code one of these flows, or review one. Search single items with `rg -n '<name>' references/patterns.md`. The platform-neutral principles (privacy, feedback, onboarding, sharing, iCloud) live in apple-hig-core; this file keeps only what is specific to iOS and iPadOS.

Notation: ⌘ Command, ⇧ Shift. *(convention)* marks long-standing iOS practice, App Review rules or developer-doc facts not spelled out in the current HIG text. API names were confirmed against Apple's documentation index.

## Contents

- [Launching and state restoration](#launching-and-state-restoration)
- [Onboarding](#onboarding) (shared)
- [Permission requests](#permission-requests) (shared: principles)
- [Settings](#settings)
- [Accounts and sign-in](#accounts-and-sign-in)
- [In-app purchase](#in-app-purchase)
- [Apple Pay](#apple-pay)
- [Feedback, loading and empty states](#feedback-loading-and-empty-states) (shared: principles)
- [Entering data](#entering-data)
- [Files and documents](#files-and-documents)
- [Multitasking, backgrounding and interruptions](#multitasking-backgrounding-and-interruptions)
- [Audio](#audio)
- [Video and Picture in Picture](#video-and-picture-in-picture)
- [Live Photos](#live-photos)
- [Sharing, collaboration and SharePlay](#sharing-collaboration-and-shareplay) (shared: concepts)
- [iCloud](#icloud) (shared)
- [Offering help and tips](#offering-help-and-tips)
- [Ratings and reviews](#ratings-and-reviews)
- [Printing](#printing)
- [Charts](#charts) (shared)
- [Generative AI and machine learning](#generative-ai-and-machine-learning) (shared: principles)
- [Going full screen](#going-full-screen)
- [Undo and redo](#undo-and-redo)

## Launching and state restoration

Full rules: `references/navigation-and-structure.md` (Launching and state restoration). The essentials:

- **First frame fast.** People give an app a couple of seconds. Do nothing slow on the main thread before the first screen draws: no synchronous network calls, migrations or large file reads in `init`/`application(_:didFinishLaunchingWithOptions:)`. Show the real UI with placeholders and fill it in *(convention)*.
- **Launch screen is mandatory** on iPhone and iPad and must look like an empty version of the first screen (same background color, bars without content). Configure it with the `UILaunchScreen` Info.plist dictionary (iOS 14+) or a launch storyboard. Match the current orientation and light or dark appearance.
- **Never on a launch screen:** text (it is never localized), logos, ads, anything that looks like a splash or About screen.
- **No splash screens.** If branding is truly required, show it briefly at the start of onboarding (or right after launch if there is none), just long enough to absorb at a glance.
- **Orientation:** launch in the device's current orientation if you support both; a landscape-only app must handle the device rotated left or right.
- **Restore state** so people continue where they left off: selected tab, navigation path, scroll position, drafts, and on iPad every window's own state. SwiftUI `@SceneStorage` plus a `Codable` navigation path; UIKit `UISceneSession.stateRestorationActivity` with `NSUserActivity`.
- **Large content:** don't make people wait for downloads before first use. Ship enough in the bundle and fetch the rest with the Background Assets framework (after install, during updates, at quiet times).

<!-- HIG: launching, loading, onboarding -->

## Onboarding

General principles: apple-hig-core. iOS application:

- Best onboarding is none: people learn by using the app. If you need some, it runs **after** launch completes and is fast, fun and optional.
- **Teach by doing**: let people safely try the action (a sample item to swipe, a practice canvas) instead of reading about it.
- Prefer **contextual tips** at the moment a feature becomes relevant (TipKit, see [Offering help and tips](#offering-help-and-tips)) over one upfront flow.
- **No intro carousel** of feature marketing pages before people can use the app *(convention, follows from the HIG's preference for interactive, contextual teaching)*. If a short prerequisite flow is unavoidable, keep it to what people must know, not a tour.
- A separate tutorial is skippable; once skipped, don't show it again at the next launch, but keep it reachable from a Help, Account or Settings screen.
- Teach your app, never the system (no "how to swipe" or "how to use the Home Screen").
- **Defer** account creation, customization and setup; ship good defaults so people start immediately.
- No licensing text or terms in onboarding: the App Store shows them before download.
- Ask for permissions in onboarding only when the app cannot function at all without them (navigation app and location); otherwise ask when the feature is first used.
- Ask for ratings or purchases only after people have engaged. Exception: a subscription app may summarize subscription value and terms during onboarding (see [In-app purchase](#in-app-purchase)).

<!-- HIG: onboarding, offering-help, apple-in-app-purchase -->

## Permission requests

Principles (ask only for what you need, be transparent, process on device): apple-hig-core. iOS mechanics:

**Timing and wording**

- Ask **in context**, when people use the feature that needs it (tap the camera button, then the camera alert). Ask at launch only if the app is useless without the resource.
- Every request shows the system alert with your **purpose string** (usage description) between your app name and the buttons. Write one short, complete, active sentence in sentence case ending with a period that says what you do with the data: "The app records during the night to detect snoring sounds." Not "Microphone access is needed for a better experience." and not "Turn on microphone access."
- A missing usage-description key makes the request crash the app *(convention)*. Keys: `NSCameraUsageDescription`, `NSMicrophoneUsageDescription`, `NSPhotoLibraryUsageDescription`, `NSPhotoLibraryAddUsageDescription`, `NSContactsUsageDescription`, `NSLocationWhenInUseUsageDescription`, `NSLocationAlwaysAndWhenInUseUsageDescription`, `NSUserTrackingUsageDescription`.
- Make each request as specific as possible: add-only photo access to save images, When In Use rather than Always location.

**Pre-alert screens** (a custom view before the system alert). Use one only when the context does not already explain the need.

- Exactly **one button**, titled **Continue** or **Next**, and it must open the system alert. Never title it "Allow" (people then tap the alert's Allow by reflex).
- No close, cancel, "Not now" or other action unless legally required consent needs it.

**Avoid without a pre-alert screen**: misleading designs (incentives, a fake alert, an image of the alert, arrows pointing at Allow). For tracking these cause App Review rejection.

**Picking the least-privilege API** *(convention)*

| Need | Prefer | Why |
|---|---|---|
| Pick photos or videos | `PhotosPicker` (SwiftUI), `PHPickerViewController` (UIKit) | Runs out of process; no permission alert at all |
| Read the library | `PHPhotoLibrary.requestAuthorization(for:handler:)` with `.readWrite` | People may grant **Limited** access (`PHAuthorizationStatus.limited`): work with the subset, and offer a "Manage" or "Select More Photos" action that calls `presentLimitedLibraryPicker(from:)` |
| Save photos only | `.addOnly` access level | Narrower alert |
| One-off location | `LocationButton` (CoreLocationUI) | One-time permission per tap with no alert after the first confirmation; customize title ("Current Location", "Share My Current Location"), filled or outlined glyph, colors, corner radius only; text must fit at all Dynamic Type sizes |
| Approximate location suffices | `NSLocationDefaultAccuracyReduced` = YES | People can turn Precise Location off anyway; check `CLAccuracyAuthorization` |
| Precise location for one task | `requestTemporaryFullAccuracyAuthorization(withPurposeKey:completion:)` with a purpose in `NSLocationTemporaryUsageDescriptionDictionary` | Asks for precision only when needed (turn-by-turn) |
| A few contacts | `ContactAccessButton`, `contactAccessPicker(isPresented:completionHandler:)` (iOS 18) | People share individual contacts without granting full access |
| Notifications | `UNAuthorizationOptions.provisional` | Delivers quietly to Notification Center without an upfront alert |

**App Tracking Transparency** (tracking across other companies' apps or sites, or the advertising identifier)

- Call `ATTrackingManager.requestTrackingAuthorization(completionHandler:)` and show its alert **before** collecting any tracking data, including at launch if you track from launch. Purpose string in `NSUserTrackingUsageDescription`.
- A custom screen explaining tracking benefits is allowed, but never one that confuses or pressures. A consent screen required by local privacy law may appear before or after the alert.

**Denial**

- The system alert appears only once per permission; later requests return the stored answer *(convention)*. After a denial, keep the app usable: hide or disable the dependent feature, and where it is invoked, show an inline explanation with a button that opens your page in Settings (`UIApplication.openSettingsURLString` with `openURL`). Never nag on each launch.
- People review and change every choice in Settings > Privacy & Security, where your purpose string is shown again.

**Protecting data**: store secrets in the keychain, never in plain files or `UserDefaults`; prefer passkeys, Sign in with Apple or Password AutoFill over custom auth; protect sessions that stay signed in with Face ID or Touch ID (`LocalAuthentication`).

<!-- HIG: privacy, onboarding, managing-accounts -->

## Settings

| Option kind | Where it goes on iOS |
|---|---|
| Task-specific (sort, filter, show or hide parts of a view, reorder) | In the screen it affects: toolbar menu, inline control |
| General, changed occasionally (account, units, sync, appearance of your content) | In-app settings screen, reached from a profile/account button, a Settings row, or a tab if settings are a major area |
| Rarely changed, set-and-forget | The system Settings app (a Settings bundle, `Settings.bundle` *(convention)*), with a button in the app that opens it |
| Systemwide (accessibility, text size, Dark Mode, biometrics, language) | Nowhere: respect the system choice |

- **Defaults first.** Pick defaults that suit most people so nobody must visit Settings before using the app. Basic use must never require a trip to Settings.
- **Keep the list short.** Many settings make the app feel harder and hide each one.
- Don't ask for what you can detect: Dark Mode, connected accessories, region.
- Don't duplicate system settings (no in-app Dark Mode override that implies the system choice doesn't apply, no in-app "Use Face ID" opt-in: people enable biometrics system-wide).
- **Deep link** to your page in the Settings app with `UIApplication.openSettingsURLString`, and to your notification settings with `UIApplication.openNotificationSettingsURLString` (iOS 16+). Typical uses: re-enabling a denied permission, settings that live in the Settings bundle.
- Unlike macOS, iOS has no Settings window: build an in-app settings screen as a grouped `Form`/`List` pushed in a navigation stack or presented as a sheet with a Done button.
- **iPad with a keyboard:** people commonly use ⌘, (Command-Comma) to open an app's settings. In the iPadOS menu bar, reserve *AppName* > Settings for your page in the Settings app and add your in-app settings screen as a separate item right below it; put ⌘, on the in-app item when you have one (the HIG does not assign the shortcut) (see `references/navigation-and-structure.md`, The menu bar on iPad).
- Put a "Subscribe" or "Manage Subscription" entry and any "Redeem Code" entry in settings; people look there.
- Store values with `UserDefaults` / `@AppStorage`; settings that belong on all devices can sync with `NSUbiquitousKeyValueStore` *(convention)*.

<!-- HIG: settings, managing-accounts, apple-in-app-purchase, the-menu-bar -->

## Accounts and sign-in

**When to ask**

- Require an account only if core functionality needs it. Let people browse and use the app first; ask at the moment of commitment (a shopping app asks at checkout). In commerce, prefer guest checkout and offer account creation on the order confirmation page, prefilled from Apple Pay data.
- In the sign-in view, explain briefly why an account is needed and what it gives.
- If the account is required, explain and set it up first, then offer sign-in methods.

**Methods, in order of preference**

1. **Sign in with Apple** (AuthenticationServices): one tap, Face ID or Touch ID, built-in two-factor, optional private relay email. Apps that offer third-party social login generally must offer it or an equivalent privacy-focused option *(convention, App Review 4.8)*.
2. **Passkeys** if you don't use Sign in with Apple: people give only a user name. `ASAuthorizationPlatformPublicKeyCredentialProvider`; AutoFill-assisted sign-in with `performAutoFillAssistedRequests()`.
3. **Passwords** only with Password AutoFill (`textContentType(.username)`, `.password`, `.newPassword`, associated domains *(convention)*) and two-factor authentication.

**Wording**

- Name the method on the button: "Sign In with Face ID", not "Sign In". Check `LABiometryType` and never mention Face ID on a Touch ID device.
- Don't say *passcode* for your account credential: people will think you want their device passcode.
- Show the current sign-in method in account settings ("Using Sign in with Apple").

**Sign in with Apple specifics**

- Button: SwiftUI `SignInWithAppleButton`; UIKit `ASAuthorizationAppleIDButton`. Titles: Sign in with Apple, Sign up with Apple, Continue with Apple; pick one and use it consistently.
- Styles: **white** on dark backgrounds, **white with outline** on white or light backgrounds lacking contrast, **black** on white or light backgrounds. Corner radius may match your other buttons (square to capsule).
- Size: at least **140 × 30 pt**, margin around it at least **1/10 of the button's height**; no smaller than other sign-in buttons and visible without scrolling. 44 pt is the default and recommended iOS height.
- Custom button: only Apple's downloaded logo artwork; logo and title both black or both white; title font, weight, size, all caps, corner radius, bezel and shadow may change. Title font size ≈ 43% of button height; at least 8% of button width between title and trailing edge. PNG logo files only for 44 pt tall buttons (logo-only: 44 × 44 pt); use SVG or PDF otherwise. Logo-only buttons are 1:1; mask to a circle or rounded rectangle, never crop the artwork.
- After sign-in, welcome people right away (use the shared name or email so they see what you got). Don't ask for a password, and don't ask for a personal email when people chose the relay address. Mark extra data as required (legal) or optional (with its benefit); never block features when optional data is declined.
- Offer linking an existing account (matching email, or a suggestion in account settings).

**Account deletion** (required whenever the app creates accounts)

- Provide a clear in-app way to **start deletion**, not just deactivation, typically at the bottom of the account screen. If deletion finishes on the web, link directly to that page, not buried in a privacy policy. Keep in-app and web flows equally short.
- Allow scheduling deletion for later, but always offer immediate deletion too. Say when it will complete and notify when done.
- Explain that an App Store subscription keeps billing until canceled and show how to cancel (`manageSubscriptionsSheet(isPresented:)`). Required even if the subscription was bought elsewhere.
- Revoke Sign in with Apple tokens on deletion (REST API).

<!-- HIG: managing-accounts, sign-in-with-apple, privacy -->

## In-app purchase

Use **In-App Purchase** (StoreKit) for digital goods: consumables, non-consumables, auto-renewable and non-renewing subscriptions. Use **Apple Pay** for physical goods, real-world services and donations.

**Store UI**

- Let people experience the app first; consider free limited access (freemium, metered paywall, free trial).
- Make the store look like part of your app. Short product names that don't truncate; plain descriptions.
- Show the **total billing price** of every item.
- Show the store only when `AppStore.canMakePayments` is true; otherwise hide it or explain why (parental restrictions).
- Never modify or imitate the system **purchase confirmation sheet**.
- SwiftUI merchandising views give compliant layouts for free: `StoreView`, `ProductView`, `SubscriptionStoreView` (iOS 17+), styled with `subscriptionStoreControlStyle(_:)`.

**Subscription sign-up screen must show**

- Subscription name, duration and what each period provides.
- Billing amount, localized for each territory and currency; the billed total is the most prominent number, per-month breakdowns subordinate.
- Introductory offers: intro price, offer duration and the standard price after it. Free trials: their length and the amount charged automatically when they end.
- A way for existing subscribers to **sign in or restore purchases**. SwiftUI: `.storeButton(.visible, for: .restorePurchases)`; custom button: call `AppStore.sync()`. Apps with non-consumables or subscriptions need a Restore Purchases control *(convention, App Review)*.
- Links to Terms of Service and Privacy Policy.

**Timing and placement**

- Promote subscription value during onboarding with a clear call to action and terms; prompt again at relevant moments (near the free limit).
- Never pitch a subscription to someone who already has it; if you sell the same plan on the web or in other apps, offer sign-in so people don't pay twice.
- Put a sign-up entry in settings.
- **Offer codes**: a "Redeem Code" button in the paywall, onboarding or settings that opens the system flow (`offerCodeRedemption(isPresented:onCompletion:)`; UIKit `AppStore.presentOfferCodeRedeemSheet(in:)`). Custom codes: alphanumeric ASCII only; tell people to redeem them via URL or in the app (not in App Store account settings). After redemption, welcome the subscriber straight into unlocked content.
- **Family Sharing** covers up to five additional family members: say "Family" or "Shareable" in product names and word messages for both purchaser and family ("Your family subscription includes…").

**Managing and help**

- In account or settings, show each subscription and its **next renewal date** near a Manage Subscription item (`manageSubscriptionsSheet(isPresented:)`; UIKit `AppStore.showManageSubscriptions(in:)`). Cancellation must be easy to find; a retention offer is fine, a maze is not.
- Purchase help screen: FAQs, missing-purchase fixes, contact, and a **Refund** or **Request a Refund** button visible without scrolling (`refundRequestSheet(for:isPresented:onDismiss:)`). Identify each purchase with image, name and date. Never characterize Apple's refund policy.

<!-- HIG: apple-in-app-purchase, managing-accounts -->

## Apple Pay

PassKit. Physical goods, services, donations (approved nonprofits), recurring payments.

**Offering it**

- Show Apple Pay only on devices that support it (`PKPaymentAuthorizationController.canMakePayments()`). If you check for an active Wallet card, Apple Pay must be the **primary** option wherever you check (pre-selected, first, larger, or set apart with a line), never a separate step.
- An Apple Pay button only starts payment or Apple Pay setup. Never hide it or show it disabled: if an option (size, color) is missing, explain after the tap and jump to the field.
- Add a buy button on product pages for single-item purchases (exclude cart contents; remove the item from the cart afterward) and express checkout for the cart.
- Collect options, optional data (gift message, delivery notes), multiple shipping destinations and pickup locations **before** the payment sheet; the sheet supports one shipping method and destination.
- Don't require an account before purchase; offer one on the confirmation page, prefilled.

**Buttons**: always system-drawn. SwiftUI `PayWithApplePayButton`; UIKit `PKPaymentButton` with `PKPaymentButtonType` and `PKPaymentButtonStyle`.

| Button type | Use for |
|---|---|
| Buy | Product detail or cart |
| Pay | Bills and invoices |
| Check Out / Continue | Matches sibling buttons titled Check Out / Continue |
| Book | Flights, trips, experiences |
| Donate | Approved nonprofits |
| Subscribe | Memberships, meal kits |
| Reload / Add Money / Top Up | Adding money to a card or account, matching your term |
| Order | Meals, flowers |
| Rent | Cars, scooters |
| Support / Contribute | Giving to projects or causes |
| Tip | Tips for goods or services |
| Plain Apple Pay | Narrow space or no call to action; also the automatic fallback when a title doesn't fit |
| Set Up Apple Pay | Device supports Apple Pay but it isn't set up: in settings, a profile or an interstitial |

| Button | Min width | Min height | Min margin |
|---|---|---|---|
| Apple Pay (plain) | 100 pt | 30 pt | 1/10 of height |
| Book, Buy, Check Out, Donate, Set Up, Subscribe with Apple Pay | 140 pt | 30 pt | 1/10 of height |

- Style: `.automatic` follows light or dark; black on light backgrounds, white with outline on light backgrounds lacking contrast, white on dark backgrounds.
- Size: no smaller than other payment buttons, visible without scrolling. Next to Add to Cart: Apple Pay on the **right** side by side, **above** when stacked. Corner radius may match your buttons.
- A custom-designed payment button must not say "Apple Pay" or show the logo; then show the Apple Pay mark (not a button, clear space 1/10 of its height, height at least that of other payment marks) or mention Apple Pay in text on the page.
- Text: "Apple Pay", two words, never translated, plural or possessive; never the Apple logo in place of "Apple".

**Payment sheet**

- Request only essential fields (no shipping address for an emailed gift card). Use line items for extra charges, discounts, pending amounts, donations and recurring or future payments, not for listing products; keep them to one line.
- Total line reads **Pay *Business Name*** as it appears on bank statements; marketplaces: "Pay *End Merchant* (via *Your Business*)". Disclose amounts that may change after authorization ("Amount Pending").
- Support coupon entry in the sheet and show applied codes. Shipping methods show description, cost and delivery date range.
- Validation errors: noun phrases in sentence case, no ending period, at most 128 characters ("Zip code doesn't match city", not "Address is invalid"). Accept ZIP+4 and phone numbers in any format rather than forcing your format.
- Don't add your own spinners; the sheet shows progress and the result. On cancel or timeout, cancel the in-progress payment.
- Recurring payments: state frequency, trial amount (including $0), regular amount and first billing date in line items; show the sheet for a plan change only when it costs more.
- Afterward show an order confirmation page (delivery date, how to track). If you mention Apple Pay there: "1234 (Apple Pay)" or "Paid with Apple Pay".

<!-- HIG: apple-pay -->

## Feedback, loading and empty states

Principles (match feedback weight to importance, accessible multi-channel feedback, show progress): apple-hig-core. On iOS:

- **Show something immediately.** Lay out the screen with placeholders (`.redacted(reason: .placeholder)` gives skeleton rows) and swap in content as it arrives. A blank screen reads as broken.
- **Never block the whole UI with a modal spinner** *(convention)*. Keep the rest of the app usable while one area loads; load in the background. A centered `ProgressView` inside the loading area is fine when there is nothing to show yet.
- **Indicators:** indeterminate `ProgressView()` (activity indicator) when duration is unknown; determinate `ProgressView(value:)` bar when known.
- **Pull to refresh** on scrolling lists people expect to update: SwiftUI `.refreshable(action:)`, UIKit `UIRefreshControl`. Also refresh automatically; people shouldn't trigger every update. Give the control a title only for useful information ("Updated 5 minutes ago"), never "Pull to refresh".
- **Status in context**: put passive status near what it describes, as Mail shows "Updated Just Now" and unread counts in its bottom toolbar, rather than in alerts.
- **Alerts** only for critical, ideally actionable information. Warn before **unexpected, irreversible** data loss; don't confirm an expected deletion (iCloud-synced deletes are the exception, see [iCloud](#icloud)).
- Confirm completion only for significant tasks (a payment); people assume success and need to hear about failure.
- When an action can't be done, say why and what to do.
- **Empty and offline states**: `ContentUnavailableView` (iOS 17+) with a short title, explanation and a next action (Retry, Add Item). Offline: keep cached content visible and say unobtrusively that changes will sync later; no alert for Airplane Mode.
- Pair visual feedback with haptics for meaningful events (`sensoryFeedback(_:trigger:)`; details in `references/input-and-system.md`, Haptics) so feedback reaches people who look away or use VoiceOver.
- Long unavoidable waits (games, big imports): show tips or interesting content and size it to the real remaining time.

<!-- HIG: feedback, loading, progress-indicators, icloud -->

## Entering data

- **Ask less.** Get data from the system (location, contacts, Apple Pay, Sign in with Apple) instead of fields. Prefer pickers, menus and toggles to typing; prefill sensible defaults.
- **Content types power AutoFill**: set `textContentType(_:)` (UIKit `UITextContentType`) on every field: `.username`, `.password`, `.newPassword` (strong-password suggestion), `.oneTimeCode` (SMS and email codes appear above the keyboard), `.emailAddress`, `.telephoneNumber`, `.name`, `.fullStreetAddress`, `.postalCode`, `.creditCardNumber`. Don't build your own code-paste flow.
- **Keyboard type** matches the content (`keyboardType(_:)`, `UIKeyboardType`):

| Content | Keyboard type |
|---|---|
| Email | `.emailAddress` |
| URL | `.URL` |
| Integer, PIN | `.numberPad` (`.asciiCapableNumberPad` for ASCII digits) |
| Decimal amount | `.decimalPad` |
| Phone number | `.phonePad` (`.namePhonePad` for name or number) |
| Numbers with symbols | `.numbersAndPunctuation` |
| Search query | `.webSearch` |
| Handles, hashtags | `.twitter` |
| ASCII only | `.asciiCapable` |

- **Return key** says what happens: `submitLabel(_:)` (`.search`, `.next`, `.done`, `.go`, `.send`, `.join`, `.continue`); UIKit `UIReturnKeyType`. Move focus to the next field on Next (`@FocusState`).
- Labels or placeholder hints make the expected value clear ("Email", "name@example.com"). Secure entry for sensitive values (`SecureField`, `isSecureTextEntry`); **never prefill a password**.
- Validate as people type and show the problem next to the field; keep Next/Continue disabled until required fields are filled. Use number formatters for numeric, currency and percent input.
- Support paste and drag and drop into fields. `PasteButton` pastes without the system paste-permission alert *(convention)*.
- **Input accessory views**: put task-specific controls above the keyboard only when relevant to the field (Numbers' formula controls). SwiftUI `ToolbarItemGroup(placement: .keyboard)`; UIKit `inputAccessoryView`. A standard toolbar adopts Liquid Glass automatically; give a custom accessory Liquid Glass if the rest of the UI uses it. Position with `UIKeyboardLayoutGuide` and standard padding so nothing important hides under the keyboard (SwiftUI avoids the keyboard by default).
- **Custom input view** (replaces the keyboard in your app, `inputView`): only when clearly better for the task; play the standard click with `UIDevice.playInputClick()`. A systemwide custom keyboard is an app extension; it can't be used in secure or phone fields and must offer an obvious way to switch keyboards (Globe key behavior).
- **iPad with a hardware keyboard**: Tab moves between fields, Return submits, and the software keyboard is replaced by a small shortcut bar; test both (see `references/input-and-system.md`, Hardware keyboard on iPad).

<!-- HIG: entering-data, virtual-keyboards, text-fields, managing-accounts -->

## Files and documents

- **Document-based apps**: SwiftUI `DocumentGroup` with `FileDocument` or `ReferenceFileDocument`; UIKit `UIDocument` with `UIDocumentBrowserViewController` or `UIDocumentViewController` (iOS 17+). On iOS 18+, customize the **document launcher** with `DocumentGroupLaunchScene`:
  - Title card: the system shows your app name; you supply a **primary button** (usually create new, as Numbers' Start Writing) and a **secondary button** (Choose a Template).
  - Background: solid color, gradient or simple pattern, clearly distinct from title card and accessories.
  - Accessories: images in front of or behind the card for depth; keep name and both buttons visible on every screen size and orientation; few of them; gentle, repeating animation at most.
  - A sheet holds the file browser and optional custom toolbar controls.
- **Create and open**: always provide an Add (+) button to create a document. On iPad, also provide New (⌘N) and Open (⌘O) commands; they appear in the keyboard shortcut overlay (hold ⌘) and the iPadOS 26 File menu.
- **Custom browsers** may open at the most relevant place (Documents, iCloud, last location) but must let people reach the rest of the file system.
- **Files app integration** *(convention)*: `UISupportsDocumentBrowser` or `LSSupportsOpeningDocumentsInPlace` plus `UIFileSharingEnabled` exposes your Documents folder under On My iPhone/iPad; iCloud Drive containers appear in iCloud Drive. Import and export single files with `.fileImporter` / `.fileExporter` or `UIDocumentPickerViewController`.
- **Save automatically** while editing, on close and when the app moves to the background; no Save button is needed to keep work. Hide file extensions by default, honoring the person's choice everywhere.
- **Quick Look**: preview files you can't open with `QLPreviewController` (SwiftUI `quickLookPreview(_:)`). If you define a file type, ship Quick Look preview and thumbnail extensions (`QLPreviewingController`, `QLThumbnailProvider`) so Files, Spotlight and other apps can show it.
- **File provider extension** (your storage in Files and document pickers): list only documents that fit the requesting context (only PDFs for a PDF editor), add modification date, size, local or remote; let people choose a destination folder when exporting or moving, and create subfolders; no custom top toolbar (the modal already has one).

<!-- HIG: file-management -->

## Multitasking, backgrounding and interruptions

iPad window modes, multiple windows and Picture in Picture layout: `references/navigation-and-structure.md`, iPad windows and multitasking. Behavior rules:

- **Be ready to suspend at any moment.** Save drafts and state when the scene leaves the foreground: SwiftUI `scenePhase` changes to `.inactive`/`.background`; UIKit `sceneDidEnterBackground(_:)`. Never rely on a "quit" moment.
- **Pause** games, timed content and media that need attention when people switch away; resume exactly where they were. Don't show a "Welcome back" interstitial *(convention)*.
- **Finish user-initiated work** (upload, export, video processing) in the background before suspending: `beginBackgroundTask(withName:expirationHandler:)` for short work; `BGContinuedProcessingTask` (iOS 26) for long user-started tasks with system progress UI. Track ongoing real-world events on the Lock Screen with a Live Activity (ActivityKit; see `references/input-and-system.md`).
- **Notify sparingly**: only when an important or time-sensitive task completes; let people find routine results when they return.
- **iPhone**: multitasking means app switching plus FaceTime or video in Picture in Picture over other apps.
- **iPad**: apps run full screen or as resizable windows; the app is never told which, so adapt to whatever size it gets. Several windows of your app may be live at once: keep state per scene, not in globals.
- **Audio interruptions** (calls, Siri, alarms): pause **indefinitely** for primary audio such as music, podcasts and audiobooks interrupted by a call; for short interruptions (navigation prompts) lower the volume or pause, then restore. Details in [Audio](#audio).

<!-- HIG: multitasking, playing-audio, going-full-screen -->

## Audio

- System volume always governs final output; adjust only your relative mix, never the overall volume.
- **Silent mode** (Ring/Silent switch or Action button): only audio people explicitly start (media, alarms, calls) plays; keyboard clicks, sound effects and game music go silent.
- **Headphones**: connecting reroutes without interruption; **disconnecting pauses playback immediately** (observe `AVAudioSession.routeChangeNotification` *(convention)*).
- Allow rerouting to AirPlay and Bluetooth devices unless there is a strong reason not to. Use the system route picker and volume view (`AVRoutePickerView`, `MPVolumeView`); only the slider's appearance may be customized.
- **Pick the audio session category** (`AVAudioSession.Category`) that matches how sound is used:

| Category | Example | Silent mode | Mixes with others | Background |
|---|---|---|---|---|
| `.soloAmbient` (default) | Game with its own soundtrack | Silenced | No | No |
| `.ambient` | Game that lets people keep their own music | Silenced | Yes | No |
| `.playback` | Audiobook, language course, music, video | Plays | Optional | Yes (with the audio background mode) |
| `.record` | Voice-memo recording | Plays | No | Records |
| `.playAndRecord` | Voice chat, video calls | Plays | Optional | Yes |

- Don't stop other apps' music unless you need to. After temporary audio (a spoken prompt), deactivate with `notifyOthersOnDeactivation` so others resume.
- **Now Playing and remote controls**: for real playback, publish metadata to `MPNowPlayingInfoCenter` and handle `MPRemoteCommandCenter` commands (Lock Screen, Control Center, headphones, CarPlay). Respond to these controls only while playing or in a clear audio context; otherwise don't hijack another app's audio. Never repurpose a control's meaning; ignore controls you don't support. Build custom player controls only for commands the system lacks (custom skip intervals).
- **Background audio** requires `.playback` (or `.playAndRecord`) plus the `audio` value in `UIBackgroundModes` *(convention)*.
- **Interruptions**: observe `AVAudioSession.interruptionNotification`. When an interruption ends, a media app resumes only if `shouldResume` is set (resumable, like a call; not after people start other music). A game may resume its own sound automatically. A recording app may ask not to be interrupted by an incoming call until it is answered.
- **iPad Smart Folio**: closing it mutes the built-in mic and interrupts the session; a VoIP app must end the call and never silently reactivate the mic on reopen.
- Short UI sounds and vibrations: System Sound Services (`AudioServicesPlaySystemSound(_:)`).

<!-- HIG: playing-audio, multitasking -->

## Video and Picture in Picture

- **Use the system player**: SwiftUI `VideoPlayer` or UIKit/AVKit `AVPlayerViewController`. It brings standard controls, AirPlay, captions, PiP and keyboard support. A custom player must mirror the system's behaviors, because near-identical but different interactions frustrate.
- **Aspect modes**: aspect-fill (fills screen, may crop) is the default for wide video 2:1–2.40:1; aspect-fit (letterbox or pillarbox) for 4:3, 16:9 up to 2:1 and ultrawide above 2.40:1. Never bake letterbox or pillarbox bars into the video: it breaks scaling, full screen and PiP.
- **Picture in Picture**: support it for any primary video, and for shared SharePlay video. `AVPlayerViewController` supports it once the session uses `.playback` and the app has the audio, AirPlay and PiP background mode; set `canStartPictureInPictureAutomaticallyFromInline` for inline video. Custom players use `AVPictureInPictureController`.
- Avoid **mixed audio** when people move between PiP and full screen with other media: honor `silenceSecondaryAudioHintNotification` in apps with secondary audio such as game soundtracks.
- Provide title, artwork and description metadata (`AVPlayerItem.externalMetadata`) without covering playback.
- **Space bar** plays and pauses with a hardware keyboard on iPad and iPhone.
- **Full screen**: keep playback controls available or one tap away; don't exit full screen automatically when the video ends.
- Resume long videos at the previous position automatically; don't ask "Resume?".

<!-- HIG: playing-video, shareplay, going-full-screen -->

## Live Photos

- Keep a Live Photo whole: no showing its frames or audio separately; apply edits to every frame or offer conversion to a still.
- Distinguish Live Photos with a hint of motion, or the system badge (`PHLivePhotoView.livePhotoBadgeImage(options:)`) in the same corner on every photo. Never a play button that reads as video.
- Show download progress and when the photo becomes playable. Let people preview before sharing and offer sharing as a still. Display `PHLivePhotoView` where supported; elsewhere show a plain still.

<!-- HIG: live-photos -->

## Sharing, collaboration and SharePlay

Concepts (share sheet content, collaboration model, SharePlay design): apple-hig-core. Placement: `references/navigation-and-structure.md`, Share sheet placement.

- **Share button** in a toolbar with the standard Share symbol; it alone opens the share sheet. SwiftUI `ShareLink`; UIKit `UIActivityViewController`. iPhone presents a sheet; iPad a **popover anchored to the button** (set `popoverPresentationController.sourceItem` in UIKit *(convention)*).
- Exclude system activities that make no sense (`excludedActivityTypes`, such as Print when nothing prints). Don't duplicate a system action; give a similar custom one a specific title ("Print Transaction"). Custom activity titles: a verb or short verb phrase without your company name; symbol centered in about 70 × 70 px.
- **Share and action extensions**: prefer the system composition view; a few steps at most; no modal over the extension except an alert; continue long tasks in the main app and show status there, without a completion notification.
- **Collaboration** (CloudKit, iCloud Drive, or custom with universal links): the share sheet lets people choose Collaborate or Send Copy and set permissions. Write short permission summaries ("Only invited people can edit"), keep custom options few. Once collaboration starts, show the **Collaboration button** (`SWCollaborationView`) next to Share. Its popover: collaborators and Messages/FaceTime buttons, then only essential custom items, then Manage Shared File (CloudKit gives the management UI, `UICloudSharingController`). Post change and mention events to Messages with `SWHighlightEvent` and a universal link.
- **SharePlay** (`GroupActivity`): a button with the SharePlay symbol starts the activity; joining drops people straight into shared content, with any sign-in or purchase in a view that dismisses when done. Write short invitation descriptions (title, summary, poster). Say *SharePlay* as noun or verb ("SharePlay Movie"), never "SharePlaying" or with adjectives. On iPhone and iPad, shared video keeps playing in PiP.

<!-- HIG: collaboration-and-sharing, activity-views, shareplay -->

## iCloud

Principles: apple-hig-core. iOS specifics:

- Work with iCloud automatically when people have it on; if a choice is truly needed, ask once at first launch: all data in iCloud or none. Never ask per document.
- iCloud off or Airplane Mode: no alert, but say unobtrusively that changes won't reach other devices yet.
- Deleting a synced document deletes it everywhere: confirm first.
- Resolve version conflicts automatically when possible; otherwise an unobtrusive prompt to choose a version.
- Keep regenerable data and caches out of the Documents folder, since iCloud Backup includes it. Sync state people want everywhere (last page read) with `NSUbiquitousKeyValueStore` or CloudKit *(convention)*. Games: GameSave framework.
- Show subtle progress for downloads longer than a few seconds; for very large documents, let people choose when to download and mark when a newer version exists.

<!-- HIG: icloud -->

## Offering help and tips

- Don't write help for standard UI (how to tap, swipe back, use a tab bar). Explain only what your app's elements do, and only nonstandard interactions, with a short animation or graphic rather than text.
- Use iOS vocabulary: *tap*, *touch and hold*, *swipe*; never *click* on iPhone. With pointer or keyboard on iPad, keep wording input-neutral ("choose", "select") *(convention)*.
- Match help to the task: an inline hint for one or two steps, an optional tutorial for complex goals; always easy to dismiss.
- **TipKit** (iOS 17+) for discovery of new or less obvious features:

| Rule | Detail |
|---|---|
| Type | Popover tip (`.popoverTip(_:)`) keeps content flowing; inline `TipView` keeps surroundings visible. Inline annotation style points at a control; hint style isn't tied to one |
| Scope | Simple features doable in a few steps; more than three actions is too complex for a tip |
| Text | One or two sentences, direct and action-oriented; no promotion or unrelated features |
| Audience | Parameter- or event-based eligibility rules (`Tip.rules`); don't show tips for features people already use |
| Frequency | With several tips, cap display, for example once every 24 hours: `Tips.configure([.displayFrequency(.daily)])` |
| Image | The feature's symbol, filled variant; don't repeat an image the tip points at |
| Actions | Buttons to the related setting or a learn-more flow (`Tip.actions`) |

<!-- HIG: offering-help, onboarding -->

## Ratings and reviews

- Use the system prompt: SwiftUI `@Environment(\.requestReview)`; UIKit `AppStore.requestReview(in:)` (StoreKit, iOS 16). The system shows it at most **three times per app in 365 days**, skips people who already reviewed or opted out, and may show nothing at all.
- Ask only after demonstrated engagement (finished a level, completed a significant task several times), never on first launch, in onboarding, or mid-task. Choose natural stopping points.
- Leave at least a week or two between requests, and ask again only after further engagement.
- Never call it from a button tap, since the prompt may not appear *(convention)*. For an explicit "Write a Review" button, open the App Store page with `?action=write-review` *(convention)*.
- Never gate features or offer rewards for ratings, and never pre-screen happy users with a custom "Enjoying the app?" step *(convention, App Review)*.
- Resetting the summary rating on a new version shows current quality but fewer ratings; weigh it.

<!-- HIG: ratings-and-reviews, onboarding -->

## Printing

- Print lives in the share sheet: give the toolbar a Share (action) button whose sheet includes Print, rather than a separate Print button *(convention: the HIG says a toolbar button that opens an action sheet)*. On iPad with a keyboard, also support ⌘P.
- Remove Print when nothing is printable; hide or dim any custom print button likewise.
- Use the system print options (range, copies, two-sided): `UIPrintInteractionController`, or pass printable items to `UIActivityViewController`.

<!-- HIG: printing, activity-views -->

## Charts

Principles (when to chart, accessibility, consistency): apple-hig-core. iOS notes:

- Swift Charts `Chart` (iOS 16+). A small glanceable chart in a list row or card that expands into a full interactive chart in a detail view, with the same marks, colors and annotations, as in Health.
- Add a one-line summary headline above the chart ("Chance of light rain in the next hour").
- Give marks accessibility labels and values, and an Audio Graph via `AXChartDescriptor` *(convention)*; a headline doesn't replace them.
- Size to the content: compact width needs fewer data points or a scrollable plot; iPad regular width can show more detail.
- For plain data people only need to read, use a list or table they can sort and search.

<!-- HIG: charting-data -->

## Generative AI and machine learning

Principles (responsible AI, transparency, privacy, bias, feedback patterns, confidence, attribution): apple-hig-core. iOS notes:

- **Availability**: the Foundation Models framework (iOS 26) runs Apple's on-device model only on Apple Intelligence devices with it turned on. Check `SystemLanguageModel.default.availability` and hide or replace the feature otherwise. Keep a non-AI path for complementary features.
- **Free system features first**: standard text views get Writing Tools (tune with `writingToolsBehavior(_:)`); Image Playground via `imagePlaygroundSheet(isPresented:concepts:sourceImage:onCompletion:onCancellation:)`; Genmoji in text input.
- Label AI features and AI-generated content; never pass AI output off as human.
- Prefer on-device processing; if data goes to a server, say so and show what is sent. Ask permission before using personal data; offer opt-out.
- **Latency**: generate in the background or with a specific progress message ("Summarizing key themes from your notes", not "Processing…"). Stream partial results where the model supports it *(convention)*.
- **Control**: place Edit, Undo, Retry or Adjust next to generated content; confirm before any irreversible or costly action (deleting, purchasing). Offer several distinct results when interpretation varies; list the most likely first.
- **Feedback**: optional thumbs up and down near the output, never interrupting; act on explicit feedback immediately and persist it.
- Don't ask for factual output unless the model has verified, current data; tell people output may contain mistakes. When a request is blocked, explain and suggest a better request.
- ML confidence and attribution: speak in people's terms ("Because you read mysteries", "Good time to buy"), not percentages; hide low-confidence proactive suggestions.

<!-- HIG: generative-ai, machine-learning -->

## Going full screen

Full rules: `references/navigation-and-structure.md`, Going full screen and hiding the status bar. Summary:

- Offer it for games, media and focused tasks; keep essential controls reachable; let people leave when they choose.
- Hide bars while content is the focus; bring them back on tap or swipe down.
- Home indicator auto-hides; keep one swipe to exit. Only if accidental exits occur (games), defer the bottom edge so two swipes are needed: UIKit `preferredScreenEdgesDeferringSystemGestures`, SwiftUI `.defersSystemGestures(on:)` (iOS 16). Hide the indicator with `persistentSystemOverlays(.hidden)` or `prefersHomeIndicatorAutoHidden`.
- iPad: keep the Dock revealable, except in games.
- Pause automatically when people switch away; resume where they left off.

<!-- HIG: going-full-screen -->

## Undo and redo

Full rules: `references/input-and-system.md`, Undo and redo on iOS. Summary:

- System triggers: **shake** on iPhone (`applicationSupportsShakeToEdit`), **three-finger swipe** left to undo and right to redo, ⌘Z and ⇧⌘Z on iPad keyboards and in the iPadOS 26 Edit menu. Don't redefine these gestures.
- Name the action with one or two words after the system's "Undo "/"Redo " prefix ("Undo Name", "Redo Address Change"): `UndoManager.setActionName(_:)`, from SwiftUI `@Environment(\.undoManager)`.
- Show the result: scroll to and highlight restored content that is off screen. Allow many levels; consider undoing a batch of related changes at once.
- Dedicated Undo/Redo buttons only when undo is central (drawing, editing): in the toolbar with the standard symbols.

<!-- HIG: undo-and-redo -->
