# FairDM Documentation Tools

[![Tests](https://github.com/FAIR-DM/fairdm-docs/actions/workflows/tests.yml/badge.svg)](https://github.com/FAIR-DM/fairdm-docs/actions/workflows/tests.yml)
[![Build](https://github.com/FAIR-DM/fairdm-docs/actions/workflows/build.yml/badge.svg)](https://github.com/FAIR-DM/fairdm-docs/actions/workflows/build.yml)
[![Publish](https://github.com/FAIR-DM/fairdm-docs/actions/workflows/publish.yml/badge.svg)](https://github.com/FAIR-DM/fairdm-docs/actions/workflows/publish.yml)
[![Coverage](https://codecov.io/gh/FAIR-DM/fairdm-docs/branch/main/graph/badge.svg)](https://codecov.io/gh/FAIR-DM/fairdm-docs)
[![PyPI](https://img.shields.io/pypi/v/fairdm-docs)](https://pypi.org/project/fairdm-docs/)
[![Development status](https://img.shields.io/pypi/status/fairdm-docs)](https://pypi.org/project/fairdm-docs/)
[![Python](https://img.shields.io/pypi/pyversions/fairdm-docs)](https://pypi.org/project/fairdm-docs/)
[![Django](https://img.shields.io/pypi/djversions/fairdm-docs)](https://pypi.org/project/fairdm-docs/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Licence](https://img.shields.io/github/license/FAIR-DM/fairdm-docs)](https://github.com/FAIR-DM/fairdm-docs/blob/main/LICENSE)

Sphinx configuration and build tooling for FairDM research data portals.

## Overview

`fairdm-docs` is a reusable Sphinx configuration package that provides:

- **Simple CLI tool** - Build, preview, and validate documentation with `fairdm-docs` command
- **Zero-config documentation** - Automatically extracts project metadata from `pyproject.toml` (PEP 621)
- **Generated front page** - A landing page and contents listing are generated when a project has
  written neither, so a source of nothing but its own pages still builds
- **Live preview server** - Real-time documentation updates with `fairdm-docs build --live`
- **Link validation** - Check for broken links with `fairdm-docs check`
- **Smart defaults** - Missing optional fields don't block builds, sensible defaults provided
- **Flexible theming** - The [sphinx-daisyui](https://github.com/SamuelJennings/sphinx-daisyui) theme by default, or any other installed Sphinx theme
- **Django model documentation** - Custom directives for auto-documenting Sample and Measurement models
- **Modern features** - MyST Markdown, math support, code copy buttons, social sharing, and more
- **Developer-friendly** - Works out of the box, easy to customize when needed

## Status

Early. The version is `0.0.1` and the package is working towards a `0.1.0` milestone.

Where the README and the code disagree, the code is the fact. Open an issue when you hit one.

## Scope & philosophy

This is a documentation setup for FairDM portals, built for a portal developer who wants a good
documentation site and has no interest in learning Sphinx. It reads the portal's own metadata,
branding and registered models, and turns them into a rendered site with nothing configured.

It is not a general-purpose Sphinx distribution, and it is not a thin wrapper that exposes
Sphinx's configuration surface in TOML. Full control over the configuration is traded away for
ease of use, on purpose. Other kinds of project can install it and several do, but a portal's
needs decide every question.

What the documentation says is the portal's business. This package builds the site and generates
pages from the portal's models. It does not prescribe which pages a portal writes or what belongs
in them. Where a subject is worth getting right, such as citations or branding, the guidance lives
in this package's own documentation rather than in a skeleton you are handed and then have to
delete.

Publishing means GitHub Pages. Another host, or a site served by the portal itself, is a
developer's own to arrange.

Configuration comes in three layers, in order of increasing effort:

1. Defaults, which cover a portal that configures nothing.
2. `[tool.fairdm.docs]` in `pyproject.toml`, for the settings developers actually change.
3. A `docs/conf.py` of your own, which is the escape hatch and gives you all of Sphinx back.

This mirrors how FairDM itself treats Django settings, so that configuring a portal and
configuring its documentation feel like the same activity.

When those layers pull against each other, the tie-breaks are:

- a working default beats a configurable one
- a portal beats a standalone package
- a fact read from the portal beats a fact restated in configuration

## Installation

Add `fairdm-docs` to your development dependencies:

```bash
uv add --dev git+https://github.com/FAIR-DM/fairdm-docs
```

This installs the [sphinx-daisyui](https://github.com/SamuelJennings/sphinx-daisyui) theme, which
the site uses by default.

## Quick Start

### Option 1: Zero-Config (Recommended)

The simplest way to get started - no configuration files needed!

**Prerequisites:** Ensure you have a `pyproject.toml` with at least a `[project]` section containing `name`:

```toml
[project]
name = "my-project"
version = "0.1.0"  # Optional
```

**1. Create documentation structure:**

```plain
your-project/
├── docs/
│   ├── your-page.md      # Optional: a front page is generated if none exists
│   ├── conf.py           # Optional: advanced customization
│   └── _static/          # Optional: custom CSS/images
│       └── brand/        # Optional: logo.svg and icon.svg
├── pyproject.toml        # Required: project metadata
└── ...
```

A page named `index.md` or `index.rst` is used as the front page if you write one. Without it,
a front page carrying the project's name and description, and a contents listing of every other
page, is generated for the build.

**2. Build documentation:**

```bash
uv run fairdm-docs build
```

That's it! Documentation will be built to `docs/_build/html/`.

**For live preview during development:**

```bash
uv run fairdm-docs build --live
```

This automatically:

- Reads project metadata from `pyproject.toml`
- Uses sensible defaults for everything
- Opens a browser with live-reloading

### Option 2: Add Configuration

Configure behavior via `pyproject.toml`:

```toml
[tool.fairdm.docs]
source_dir = "docs"              # Documentation source (default: "docs")
build_dir = "docs/_build/html"   # Output directory (default: "docs/_build/html")
port = 5000                      # Live server port (default: 5000)
verbosity = "full"               # Options: "full", "quiet", "errors-only"
django = false                   # Enable Django integration (default: false)
django_settings = "config.settings"  # Django settings module; required when django is true
title = "My Research Portal"     # Name the site shows (default: the project name)
theme = "daisyui"                # Any installed Sphinx theme (default: daisyui)

[tool.fairdm.docs.theme_options]
header_links_before_dropdown = 8 # Merged over the default theme options
```

A key the table does not accept is reported as a warning when the site builds.

Then build as before:

```bash
uv run fairdm-docs build
```

### Option 3: Advanced Customization

For advanced users who need to override Sphinx settings directly, create a `docs/conf.py`:

```python
from fairdm_docs.conf import *

# Override specific settings
html_theme = "furo"  # Change theme

# Add custom extensions
extensions.extend([
    "sphinx.ext.graphviz",
    "sphinxcontrib.mermaid",
])

# Customize theme options
html_theme_options.update({
    "show_toc_level": 2,
    "navbar_align": "left",
})
```

**Configuration precedence** (highest to lowest):

1. Settings in `docs/conf.py` (if file exists)
2. `[tool.fairdm.docs]` in `pyproject.toml`
3. Package defaults

**Minimum requirements:**

- `pyproject.toml` with `[project]` section containing `name`
- a `docs/` directory (a front page is generated automatically if it holds no `index.md` or
  `index.rst` of its own)

## Features

### PEP 621 Auto-Configuration

The package automatically extracts metadata from the PEP 621 standard `[project]` section in your `pyproject.toml`:

**Required fields:**

- `name` - The declared project name, used verbatim as the documentation title with no
  reformatting. A portal named `fairdm-docs` gets the title `fairdm-docs`, not `Fairdm Docs`. A
  different title is set with `title` under `[tool.fairdm.docs]`, as in
  [Option 2: Add Configuration](#option-2-add-configuration).

**Optional fields** (with sensible defaults if missing):

- `version` - Project version (default: "0.0.0")
- `authors` - Author names for copyright (default: ["Unknown"])
- `description` - Short description for meta tags
- `urls.homepage` - Homepage URL
- `urls.repository` - Repository URL for GitHub integration

A missing `version`, `authors` or `description` falls back to its default and logs a warning when
the site builds. A missing `urls.homepage` or `urls.repository` falls back to an empty value with
no warning.

**Example `pyproject.toml`:**

```toml
[project]
name = "my-research-portal"
version = "1.0.0"
description = "A research data management portal"
authors = [
    {name = "Jane Doe", email = "jane@example.com"},
    {name = "John Smith"}
]

[project.urls]
homepage = "https://github.com/myorg/my-portal"  # or Homepage (case-insensitive)
repository = "https://github.com/myorg/my-portal"  # or Repository
```

**Case-insensitive handling:** URL keys like `Homepage`/`homepage` and `Repository`/`repository` are automatically normalized.

### Declarative Configuration

Configure documentation settings in your `pyproject.toml` without writing Python code:

```toml
[tool.fairdm.docs]
title = "My Research Portal"
theme = "furo"

[tool.fairdm.docs.theme_options]
sidebar_hide_name = true
```

- `title` sets the name the site shows. Without it the project name is used.
- `theme` accepts the name of any installed Sphinx theme. The default is
  `daisyui`. A theme that is not installed stops the build with Sphinx's own error.
- `[tool.fairdm.docs.theme_options]` is merged into `html_theme_options`, key by key, over the
  defaults described in [Theme Support](#theme-support). It applies under any theme.
- Any other key is reported as a warning when the site builds.

**Configuration precedence:**

1. Your `docs/conf.py` overrides (highest priority)
2. `[tool.fairdm.docs]` in pyproject.toml
3. Package defaults (lowest priority)

### Automatic Metadata Extraction

**Legacy format note:** This package requires PEP 621 `[project]` section. Projects using only `[tool.poetry]` metadata must migrate. See [Migration Guide](#migration-from-toolpoetry) below.

The package automatically extracts the following from your `pyproject.toml`:

- Project name and version
- Authors and copyright
- Homepage URL (for repository links)
- Package description

### Pre-configured Extensions

The following Sphinx extensions are enabled by default:

- **sphinx.ext.autodoc** - API documentation from docstrings
- **myst-parser** - Markdown support with rich features
- **sphinx-copybutton** - Copy buttons on code blocks
- **sphinx-design** - UI components (cards, tabs, grids)
- **sphinxext-opengraph** - Social media preview cards
- **sphinxcontrib-bibtex** - Citations and bibliographies
- **sphinx-comments** - Utterances-based documentation comments

### MyST Markdown Features

The following MyST extensions are enabled:

- Math equations (amsmath, dollarmath)
- Admonitions and callouts
- Definition lists
- Task lists
- Tables
- HTML elements
- Smart quotes and replacements

### Branding

The package automatically detects project branding with a fallback chain:

1. Checks for `docs/_static/brand/logo.svg` and `docs/_static/brand/icon.svg` in your project
2. Falls back to default FairDM branding in `fairdm_docs/_static/`

To use custom branding, simply place your logo and icon files in `docs/_static/brand/`.

### Django Model Documentation

With `django = true` and `django_settings` naming the portal's settings module, a FairDM portal
gets a page for every sample and measurement type in its registry. The pages are listed under
**Data model** in the site's navigation, with nothing to add to your own pages. Each one gives
the type's description, keywords, authority and citation from its registry entry, a table of
the fields it declares (name, type, whether a value is required, help text, units, choices and
default), and a table of its relationships. Fields a type inherits are described on the page of
the model it inherits them from, which the page names.

The pages are written into `docs/data-model/` while the site builds and removed afterwards. If
your source already has a `data-model` folder of its own, it is left alone and no pages are
generated.

To describe one model on a page you write yourself, use the `autodoc-model` directive with the
model's app label and class name:

```markdown
# Rock samples

```{autodoc-model} rocks.RockSample
```
```

The directive works for any installed Django model. A name that matches no installed model is
reported as a warning in the build's output.

The extension lives in `fairdm_docs.extensions.autodoc_models`. `ModelDocumentation` builds the
description of one model as document nodes, so it reads the same in a Markdown or a
reStructuredText page. `GeneratedModelPages` writes the data model pages at the start of a build,
adds their index to the root page's contents and removes them when the build finishes. Both read
the registry through `fairdm_registry()`, which returns `None` when FairDM is not installed, and
the directive then describes models without registry metadata.

## Customization

**Note:** These customization options require creating a `docs/conf.py` file (see [Quick Start Option 3](#option-3-advanced-customization)). For simple configuration changes, use `[tool.fairdm.docs]` in `pyproject.toml` instead.

### Override Theme Options

```python
# docs/conf.py
from fairdm_docs.conf import *

html_theme_options.update({
    "show_toc_level": 2,
    "navbar_align": "left",
    "show_nav_level": 1,
})
```

### Add Custom Extensions

```python
# docs/conf.py
from fairdm_docs.conf import *

extensions.extend([
    "sphinx.ext.graphviz",
    "sphinxcontrib.mermaid",
])
```

### Customize Static Files

```python
# docs/conf.py
from fairdm_docs.conf import *

html_css_files.append("custom.css")
```

### Disable Comments

```python
# docs/conf.py
from fairdm_docs.conf import *

comments_config = {}  # Disable Utterances
```

## Theme Support

The site uses the [sphinx-daisyui](https://github.com/SamuelJennings/sphinx-daisyui) theme
(`html_theme = "daisyui"`), which is installed with this package. Under it, the navbar is set up
as follows:

- It is aligned left, against the logo, and shows six entries before the "More" dropdown.
- The theme switcher and the icon links sit at the end.
- The declared repository address gets one GitHub icon.
- A "Changelog" entry links to `CHANGELOG.md` in the repository, when the file exists at the
  project root and the project declares its repository address. The changelog is linked, never
  copied into the site.

To use another theme, install it and name it in `pyproject.toml`:

```toml
[tool.fairdm.docs]
theme = "furo"
```

Under any theme but sphinx-daisyui, this package sets no theme options of its own. Only the ones
declared under `[tool.fairdm.docs.theme_options]` apply.

A portal that names `pydata_sphinx_theme` keeps working only if it installs that theme itself,
like any other theme. This package no longer installs it. Add `pydata-sphinx-theme` to the
portal's own dependencies and set `theme = "pydata_sphinx_theme"`.

## Project Structure Requirements

For best results, your project should have:

- `pyproject.toml` with PEP 621 `[project]` section at project root
- `docs/` directory at project root (sibling to `pyproject.toml`)
- `docs/_static/brand/` for custom logo/icon (optional)
- GitHub repository for Utterances comments and edit links

**Migration note:** Projects using only `[tool.poetry]` metadata must add the `[project]` section. See [Migration Guide](#migration-from-toolpoetry) below.

## CLI Usage

The `fairdm-docs` command-line tool provides a simplified interface for building documentation with sensible defaults.

### Basic Build

```bash
fairdm-docs build
```

This command:

- Reads configuration from `[tool.fairdm.docs]` in `pyproject.toml` (optional)
- Uses the package's built-in Sphinx configuration
- Builds HTML documentation to `docs/_build/html` by default
- Works without any configuration in `pyproject.toml`

### Live Preview Server

Start a live-reloading preview server for real-time documentation development:

```bash
fairdm-docs build --live
```

This command:

- Starts a web server on `http://localhost:5000` (configurable)
- Automatically opens your documentation in a browser
- Watches for file changes and rebuilds automatically
- Hot-reloads the browser when changes are detected
- Press `Ctrl+C` to stop the server

**Port Configuration**: If port 5000 is already in use, configure a different port:

```toml
[tool.fairdm.docs]
port = 8080  # Use any available port
```

The server will then start on `http://localhost:8080`.

### Documentation Validation

Validate your documentation for broken links before publishing:

```bash
fairdm-docs check
```

This command:

- Checks external links in your documentation (internal cross-references are not validated)
- Reports broken links with file locations and line numbers
- Exits with code 0 if all links are valid
- Exits with code 1 if broken links are found (useful for CI/CD)

**Example output** when broken links are found:

```
🔍 Checking documentation for broken links...
❌ Found 2 broken link(s):

   docs/api.md:42: [broken] https://nowhere.invalid/: Connection failed
   docs/guide.md:15: [broken] https://example.broken/: 404 Not Found
```

**CI/CD Integration**: Use in your continuous integration pipeline:

```yaml
# Example GitHub Actions workflow
- name: Check documentation links
  run: uv run fairdm-docs check
```

### Failing on Warnings

```bash
fairdm-docs build --fail-on-warning
```

Exits non-zero when Sphinx reports any warning, such as a reference to a page that does not
exist, after reporting every warning rather than only the first. Without the flag a warning is
printed and the build still succeeds. The flag applies to a plain build, not to `--live`.

### Publishing to GitHub Pages

This package ships a GitHub Action that builds the documentation with `fairdm-docs build` and
publishes the rendered site to GitHub Pages. It publishes whatever directory `build_dir` names,
so a project that builds somewhere other than `docs/_build/html` needs no extra setting, and its
documentation source stays as it is.

Once, in the repository's **Settings → Pages**, set **Source** to **GitHub Actions**. Then add a
workflow such as `.github/workflows/docs.yml`:

```yaml
name: Documentation

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  docs:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      pages: write      # to publish the site
      id-token: write   # to prove the deployment comes from this workflow
    environment:
      name: github-pages
      url: ${{ steps.docs.outputs.page-url }}
    concurrency:
      group: pages
      cancel-in-progress: false
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10
      - run: uv sync
      - id: docs
        uses: FAIR-DM/fairdm-docs@main
        with:
          # Build pull requests to catch a broken site, publish only from main.
          publish: ${{ github.event_name == 'push' }}
```

The job checks the project out and installs its environment, with fairdm-docs in it, before the
action runs. Pin the action to a release tag rather than `main` once one exists. A portal that
sets `django = true` also needs its database and whatever else `manage.py check` needs, exactly as
its test job does.

| Input | Default | What it does |
|-------|---------|--------------|
| `working-directory` | `.` | Directory holding the project's `pyproject.toml` |
| `command-prefix` | `uv run` | What runs a command in the project's environment, such as `poetry run`; empty when `fairdm-docs` is on the `PATH` |
| `fail-on-warning` | `true` | Passes `--fail-on-warning`, so a site with warnings fails and is never published |
| `publish` | `true` | `false` builds the site and publishes nothing |

The action's outputs are `site-dir`, the absolute path of the rendered site, and `page-url`, the
address it was published at.

Run outside the action, `fairdm-docs build` in a GitHub Actions step also names the directory it
wrote the site to as the step output `site-dir`, for a workflow that publishes it another way.

### Exit Codes

Both `build` and `check` exit `0` on success and non-zero on failure:

- `0` - Success
- `1` - A configuration problem, build failure, or (for `check`) a broken link
- `130` - Interrupted with `Ctrl+C`, in every mode: a plain `build`, a `check`, and the live
  preview server.

### Configuration Options

Add configuration to your `pyproject.toml`:

```toml
[tool.fairdm.docs]
source_dir = "docs"              # Source directory (default: "docs")
build_dir = "docs/_build/html"   # Output directory (default: "docs/_build/html")
port = 5000                      # Port for live server (default: 5000)
verbosity = "full"               # Output verbosity: "full", "quiet", or "errors-only"
django = false                   # Enable Django integration (default: false)
django_settings = "config.settings"  # Django settings module; required when django is true
title = "My Research Portal"     # Name the site shows (default: the project name)
theme = "daisyui"                # Any installed Sphinx theme (default: daisyui)

[tool.fairdm.docs.theme_options]
header_links_before_dropdown = 8 # Merged over the default theme options
```

A key the table does not accept is reported as a warning when the site builds.

### Django Integration

By default, Django is **disabled** to allow documentation builds without Django installed. Enable it when documenting Django models, and name the settings module the build loads:

```toml
[tool.fairdm.docs]
django = true
django_settings = "config.settings"
```

When `django = true`:

- Django is set up with the settings module `django_settings` names, imported from the
  directory holding `pyproject.toml`. It is used over any `DJANGO_SETTINGS_MODULE` already set.
- Model documentation is switched on: the generated data model pages and the `autodoc-model`
  directive.
- Django must be installed, as it is in any portal.

A build stops with a message saying which is wrong when `django = true` names no settings
module, when `django_settings` is set without `django = true`, when Django is not installed and
when the named settings module cannot be imported.

When `django = false` (default):

- No Django dependency required
- Works in non-Django projects
- Suitable for pure documentation sites

### Examples

**Zero-config build** (no pyproject.toml changes needed):

```bash
cd your-project
fairdm-docs build
```

**Live preview for development**:

```bash
fairdm-docs build --live  # Opens browser, auto-reloads on changes
```

**Custom output directory**:

```toml
[tool.fairdm.docs]
build_dir = "build/html"
```

**Custom port for live server**:

```toml
[tool.fairdm.docs]
port = 8080
```

**Quiet mode for CI/CD**:

```toml
[tool.fairdm.docs]
verbosity = "quiet"
```

**Django project**:

```toml
[tool.fairdm.docs]
django = true
django_settings = "config.settings"
source_dir = "documentation"
```

## Configuration Reference

### Auto-extracted from pyproject.toml (PEP 621)

| Sphinx Config                           | Source                   | Example                |
|-----------------------------------------|--------------------------|------------------------|
| `project`                               | `project.name`           | "fairdm"               |
| `version`                               | `project.version`        | "0.1.0"                |
| `copyright`                             | `project.authors`        | "2026, Sam"            |
| `html_theme_options["icon_links"]`      | `project.urls.repository`| "github.com/org/repo"  |

**Note:** URL keys are case-insensitive (e.g., `homepage`, `Homepage`, `HOMEPAGE` all work).

### Default Values

| Config | Default Value |
|--------|---------------|
| `language` | "en" |
| `html_theme` | "daisyui" |
| `myst_heading_anchors` | 3 |
| `master_doc` | "index" |

## Migration from [tool.poetry]

**Breaking change:** Version 0.2.0+ requires PEP 621 `[project]` section in your `pyproject.toml`.

1. **Add [project] section** to `pyproject.toml` with required `name` field
2. **Copy metadata** from `[tool.poetry]` to `[project]` (use PEP 621 format for authors)
3. **Move URLs** to `[project.urls]` table (keys are case-insensitive)
4. **Keep [tool.poetry]** if you're still using Poetry for dependency management (both sections can coexist)
5. **Test build**: Run `fairdm-docs build` to verify

### Before (Legacy - NOT SUPPORTED)

```toml
[tool.poetry]
name = "my-fairdm-portal"
version = "1.0.0"
description = "My research data portal"
authors = ["Your Name <you@example.com>"]
```

### After (PEP 621 - REQUIRED)

```toml
[project]
name = "my-fairdm-portal"
version = "1.0.0"
description = "My research data portal"
authors = [
    {name = "Your Name", email = "you@example.com"}
]

[project.urls]
Homepage = "https://my-portal.org"
Repository = "https://github.com/myorg/my-portal"
```

### Why This Change?

PEP 621 is the Python packaging standard for project metadata. This migration:

- Aligns with community standards
- Supports build backends beyond Poetry
- Enables case-insensitive URL key handling
- Simplifies metadata extraction logic

## Troubleshooting

### Common Issues

#### "django is true in [tool.fairdm.docs] but Django is not installed"

**Cause**: Django integration is enabled but Django is not installed.

**Solution**: Either install Django or disable the integration:

```toml
[tool.fairdm.docs]
django = false  # Disable Django integration
```

Or install Django:

```bash
uv add Django  # If using uv
pip install Django  # If using pip
```

#### "Port 5000 is already in use"

**Cause**: Another service is using port 5000 (default live server port).

**Solution**: Configure a different port:

```toml
[tool.fairdm.docs]
port = 8080  # Or any available port
```

#### "sphinx-autobuild not found"

**Cause**: sphinx-autobuild is not installed (required for `--live` flag).

**Solution**: Install sphinx-autobuild:

```bash
uv add --dev sphinx-autobuild
# or
pip install sphinx-autobuild
```

#### "Source directory 'docs' not found"

**Cause**: Documentation source directory doesn't exist.

**Solution**: Create the directory and add at least one page:

```bash
mkdir docs
echo "# My Documentation" > docs/getting-started.md
```

Or configure a different source directory:

```toml
[tool.fairdm.docs]
source_dir = "documentation"  # Use your actual docs directory
```

#### "No pyproject.toml found"

**Cause**: `fairdm-docs` cannot locate your project's `pyproject.toml` file.

**How it searches**:

- Starts from the documentation source directory (usually `docs/`)
- Searches upward through parent directories until it finds `pyproject.toml`
- Stops at the filesystem root if not found

**Solution**:

1. Ensure `pyproject.toml` exists in your project root directory
2. Run `fairdm-docs build` from within your project (or any subdirectory)
3. Verify the file is named exactly `pyproject.toml` (lowercase, no typos)

```bash
cd /path/to/your/project
fairdm-docs build
```

#### Configuration validation errors

**Cause**: Invalid values in `[tool.fairdm.docs]` configuration.

**Solution**: Check error message for specific field and valid values:

- `port`: Must be between 1024 and 65535
- `verbosity`: Must be "full", "quiet", or "errors-only"
- `source_dir` and `build_dir`: Must be valid directory paths

### Getting Help

If you encounter issues not covered here:

1. Check the [GitHub Issues](https://github.com/FAIR-DM/fairdm-docs/issues)
2. Review the [docs/examples/](https://github.com/FAIR-DM/fairdm-docs/tree/main/docs/examples/) directory for working configurations
3. Open a new issue with details about your setup and error message

## Contributing

Issues and pull requests are welcome! Please see [CONTRIBUTING.md](https://github.com/FAIR-DM/fairdm-docs/blob/main/CONTRIBUTING.md) for guidelines.

## Changelog

See [CHANGELOG.md](https://github.com/FAIR-DM/fairdm-docs/blob/main/CHANGELOG.md).

## License

This project is licensed under the MIT License - see [LICENSE](https://github.com/FAIR-DM/fairdm-docs/blob/main/LICENSE) file for details.

## Credits

Built for the [FairDM](https://github.com/FAIR-DM) ecosystem to standardize documentation across research data portals.
