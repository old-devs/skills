# Materials and Liquid Glass

Concepts for Liquid Glass and standard materials on every Apple platform: which layer gets which material, glass variants, tint, vibrancy and what to avoid. Platform skills hold the concrete AppKit or UIKit material lists and window behavior.

## Contents
- [Two kinds of material](#two-kinds-of-material)
- [What goes where](#what-goes-where)
- [Liquid Glass rules](#liquid-glass-rules)
- [Liquid Glass color](#liquid-glass-color)
- [Standard materials and vibrancy](#standard-materials-and-vibrancy)

## Two kinds of material
<!-- HIG: materials -->
- **Liquid Glass**: the *functional layer* that floats above content. It holds toolbars, sidebars, popovers, alerts and other controls.
- **Standard materials**: blur, vibrancy and blending. They structure the *content layer* beneath the glass.

## What goes where
<!-- HIG: materials, layout -->

| Layer | Contents | Material |
|---|---|---|
| Functional (glass) | Toolbars and toolbar items, sidebars, popovers, alerts, sheets' controls, prominent buttons | Liquid Glass (system components adopt it automatically) |
| Content | Lists, documents, canvases, app backgrounds, cards | Standard materials or opaque colors, never Liquid Glass |
| Exception | Sliders and toggles in content | Take on glass only *while being manipulated* |

## Liquid Glass rules
<!-- HIG: materials, color, layout -->
- **Keep Liquid Glass out of the content layer.** Glass marks things as interactive. Glass in the content layer muddles the hierarchy.
- **Apply custom glass sparingly.** Use `glassEffect(_:in:)` only on the most important custom controls. Overuse pulls attention away from content. Standard components already get glass.
- **Variants:** `Glass.regular` blurs the backdrop and adjusts its luminosity. It is the default, and you should use it wherever there is text or the backdrop is busy: alerts, sidebars, popovers. `Glass.clear` is highly translucent. Use it only over rich media (photos, video). When the media under clear glass is bright, add a **35% opacity dark dimming layer**. Skip the dimming layer if the content is already dark, or if you use AVKit playback controls, which bring their own.
- Glass looks different under Reduce Transparency, Increase Contrast, and the user's chosen Liquid Glass look. Test all three.
- Small glass elements (toolbars) switch between light and dark based on the content underneath. Their symbols and text stay monochrome: dark over light content, light over dark content. Large glass elements (sidebars) are more opaque so they stay legible.
- **Separate controls from content with glass and scroll edge effects, not with solid or semi-opaque bars** (`scrollEdgeEffectStyle(_:for:)`). Extend full-window background content *under* sidebars, toolbars and inspectors. When a sidebar or inspector would cover an important part of a hero image, use `backgroundExtensionEffect()`. It mirrors and blurs the image under the adjacent panel.

Avoid:
- Glass on cards, list rows, or the window background.
- Solid color bars behind toolbars.
- Tint on every toolbar button.
- Clear glass over plain UI.
- Choosing a material because of its tint.

## Liquid Glass color
<!-- HIG: materials, color -->
- Glass has no color of its own; it picks up the content behind it. You can tint it like stained glass. Reserve tint for the **one** primary action or a status. On a primary action, tint the **background**, not the symbol or text. The system does this for prominent buttons such as Done.
- Never tint several controls in the same bar.
- If the content is colorful, keep toolbar labels monochrome or choose an accent color that stands well apart from the content. In apps that are mostly monochrome, the brand color makes a good accent.
- Make sure the resting state is legible. For example, the top of a scroll view must not put similar colors under the controls.

## Standard materials and vibrancy
<!-- HIG: materials -->
- Pick a material by its **semantic purpose**, not by the color it appears to produce. System settings change how materials look.
- SwiftUI `Material`: `.ultraThin`, `.thin`, `.regular`, `.thick`, through `.background(.regularMaterial)`. Thicker materials are more opaque and give better contrast for text and fine detail. Thinner materials are more translucent and keep context visible.
- **Put vibrant colors on top of materials.** Use system label and fill colors so the system can apply vibrancy. A fixed gray such as `systemGray3` gets lost on a material.
- iOS/iPadOS: Liquid Glass sits on the functional layer, and the four standard materials (ultra-thin, thin, regular as default, thick) remain available for the content layer. Vibrancy has named levels: labels `label` (default), `secondaryLabel`, `tertiaryLabel`, `quaternaryLabel`; fills `fill` (default), `secondaryFill`, `tertiaryFill`; separators have one level. Name order tracks contrast, highest first. Avoid quaternary labels on thin and ultra-thin materials, because the contrast is too low (`UIVibrancyEffectStyle`).
- Mac: materials are chosen by named purpose through `NSVisualEffectView`; the macOS skill lists them.
- visionOS: windows use an unmodifiable system glass; prefer translucency to opaque fills there. Other platforms (tvOS, watchOS) have their own rules in their platform skills.
