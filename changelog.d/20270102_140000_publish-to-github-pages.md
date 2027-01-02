### Added

- **A GitHub Action publishes the rendered site to GitHub Pages.** `action.yml` at the root of this repository builds the documentation with `fairdm-docs build` and publishes the directory `build_dir` names, so a project that builds somewhere other than `docs/_build/html` needs no extra setting. It fails on warnings by default, and `publish: false` builds without publishing, for pull requests. The README's "Publishing to GitHub Pages" section has a complete workflow.
- **`fairdm-docs build --fail-on-warning`** exits non-zero when Sphinx reports any warning, after reporting all of them.
- **`fairdm-docs build` names the directory it wrote the site to** as the step output `site-dir` when it runs in a GitHub Actions step.
