# Specialist routing

Use installed specialists when available. Otherwise apply the checks directly. The active profile controls approvals.

## `tdd-guardian`

For observable changes check RED, minimal GREEN and refactoring evidence. For preservation require a passing baseline. Defer mutation checks to PR readiness.

## `ts-enforcer`

Review changed TypeScript against repository strictness settings and typescript-strict when available. Check unsafe interop, unknown input validation, mutation and any escapes.

## `refactor-scan`

After passing tests identify duplicated knowledge, unnecessary abstractions and simplifications. Explain the benefit and preservation evidence for each recommendation.

## `docs-guardian`

Review maintained documentation against current behavior and its audience. Use technical-writing and expectations when available. Identify precise corrections to owned pages.

## `adr`

Record only accepted consequential decisions in the repository decision mechanism. Explain context, alternatives, trade-offs and consequences.

## `learn`

Route durable non-obvious findings to the owning test, code, glossary, policy or guide. Keep temporary progress with the plan.

## `twelve-factor-audit`

Read only. Assess all twelve factors for Node services with applicability, file and line evidence and prioritized remedies. Use twelve-factor if available. Report in chat unless a file is requested.

## `use-case-data-patterns`

Read only. Trace actor, trigger, policy, domain logic, persistence, effects and observable result. Label inference separately from evidence and cite material gaps.

## `progress-guardian`

Track significant work through the repository plan or a temporary plans/ fallback. Respect active approval policy. Verify acceptance and route learning before owner-defined closure.

## Review and delivery

Use one trunk-based PR per independent slice. For a stack compare each layer with its immediate parent. Run applicable tests, lint, type checks and build. At readiness assess mutation survivors once per boundary where meaningful and document alternate evidence otherwise. Use the panel-review skill if installed. Confirm acceptance before closing the plan.

Keep the original use-case-data-patterns source notes with the historical implementation. The earlier published-history permission question remains unresolved. These short role templates are independently summarized from the supplied catalog.
