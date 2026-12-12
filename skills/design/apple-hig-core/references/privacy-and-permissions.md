# Privacy and permissions

Principles for requesting access, writing purpose strings, protecting data and handling tracking on every Apple platform. Platform skills add distribution and sandbox rules.

## Contents
- [Requesting access](#requesting-access)
- [Purpose strings and pre-permission views](#purpose-strings-and-pre-permission-views)
- [Tracking](#tracking)
- [Location button](#location-button)
- [Protecting data](#protecting-data)

## Requesting access
<!-- HIG: privacy, onboarding -->
- **Request only what a feature needs, and ask only when the feature is used.** Ask at launch only if the app can't function without the permission (a navigation app asking for location is understood). Make each request as narrow as possible. Asking early or for more than needed erodes trust.
- If a prerequisite permission fits onboarding, ask there and show the benefit; otherwise ask when people first reach the feature that needs it.
- Protected items include personal data (location, health, financial, contacts), user content (mail, messages, calendars, photos, audio, video, home data), protected resources (Bluetooth, local network, Wi-Fi, home automation), the camera and microphone, and the advertising identifier. Apps in visionOS Full Spaces also need permission for ARKit data such as hand tracking.
- People review and change each choice later in the system's privacy settings, so never assume a past "yes".
- Be transparent about what you collect and why. Respect system features such as Hide My Email and Mail Privacy Protection. Disclose practices in App Store Connect privacy details.
- Process data on the device when possible (on iOS, the Neural Engine and Core ML models) instead of round trips to a server.
- Adopt system privacy protections (for example CloudKit encryption for more data types).

## Purpose strings and pre-permission views
<!-- HIG: privacy -->
- **Purpose string** (Info.plist usage description, the `NS…UsageDescription` keys, shown in the system alert): one short, complete, active sentence in sentence case with a period that says how and why. Good: "The app records during the night to detect snoring sounds." Bad: "Microphone access is needed for a better experience." (passive, vague). Bad: "Turn on microphone access." (imperative, no reason).
- **Pre-permission view** (optional, only when context alone doesn't explain the request): one button only, titled "Continue" or "Next", never "Allow". It must lead to the system alert, with no Cancel or Close that skips it unless legal consent requires one.

## Tracking
<!-- HIG: privacy -->
- Show the system App Tracking Transparency alert before collecting any tracking data, including at launch.
- Never put an incentive, a fake request, a picture of the alert, or arrows pointing at "Allow" in front of it. App Review rejects these, and people who tap quickly may be misled.

## Location button
<!-- HIG: privacy -->
- iOS/iPadOS (and watchOS): Core Location offers a location button for one-time access at the moment a task needs it, such as attaching a location or finding a store. The first tap shows a standard alert; later taps just grant one-time access. It acts like "Allow Once" when no authorization exists and does not change an existing "While Using" grant.
- You may choose its system title ("Current Location", "Share My Current Location"), filled or outlined glyph, background and content colors, and corner radius. Nothing else is customizable. Low contrast or too much translucency makes the system withhold location when it's tapped.
- Mac: the button is not available on macOS.

## Protecting data
<!-- HIG: privacy -->
- Avoid relying on passwords alone. Prefer passkeys, Sign in with Apple or Password AutoFill over custom authentication, and add two-factor authentication if you keep passwords.
- Store sensitive information in the **Keychain**, never in plaintext files, even with restrictive file permissions.
- Don't invent custom authentication schemes; use the system's.
- iOS/iPadOS and Mac differ only in surrounding rules: Mac adds Developer ID signing, App Sandbox and fast user switching (see the platform skill).
