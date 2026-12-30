---
name: cortext-context-audit
description: Assess a Cortext1 repository’s agent instructions, product guidance, and executable checks, or compare completed assessments using a common scorecard. Use for an explicit assessment request. Ordinary feature work and implementation follow-ups are separate tasks.
---

# Cortext context audit

Assess one named checkout, defaulting to the current repository. For a comparison request, use the existing cards and the comparison procedure below. Audit additional repositories only when named or requested.

## Preserve the application

Treat the checkout, index, history, backlog, CI settings, databases, and running services as read-only. Include pre-existing uncommitted and relevant untracked work. Read local instructions before selecting probes. Inspect commands and their transitive setup before running them. Run executable probes in a disposable copy that includes the relevant working-tree files. Exclude credentials, private stores and live configuration. Use scratch databases, caches, fake endpoints, and local dependencies. Keep output and subprocess writes outside the original checkout. If a probe requires a real service, a credential, a network install, or an external reviewer, record the limit or seek separate authorization. Permission to assess grants no permission to implement findings.

## Assess

1. **Orient.** Identify users, maturity, supported workflows, the problem the product solves and why someone would choose it. Trace one representative user journey. Distinguish shipping behavior, proposed design and documented deployment. Retain the passages that communicate the product’s appeal, including useful examples.
2. **Inventory.** List authored agent-facing instructions, nested rules, local skills, README, design/specs/ADRs, runbooks, contributor and workflow guidance. Include other formats carrying equivalent guidance. Record repo-relative path, bytes, audience, purpose, and exposure (default, on demand, historical or unknown). Identify the applicable scope of nested rules. Count unique source paths once. Report generated duplicates, external skills and archives separately. Where local history is authorized and available, distinguish returned source text, supplied prompt material, mere path mentions and tool/test reads. Report the observation window and matching limits. Absence of a trace establishes only “no observed read.”
3. **Assess passages.** Give a path, line/section, exact claim, class, disposition, counterpart or proposed check, and user impact for each candidate change. Classify as **restates machine fact**, **mechanically testable**, **judgment or authority**, or **product or operational context**. Split mixed claims. Distinguish an existing independent witness from a possible future check. Distinguish shortening default context, moving to on-demand guidance, and deletion. Label any automated classification and spot-check a disclosed sample before relying on its counts.
4. **Probe the claims.** Compare normal local and CI entry points for the relevant test styles and suites. Record discovered, passed, failed, errored, skipped, and omitted cases wherever observable. Use a known-bad input or in-memory change and a passing control to check whether a real behavior gate catches the error. A heading or syntax check proves only what it inspects. Select realistic user questions, including a choice between valid alternatives. Fix the expected answers, method and inputs before testing **code/types/contracts alone** and **the same evidence plus selected prose**. Record successes, misses, abstentions, and the passages that changed the result. Name the method accurately (manual lookup, lexical retrieval, or model trial). Keep checks proportionate to the maturity and actually supported interfaces.
5. **Decide.** Compare specific findings with the current canonical `cortext-repo-templates` base and relevant profile if locally available. Identify the owner of each possible change: component, profile, or shared base. For a proposed template change, name the mistake a generated component would make and a test that would catch it. Respect deliberate profile differences, explicit deferrals, and historical decision provenance.

## Deliver

Use [the v1 scorecard](references/scorecard-v1.md) for every assessment. Include a short verdict, the inventory, a prioritized passage table, empirical results and limitations, a **keep** list, and up to three independently verifiable next changes. Zero recommendations is valid. Provide a report plus a validated machine-readable card so other components can be compared later.

Use the user's external output location if given. Otherwise use a fresh per-run folder under the workspace's existing `outputs/cortext-assessments/` when available outside all repository worktrees, or a fresh system temporary directory. Give the user the actual artifact paths and identify temporary results. For a strictly no-file request, return the report and card inline. Never overwrite an earlier run.

Use `scripts/scorecard.py new REPO` to print a blank card initialized with checkout metadata. Fill it using the rubric, then run `scripts/scorecard.py validate CARD.json`. Invoke these commands with Python 3 and resolve the script path from this skill directory. For comparisons, run `scripts/scorecard.py compare CARD1.json CARD2.json ...` for one CSV row per run. Compare matched dimensions and read the accompanying evidence before explaining differences. Report incomparable scopes or methods and avoid an overall league table.
