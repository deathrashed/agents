---
name: rd-design-system
description: Build, document, or audit shared design systems for web and native apps. Use to extract design tokens from an existing codebase, establish foundations for a new product, resolve styling drift across screens, prepare a redesign baseline, or review a styling PR that affects shared components, themes, or tokens. Produce an evidence-backed audit, a design-system proposal with a preview, or an actionable review of generic visual patterns.
metadata:
  origin: ECC
---

# Design system

Make shared visual decisions explicit and repeatable. For isolated spacing, alignment, or interaction polish, use `make-interfaces-feel-better` if available. Use this skill when the decision should carry across components, screens, or themes.

## Choose the deliverable

| Request | Deliverable |
| --- | --- |
| Generate or consolidate a system | Document the foundations and component rules, produce or update tokens and a preview, and identify a representative first adoption slice. |
| Audit consistency or review a styling PR | Report scoped findings with evidence and fixes. Use the rubric for a broad audit or when the user requests scores. In a PR review, focus on changed behavior and affected consumers. |
| Check for generic or AI-looking styling | Explain which choices weaken hierarchy, usability, or product identity. Suggest targeted alternatives grounded in the product. |

For review-only requests, return findings without changing product files. When implementation is requested, apply the chosen rules through the existing theme and component entry points.

## Establish the baseline

1. Identify the product's audience, primary workflows, intended density, platforms, and supported themes. Look for existing design docs, theme or token entry points, shared components, and existing previews. Trace where those values reach real screens.
2. Sample representative surfaces such as a dense working view, a form, and an overlay. Include relevant narrow layouts, themes, and interaction states. For each finding, record the route or component, state, and source location when available. A screenshot supports visual observations. Interaction evidence requires a running interface. If only source is available, mark runtime behavior as unverified.
3. Inventory the in-scope color, type, spacing, radius, border, elevation, motion, and layout values. Separate declared tokens from values observed in use. Check cascade, theme overrides, and computed values where relevant. Mark frequency as sampled unless the inventory is exhaustive.
4. Compare equivalent roles across consumers. Track confirmed drift, intentional exceptions, and proposed changes separately. A common raw value may serve several roles. Distinct values may be valid for the same role across themes, density modes, or platforms.

## Generate or consolidate

- **Choose one authoritative source.** Extend the project's current token format and toolchain. For a new web system without a convention, use `design-tokens.json` as the canonical source and emit `design-tokens.css` from it. Preserve existing artifact names and output formats where callers depend on them. For native interfaces, map roles to the existing theme API and toolkit units.
- **Name tokens by role.** Keep raw palette and scale values as primitives when useful. Map semantic roles such as `color.text.primary`, `color.surface.raised`, and `color.focus.ring` to theme values. Add component tokens when a component needs an independently maintained shared decision. When a dark theme needs a different border, override the semantic role at the theme level if its consumers should move together. Give an exception a narrower owner when its requirements differ.
- **Resolve differences with evidence.** Use context and repeated use to choose a starting scale. Check spacing against actual content density, text roles against long copy and zoom, and foreground/background pairs in their real theme and states. Preserve deliberate local values such as illustration sizes and third-party integration details. Use outside references when they answer a specific design question, and record the relevant principle and source.
- **Document how to use it.** Create or update `DESIGN.md` or the existing design guide. Cover product intent, token roles, theme and density rules, component variants and states, permitted exceptions, and where to make future changes. Give rationale for decisions that affect multiple consumers.
- **Preview representative use.** Reuse an existing catalog or preview when available. For a standalone web deliverable, create `design-preview.html` that runs locally without external dependencies, shows token roles and representative components, and can switch between supported themes. Include relevant focus, disabled, error, and loading states. Have the preview read the generated styles or embed values generated from the same source when it needs to travel as a single file. Label static state examples and any differences from production components.

### Roll out and verify

Start with one representative workflow or component family. Map old values to semantic roles in context, then check callers and theme overrides before widening adoption. If a shared token name or value is already consumed elsewhere, trace its consumers and include a migration or compatibility step where needed. Keep exceptions with the component or theme that owns them.

Check that token references resolve, theme overrides cover the required roles, and generated outputs agree with the source. Render the preview and, when actual components changed, open the affected product routes through their normal entry points. Compare equivalent before and after states. Verify keyboard focus, meaningful contrast, narrow layouts, and long or empty content where the change can affect them. Report which checks ran and which remain open.

## Audit with evidence

Use the following dimensions for a broad audit. Choose among the anchors and interpolate when the evidence supports it. Use **N/A** for an intentionally unsupported capability and **unverified** when there is insufficient evidence. For example, a light-only product can have dark mode marked N/A, while a supported but inaccessible dark theme is unverified. If reporting an aggregate, give the denominator and sample scope.

| Score | Evidence in the sampled scope |
| --- | --- |
| 0 | Missing or broadly broken where required |
| 2 | Recurring serious problems impede intended use |
| 5 | Usable in common cases with substantial inconsistency or gaps |
| 8 | Consistent in sampled use with isolated issues |
| 10 | Consistent across sampled screens and applicable states, with verification evidence |

| Dimension | What to inspect |
| --- | --- |
| Color | Role reuse, exceptions, and semantic status cues |
| Typography | Roles, readable hierarchy, wrapping, and legibility |
| Spacing | Rhythm within and between groups at the intended density |
| Components | Shared variants, states, and styling drift among consumers |
| Responsive layout | Reflow, zoom, overflow, and long content |
| Dark mode | Surface hierarchy and complete state coverage in the dark theme |
| Motion | Clear purpose, interruption, and reduced-motion behavior |
| Accessibility | Measured contrast, labels, keyboard operation, visible focus, and targets |
| Information density | Primary action prominence, scanability, and room for real data |
| Polish | Stable geometry and clear hover, press, loading, empty, and error states |

Report findings in user-impact order. For each, give the affected surface and state, evidence and a source location where available, the consequence, the smallest shared fix, and how to verify it. Group repeated symptoms by their shared cause. Keep proposed token changes distinct from observed results.

## Assess generic patterns

Treat gradients, glass effects, large radii, repeated pill labels, stock imagery, and motion as prompts to inspect the result. Flag a pattern when you can show its cost. For example, translucent panels can make control contrast depend on the content behind them, and repeated pill labels can make unrelated metadata look actionable. Identify the surface and user task, explain the cost, and suggest an alternative consistent with the product's existing visual language. Photographs, gradients, and decorative motion can be appropriate when they support that language and leave the primary content easy to use.
