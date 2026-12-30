---
name: cortext-component-scaffold
description: "Use when creating, updating, or evaluating Cortext ecosystem component repositories such as cortext1 modules, kinflow, foreman, memory, tool, eval, or interoperable agent services. Applies the Cortext repo standard incrementally: create only what is required now, and add specs/docs/contracts, public protocols, adapter boundaries, contract tests, and the canonical component template as the component needs them."
metadata:
  short-description: Scaffold Cortext component repos
---

# Cortext Component Scaffold

Use this skill when the user asks to create, ratify, update, or assess a Cortext component repo or reusable module.

## Source of Truth

The canonical templates are maintained in `calebini/cortext-repo-templates`.
Locate its local checkout by repository name rather than assuming a user-specific
path. The older `cortext-component-template` and `cortext-mobile-app-template`
folders are legacy sources, not the place to update shared conventions.

```txt
cortext-repo-templates/
  base/                 common working conventions and tracking starters
  profiles/component/   Python component content
  profiles/go/          minimal Go command and engineering guidance
  profiles/mobile/      mobile content and platform profiles
  scripts/scaffold.py   shared generator
```

Generate with `python3 scripts/scaffold.py component SLUG DESTINATION`,
`python3 scripts/scaffold.py go SLUG DESTINATION`, or
`python3 scripts/scaffold.py mobile SLUG DESTINATION --platform ios-swift`
(also `android-kotlin` or `cross-platform`). Read the template README for current Git initialization and optional publishing
options before generating. Publishing requires user authorization. Go module
initialization uses native Go tooling; mobile native projects use platform tooling.
Keep shared policy in `base/`; generated repositories receive versioned snapshots
and are not retrofitted automatically. Shared tracking uses a future-work roadmap,
durable evolving implementation plan, separate decision records, and transient
handoffs. The template's `base/docs/work-tracking.md` defines the convention.

If working in a repo created from the template, read `AGENTS.md` and `specs/repo-standard.md` first.

## Standard

- `README.md` is orientation.
- `specs/HLD.md` is the authoritative design entry point.
- `specs/` is normative human-readable design and compatibility promises.
- `contracts/` is machine-readable public agreements.
- `docs/` is explanatory, operational, and developer help.
- `examples/` is working demonstrations.
- `tests/` is executable expectations.
- `src/<package>/protocols/` contains public importable interfaces.

## Git Identity

Use the configured Git identity and follow existing repository guidance. Do not set
personal identity defaults. Commit and publish only within user authorization.

## Buildout Principle

Default to the smallest repo shape that honestly supports the current task.

Create files and directories on an as-needed basis:

- Always include orientation and the current source of truth.
- Add `specs/` when there are normative design or compatibility promises.
- Add `contracts/` only when there are machine-readable public agreements.
- Add `docs/` only when explanatory, operational, or developer help is needed beyond the README.
- Add `examples/` only when there is or will be a runnable demonstration.
- Add `tests/` only when there are executable expectations to place there.
- Add `src/<package>/protocols/` only when public importable interfaces exist.
- Add `core/`, `adapters/`, `services/`, and `models/` only as implementation boundaries become real.
- For seed-stage repos without a real test suite or build step, consider adding a tiny dependency-free
  `scripts/verify_repo.py` that checks repo shape, source-of-truth paths, required docs/spec files,
  and any obvious artifact markers. Treat it as a structure/handoff sanity check, not a substitute
  for behavior tests.

Do not create empty architecture just because the full standard lists it. Prefer placeholders only when they prevent immediate confusion, such as a `.gitkeep` for a required output directory.

## Python Component Layout

```txt
specs/
  overview.md
  architecture.md
  interfaces.md
  lifecycle.md
  invariants.md
  config.md
  compatibility.md
  decisions/
contracts/
  schemas/
  events/
  api/
docs/
  getting-started.md
  development.md
  testing.md
  operations.md
  troubleshooting.md
  examples.md
src/<package>/
  core/
  protocols/
  adapters/
  services/
  models/
tests/
  unit/
  integration/
  contract/
examples/
scripts/
```

This layout and the Python dependency rules below apply to the component profile;
follow the selected Go or mobile profile for its layout and required gates.

Use this full layout when the component already has public interfaces, cross-repo compatibility promises, contract schemas, or a multi-boundary implementation. Otherwise, grow toward it as needed.

## Dependency Rules

- Keep `core/` pure and independent of adapters.
- Put external service, database, filesystem, network, and vendor coupling in `adapters/`.
- Put orchestration in `services/`.
- Put stable public Python interfaces in `protocols/`.
- Put JSON Schema, OpenAPI, event schemas, and compatibility fixtures in `contracts/`.
- Cross-repo compatibility changes require `specs/compatibility.md`, relevant `contracts/`, and `tests/contract/` updates.

## Workflow

When creating a new component:

1. Inspect the request and classify the maturity level: seed spec, local tool, package, or cross-repo component.
2. Copy/generate from the canonical template only when the full component shape is warranted.
3. Otherwise create the minimal subset needed now, preserving the standard's authority boundaries.
4. Replace `{{component_slug}}`, `{{package_name}}`, and `{{Component Name}}` wherever template material is used.
5. Fill only the normative specs needed to define current ownership and boundaries.
6. Add contract placeholders only for intended cross-repo or machine-readable interfaces.
7. Keep docs practical; do not move design authority out of `specs/`.
8. If no real tests exist yet, add or update a repo verifier only when it can encode useful
   invariants without introducing dependencies or pretending to test behavior.

When reviewing an existing component:

1. Check whether the docs/specs/contracts split is respected.
2. Check dependency direction: `core` must not depend on `adapters`.
3. Check whether a seed-stage verifier exists when there is no stronger local gate, and whether it
   still matches the repo's actual source-of-truth paths.
4. Check whether public promises have contract tests.
5. Recommend changes in terms of the standard.
