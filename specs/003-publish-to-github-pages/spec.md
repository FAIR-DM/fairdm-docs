# Feature Specification: The site is published from a portal's own continuous integration

**Feature Branch**: `003-publish-to-github-pages`
**Created**: 2027-01-02
**Status**: Specified
**Roadmap item**: R7 — *The site is published from the portal's own continuous integration*
**Goals served**: G3

A portal's documentation is only useful once it is on the web. This feature takes a portal from a
source checkout to a site on GitHub Pages, driven by its continuous integration: an action shipped
in this package runs `fairdm-docs build` and publishes the rendered site, not the documentation
source. It stops at GitHub Pages.

## User Scenarios & Testing

### User Story 1 — A portal's CI publishes its rendered site (Priority: P1)

A portal maintainer adds one job to their workflow that uses this package's action, and every
push to their default branch publishes the rendered documentation to GitHub Pages.

**Why this priority**: it is the whole of R7. Portals sharing a workflow that published the
documentation source got a failed deployment or a site of raw Markdown.

**Independent Test**: build a source with and without a warning, with and without a configured
`build_dir`, with `GITHUB_OUTPUT` set, and read the exit code and the step outputs; read the
action's definition for what it builds and what it publishes.

**Acceptance Scenarios**:

1. **Given** a project whose `build_dir` is anything, **When** the action runs, **Then** it
   publishes the directory the build wrote the site to.
2. **Given** a source that produces a warning, **When** `fairdm-docs build --fail-on-warning`
   runs, **Then** it exits non-zero and the action publishes nothing.
3. **Given** the same source, **When** `fairdm-docs build` runs without the flag, **Then** it
   exits 0, as before.
4. **Given** a successful build inside a GitHub Actions step, **When** it finishes, **Then** the
   step output `site-dir` holds the absolute path of the rendered site. A failed build writes no
   output, and a build outside Actions writes nothing.
5. **Given** `publish: false`, **When** the action runs, **Then** it builds the site and neither
   uploads nor deploys it.

## Requirements

- **FR-001**: `fairdm-docs build --fail-on-warning` MUST exit non-zero when the builder reports
  any warning, after reporting every warning.
- **FR-002**: A successful `fairdm-docs build` MUST append `site-dir=<absolute build directory>`
  to the file `GITHUB_OUTPUT` names, when that variable is set, and MUST write nothing otherwise.
- **FR-003**: The package MUST ship a composite action at its repository root that runs the build
  in the project's directory and environment, fails on warnings unless told otherwise, and uploads
  and deploys the directory FR-002 names to GitHub Pages.
- **FR-004**: The action MUST read its inputs into the build script through the environment,
  never by writing them into the script.
- **FR-005**: The path MUST be documented in this package's README, with a complete workflow.
- **FR-006**: Adopting the path MUST need no change to a project's documentation source.

## Decisions

- **A composite action, not a reusable workflow.** A reusable workflow has to live under the
  repository's `.github/workflows/`, and it fixes the job's runner, checkout and install, which
  differ between portals (uv or Poetry, a database or none). A composite action runs inside the
  portal's own job after the portal has installed its environment.
- **The build names its own output directory.** The action publishes `site-dir` from the build
  rather than reading `build_dir` again, so there is one place that decides where the site is.
- **Warnings fail by default in the action, not in the command.** The command keeps its current
  behaviour for a developer at their desk; a published site is held to the stricter bar.

## Out of Scope

- Hosting anywhere other than GitHub Pages, and a site served by the portal itself.
- Setting up the portal's environment. The job that uses the action installs it.
