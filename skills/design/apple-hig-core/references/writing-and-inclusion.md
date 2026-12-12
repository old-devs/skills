# Writing, capitalization and inclusion

Wording rules for UI text on every Apple platform: voice, tone, labels, errors, empty states, capitalization principles, inclusive language and right-to-left layout. Platform skills add the platform's own capitalization table and input words.

## Contents
- [Voice and tone](#voice-and-tone)
- [Capitalization and punctuation](#capitalization-and-punctuation)
- [Inclusion](#inclusion)
- [Right-to-left](#right-to-left)

## Voice and tone
<!-- HIG: writing -->
- Pick one voice and a fixed glossary of terms, and keep them consistent. Adapt the tone to the situation: plain and direct for errors, warm for achievements. Keep copy short and read it aloud.
- **Be action-oriented:** label buttons with verbs. For example, use "Send", not "Let's do it!". Write descriptive link text instead of "Click here".
- **Name gestures for the device.** Describe input in the words of the platform people use. Mac: click, choose, press. iOS/iPadOS: tap. A label that says "tap" on a Mac, or "click" on a phone, reads as a port.
- **Pronouns:** address people as *you*. Use *my*/*your* sparingly ("Favorites", not "Your Favorites"), and consistently when used. Don't call people "the user". **Avoid *we*:** write "Unable to load content", not "We're having trouble…".
- **Errors:** prevent them first. When you show one, put it next to the problem, don't blame the person, and say how to fix it: "Choose a password with at least 8 characters", not "Invalid password". No "Oops!".
- **Empty states:** say what to do next and offer a button. Don't hide crucial information there, because empty states go away.
- **Settings labels:** describe what the *on* state does. Link directly to the relevant setting rather than describing where it is.
- **Text fields:** label each one and use placeholder hints ("name@example.com"). Show errors beside the field.
- **Multistep flows:** start with "Get Started", move on with "Continue" or "Next" (pick one and stick to it), and finish with "Done".
- Put the most important information first on each screen, and split several ideas across screens.
- Pick the delivery by urgency: inline text for passive status, an alert only for something that needs a decision (see `states-and-feedback.md`).
- Small screens need brevity (iPhone, Watch). Large shared screens (TV) are seen by several people, so avoid personal details there.
- Write inclusively: plain words, no jargon unless defined, no idioms, little humor (it doesn't translate), no unnecessary gender.

## Capitalization and punctuation
<!-- HIG: writing, buttons, menus, alerts -->
- Choose one capitalization style for the app and apply it consistently. Title case reads formal, sentence case reads friendly. Component rules (buttons, menus, alerts, column headings) are set per platform and win over a general preference.
- **Ellipsis (…)**: append to a menu item or button that needs more input before it can complete, such as one that opens a dialog, window or panel: "Save As…", "Print…", "Edit…". Use the single ellipsis character, not three periods.
- **Alert buttons**: use specific verbs ("Delete", "Erase"). Use "OK" only in purely informational alerts, and never "Yes" or "No". Always label the cancel button "Cancel".
- Body copy that is a full sentence (alert text, notifications, purpose strings, help text) takes sentence case and ends with a period.

## Inclusion
<!-- HIG: inclusion -->
- Address people as *you*. Reserve *we*/*our* for the company. Define technical terms and replace idioms with plain words.
- Avoid gendered copy ("Subscribers can post recipes", not "his or her"). Use non-gendered figures (`person`, `person.3`, `figure.*` symbols). Ask for gender only when required, and then offer options like nonbinary, self-identify and decline to state.
- Show a diversity of people and relatable settings, and avoid stereotypes. Security questions shouldn't assume life experiences such as college or a car.
- Remember that disability is a spectrum and can be temporary or situational. Write people-first, and avoid images and phrases that exclude people with disabilities.
- Prefer familiar, consistent interactions that everyone can perceive, whatever senses they use.
- Internationalize from the start: locale formats for dates, numbers and currency, translated resources. Check what colors mean in each locale.
- Voice and Siri responses follow the same rules: avoid pronouns you don't need ("Who should I send it to?", not "What's his or her name?").

## Right-to-left
<!-- HIG: right-to-left, inclusion -->
- System components flip automatically. Use leading/trailing constraints (never left/right) and `.environment(\.layoutDirection)` previews to check.
- Text: 1- and 2-line blocks follow the interface direction. **Paragraphs of 3 or more lines align by their own language.** Every item in a list shares one alignment.
- Numbers: never reverse the digits within a number. Do reverse sequences that show progress or order (rating scales, slider labels). Arabic may use Western or Eastern Arabic numerals depending on region.
- **Flip** sliders and progress bars along with their end-cap icons, back/forward and next/previous controls, icons that represent text or reading direction, and icons that show forward/backward motion (speaker waves).
- **Don't flip** controls that point to a real direction or screen area, photos and illustrations (make a new version if meaning depends on direction), logos, universal marks like the checkmark, real-world objects like clocks, or right-handed tools.
- Flip complex icons component by component. Slashes stay as `\`. Move badges if balance or meaning requires it, and keep tools in their handed orientation.
- Next to all-caps Latin text, Arabic and Hebrew look small. Increase them by about **2 pt** to balance.
- Use SF Symbols' RTL and localized variants. Set the directionality of custom symbols. Provide RTL versions of text-like glyphs.
