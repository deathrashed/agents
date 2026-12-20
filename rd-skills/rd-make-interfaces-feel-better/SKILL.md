---
name: rd-make-interfaces-feel-better
description: Build, review, and polish web or native graphical interfaces. Use when a UI feels cramped, flat, generic, jumpy, or unfinished, or when refining controls, cards, lists, dashboards, forms, or navigation. Diagnose specific issues with spacing, typography, icons, surfaces, wrapping, motion, hit areas, and interaction states, then verify the affected behavior.
metadata:
  origin: community
---

# Make Interfaces Feel Better

Improve the details that make a screen easier to read, operate, and predict. Preserve the requested scope, the product's visual language, and the density its users rely on.

Adapted from community PR #1659 by `linus707`.

## Start with the screen

1. Inspect the affected screen or component in its normal context. Use a running build when available. A screenshot can establish alignment and hierarchy. Inspect the implementation or interact with the UI to assess behavior.
2. Describe what feels wrong in observable terms. For example, a row changes height on hover, the amount jumps as it updates, or keyboard focus disappears when a menu closes.
3. Fix blocked actions and unclear feedback first, then layout shifts and readability, then cosmetic details. Reuse existing components, spacing and color tokens, typography roles, and platform conventions. Apply the fix in the shared component when its callers need the same behavior, and check representative callers.
4. Use the matching guidance below, then verify the original symptom and the affected states. For review-only requests, propose concrete changes without editing.

## Layout, type, and surfaces

| Symptom | Adjustment |
| --- | --- |
| Related elements look disconnected | Use shorter gaps within a group than between groups. Align repeated labels, values, and actions to consistent edges or text baselines. Adjust local spacing before changing overall density. |
| Nested corners look pinched | For close, evenly inset rounded surfaces, start with `outer radius ≈ inner radius + inset`, measured from the visible outside edge to the inner surface. Check the rendered corner. Widely separated surfaces can use independent radii. |
| An icon looks off-center | Start with the shared icon box and stroke weight. Correct the glyph's drawing or offset it slightly inside the box. Keep the control's footprint and hit area in place. |
| Surfaces run together | Use a border or surface tone for separation and a shadow for elevation. Keep shadows subtle and use a clear edge where dark themes or high-contrast modes make the shadow hard to see. Give focus its own visible indicator. |
| Headings or captions break awkwardly | On the web, try `text-wrap: balance` on short headings and `text-wrap: pretty` on compact prose where supported. Check narrow widths and long translations. Allow necessary wrapping or reflow. When a layout requires truncation, give users a way to read meaningful clipped text with their input method. |
| Updating numbers make neighboring content move | Use tabular numerals where the font supports them (`font-variant-numeric: tabular-nums` on the web). Align comparable numeric values and reserve room for expected digit counts, signs, and units. Tabular widths alone cannot prevent movement when character count changes. |
| Image edges disappear into the surface | Add a scoped, inset neutral outline where the edge needs definition. Use the component's active theme tokens and check that the outline follows rounded corners. |

Use the project's established font rendering. On macOS, font smoothing overrides can change perceived weight and legibility. Compare them at the actual text size before adopting any change.

## Controls and feedback

- **Semantics and focus.** Use the platform's button, link, input, and toggle primitives where possible. Name icon-only controls and expose selected, expanded, or busy state through the appropriate accessibility API. Keep keyboard focus visible, including inside scroll containers and over contrasting surfaces. When dismissing a menu or dialog, verify focus returns to its trigger or another logical target if the trigger is gone. Pair state colors with a persistent cue such as a checkmark, label, or underline where needed. Check focus and state cues in high-contrast mode where supported.
- **Targets and input.** Keep the visible glyph compact when the surrounding control can supply a larger hit area. Aim for 44 × 44 CSS px on the web for touch-friendly controls where practical and follow the platform's target guidance on native screens. In dense web layouts, check the applicable WCAG 2.2 AA target-size criterion, which generally requires 24 × 24 CSS px or sufficient spacing, with defined exceptions. Prefer control padding. When extending the target outside its box, verify neighboring targets stay independently clickable. Keep essential actions and information available without hover.
- **Interaction states.** Check rest, hover, focus, press, selected, and disabled wherever they apply. Keep these states visually distinct without changing control geometry. Give unavailable actions a reason when the user needs it, placed where keyboard and touch users can reach it.
- **Loading, empty, error, and success.** Keep important controls and content anchored as state changes. Use placeholders where they match expected geometry. Distinguish an empty collection from a filtered list with zero matches. Preserve user input on recoverable errors, explain the next action, and give appropriate accessible feedback for meaningful status changes. During a save, prevent duplicate submission and keep useful context visible.

## Motion

- Use motion to show what entered, moved, or responded. For small web controls, start around 150 ms for feedback and tune by feel in context. A small opacity or translation change can clarify an entrance. Keep exits brief, and add press scaling or icon cross-fades only when they improve feedback. Keep focus and the accessible label tied to the control during an icon swap.
- Use transitions for reversible interactions and keyframes for staged sequences. Name the properties that change and favor `opacity` and `transform` when animating. Avoid `transition: all` and persistent `will-change`. Profile visible stutter before adding a short-lived `will-change` hint.
- Respect the platform's reduced-motion preference. On the web, use `prefers-reduced-motion` to remove nonessential travel, scale, and looping decoration while keeping meaningful state changes immediately perceptible. Check rapid open and close or repeated activation so interrupted motion cannot leave stale content, hidden focus, or an invisible layer catching input.

## Verify and report

- Recheck the original symptom in the affected screen. For layout changes, check a narrow layout or zoomed view with realistic long labels, large values, or missing content. For interaction changes, try keyboard navigation, pointer and touch where relevant, and the affected loading, error, and recovery paths. For visual changes, check the supported themes that affect contrast. For motion changes, try reduced motion as well as repeated interactions.
- Use comparable before/after screenshots when they show the difference. Exercise the control to verify claims about focus, hit areas, and state changes. State which checks were performed and which could not be verified.
- In a review, order actionable findings by user impact and name the affected component or file. For an implementation summary, report changes that were applied. Use a short table when it makes the differences easier to scan.

| Where | Before | Proposed or applied change | Verification |
| --- | --- | --- | --- |
| Results toolbar, clear filters button | Small glyph is difficult to tap and focus is hard to see | Increase control padding and use the existing focus-ring token | Tab to the button and tap near its edges at the narrow layout. Confirm neighboring controls remain separately clickable. |
| Results count | Adjacent label shifts at 99 → 100 | Use tabular numerals and reserve space for the expected count | Observe updates across the digit boundary at normal and narrow widths. |
