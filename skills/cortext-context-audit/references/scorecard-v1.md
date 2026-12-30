# Scorecard v1

The wire identifier is `cortext-context-audit/v1`. Every card uses all six dimensions and the same metric keys. Preserve the version’s definitions across runs. Introduce a new version for incompatible changes.

## Status and evidence

Use **supported** when the scoped evidence meets the criterion below. Use **gap** for a demonstrated contradiction, omission, or failure. Use **mixed** when both supporting evidence and a concrete gap exist within the stated scope. Use **unknown** for insufficient evidence, including unrun probes. Use **not_applicable** when the criterion has no counterpart at this project stage, with a reason. Missing tools or telemetry mean unknown. Status is categorical. Each dimension needs a concise basis and a checkable source locator, probe result, or specific reason it could not be measured.

| Fixed key | What earns supported within the reported scope |
|---|---|
| product_orientation | Cited guidance lets a new reader identify the intended user, the problem, the practical benefit, and a representative supported journey. For a library or service, the reader may be an integrating developer. |
| intent_routing | On the predeclared task probes, the guidance selects the intended operation and the relevant boundary. Record misses even when most choices succeed. |
| source_agreement | Checked claims match their versioned authority and scope. Check current status or a public surface where possible. Record whether a discrepancy concerns runtime, ratification, or deployment. |
| test_discovery | On a named test surface, compare actual collection/execution with the intended cases under local and CI commands. Identify skip reasons and show whether missing styles or suites would be visible. A reasoned, intended skip can be consistent with supported. Workflow text alone leaves execution unknown. |
| behavior_gate | A named executable gate accepts its control and rejects a specific wrong behavior for the expected reason. Include the entry point, changed input or behavior and both outcomes. |
| operational_authority | Guidance identifies who may approve the sampled action, what constitutes evidence, and which environment or system owns it. Check consistency with applicable local configuration or a safe refusal path where available. A policy statement can establish intended ownership; it cannot attest that production enforces it. |

## Fixed metrics

Use integer counts and actual file bytes. A JSON `null` means unmeasured or inapplicable. Use zero only for an observed empty result. Record the measurement scope in the four `basis` entries even when the value is unknown.

- **inventory** — `documents` and `document_bytes` count unique authored paths in the primary inventory. `default_bytes` counts those source bytes supplied by default for one stated invocation context. If loading or truncation is unknown, use null. Exclude archives, generated copies and global skills from all three metrics.
- **history** — `files_observed_read` counts distinct primary inventory files with evidence of a prior agent read. Exclude this audit. Give the trace window, participating clients, match rule, and limits. State separately how many were supplied automatically or named in a bundle if known.
- **tests** — `local_collected`, `ci_collected`, `ci_skipped`, `ci_omitted` refer to the same named suite, revision and unit. Count distinct executable cases (including parameter expansions) for that test runner. An omitted case is intended for CI but absent from collection. A skip is a collected case explicitly reported skipped. Count omissions only with an independent expected-case list or justified baseline. Set `ci_source` to `hosted`, `reproduced` (CI command run locally), `config_only`, or `unknown`. Only hosted or reproduced execution can supply numeric CI results. Record platform/dependency differences, passes, errors and failures in the report. If the stack does not expose comparable case counts, use null and describe its native checks.
- **questions** — `paired_questions`, `baseline_correct`, `with_prose_correct` refer to identical prompts, gold answers and scoring. Count abstentions as misses for this metric and show them explicitly in the report. Provide the task mix, evidence selected, method and added bytes. With no paired trial, use null for all three.

## Comparing runs

Use the repository name, revision, working-tree state, assessment date, and profile to identify each run. Include working-tree differences relevant to the probes in `scope`; a dirty checkout can differ from another run at the same commit. The CSV exporter keeps fixed column order and leaves unknown numeric cells empty. Use the card’s evidence to explain differences. Compare question accuracy only for sufficiently similar questions and scoring. Never infer developer productivity, model token cost, or safety from byte counts, pass counts, or absent reads.
