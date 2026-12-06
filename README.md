# Cortext Repository Templates

A shared base for Cortext working conventions, composed with Python component, Go
or mobile starter files. Generated repositories receive an independent snapshot; this tool
never updates an existing project automatically.

## Generate a repository

Requires Python 3.11 or newer. By default the scaffold uses Git 2.28+ and your
configured commit identity to create a local repository on `main`. Its first
commit contains the generated starter, including ignore rules and template
provenance. This works offline.

```sh
python3 scripts/scaffold.py component my-service ../my-service --display-name "My Service"
python3 scripts/scaffold.py go my-backend ../my-backend --display-name "My Backend"
python3 scripts/scaffold.py mobile my-app ../my-app --platform ios-swift --display-name "My App"
python3 scripts/scaffold.py mobile my-app ../my-app --platform android-kotlin
python3 scripts/scaffold.py mobile my-app ../my-app --platform cross-platform
```

To create and publish a new **private** GitHub repository in the same operation,
supply its owner and name. This option requires an authenticated GitHub CLI on
github.com with permission to create the repository and Git credentials for pushing.

```sh
python3 scripts/scaffold.py component my-service ../my-service --github-private OWNER/my-service
```

The scaffold creates an empty private repository, verifies the owner, name,
visibility and empty state, then pushes the captured baseline and configures
`main` to track `origin/main`. A name collision stops publication. If the remote
step fails, the local commit is ready to use. Run `git status -sb` and
`git remote -v` in the generated project, and inspect the named repository on
GitHub before retrying the failed step. If creation succeeded but pushing failed,
verify the remote is still private and empty before pushing the baseline.
For a files-only export, pass `--no-git`. This mode needs only Python.

The destination must be absent or empty. Mobile profiles provide platform guidance
and directories; generate Xcode, Gradle or framework projects using native tooling.
Go output is a minimal command starter: install the release in `.go-version`, then
run `go mod init` with the real repository import path and commit `go.mod` before CI.
The generator never invokes Go or fetches dependencies. See the generated
`docs/development.md` for commands and toolchain policy. `--package-name` applies
only to the Python component profile; `--platform` applies only to mobile.

## Ownership

- `base/` owns common agent guidance, work tracking, roadmap and implementation-plan
  starters. Update shared conventions here once.
- `profiles/component/` owns the Python component layout, tools and specifications.
- `profiles/go/` owns minimal Go source, package/module guidance, toolchain policy
  and Go checks. Service runtime and application behavior remain project-specific.
- `profiles/mobile/` owns mobile lifecycle, privacy, accessibility, release guidance
  and selectable platform profiles.
- `scripts/scaffold.py` composes base files with the selected profile. Base files
  cannot be overridden silently. Agent instructions are composed explicitly.

Work tracking separates future work in the roadmap, durable incremental execution
in the implementation plan, durable choices in decision records, and transient
handoff context. See [the shared convention](base/docs/work-tracking.md).

Each generated repo records version, profile, platform and source-content digest
in `.cortext-template.json`. It contains no source installation paths or host data.
Existing repositories adopt later template changes deliberately.

## Workflow artifacts

All profiles use README for context and guidance, AGENTS for agent ground rules,
`specs/HLD.md` as the authoritative design entry point, `docs/implementation-plan.md`
for current delivery and linked handoffs, and `docs/roadmap.md` for future ideas.
Supporting specs hold detailed promises without duplicating the HLD. Mobile retains
its required lifecycle, privacy, testing, accessibility, compatibility and release specs.

### Adopting version 0.2.0

Existing repositories are not updated automatically. To adopt this workflow:

1. Rename `docs/backlog.md` to `docs/roadmap.md`, preserving ideas and updating links.
2. Add `specs/HLD.md` as a design entry point, summarizing and linking existing specs.
   Keep established detailed promises and all required mobile specifications intact.
3. Update README navigation, agent guidance and work-tracking conventions. Keep current
   execution status in the implementation plan and link any active separate handoff.
4. Update project structure checks to require the HLD and workflow documents. Verify
   links and run the project's relevant checks. Preserve original generation provenance;
   record deliberate adoption in the plan or changelog instead of claiming regeneration.

## Verify

```sh
python3 -m unittest discover -s tests -v
```

The suite generates all five variants and checks composition, portable provenance,
substitutions, profile boundaries and refusal to overwrite existing work. When Go
is installed, it also initializes and compiles generated Go output and exercises
formatting, module consistency, vet, tests and race detection. A dedicated Linux
CI job supplies the pinned Go toolchain; Python-only environments skip that smoke
check. The generated Go workflow additionally runs a pinned govulncheck tool.

## Template development

Use [the roadmap](docs/roadmap.md) for future template work and [the implementation
plan](docs/implementation-plan.md) for selected delivery. The initial profiles
preserve the earlier Cortext component and mobile starter content. Those original
folders are retained as historical sources; this repository is the unified source
for future changes.

## Adopting version 0.3.0

New Go projects can select the Go profile while sharing exactly the same base
workflow. Existing Python and mobile projects need no migration for this addition.
Existing Go projects can deliberately adopt the Go guidance and checks after
reviewing their current module, entry points and toolchain requirements. Keep their
original provenance; do not claim regeneration. This version does not retrofit
projects, add service infrastructure or select a hosting provider.
