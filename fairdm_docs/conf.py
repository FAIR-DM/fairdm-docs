"""The Sphinx configuration a portal's documentation is built with."""

import importlib
import os
import sys
from dataclasses import fields
from pathlib import Path
from typing import Any

from sphinx.errors import ConfigError as SphinxConfigError
from sphinx.util.logging import getLogger

from fairdm_docs.config import BuildConfiguration, ConfigError
from fairdm_docs.metadata import ProjectMetadata
from fairdm_docs.utils import find_pyproject_toml, load_pyproject_toml

sys.path.insert(0, os.path.abspath("../"))
parent = os.path.dirname(os.getcwd())
sys.path.append(parent)

DJANGO_ENABLED = os.environ.get("FAIRDM_DOCS_DJANGO", "false").lower() == "true"


def setup_django() -> None:
    """Set Django up with the settings module the portal names.

    The module comes from `django_settings` in `[tool.fairdm.docs]`, which the
    command passes on as FAIRDM_DOCS_DJANGO_SETTINGS. It is used as named, over any
    DJANGO_SETTINGS_MODULE already in the environment, because the portal decides
    which settings its documentation is built with (ADR 0003).

    Raises:
        SphinxConfigError: No module is named, Django is not installed, or the named
            module cannot be imported. Each says which.
    """
    settings_module = os.environ.get("FAIRDM_DOCS_DJANGO_SETTINGS", "")
    if not settings_module:
        raise SphinxConfigError(
            "django is true but no Django settings module is named. "
            'Add django_settings = "your.settings" to [tool.fairdm.docs].'
        )

    try:
        import django
    except ImportError as exc:
        raise SphinxConfigError(
            "django is true in [tool.fairdm.docs] but Django is not installed. "
            "Install the portal's dependencies, or set django = false."
        ) from exc

    project_dir = os.environ.get("FAIRDM_DOCS_PROJECT_DIR")
    if project_dir and project_dir not in sys.path:
        sys.path.insert(0, project_dir)

    os.environ["DJANGO_SETTINGS_MODULE"] = settings_module
    try:
        importlib.import_module(settings_module)
    except Exception as exc:
        raise SphinxConfigError(
            f"The Django settings module '{settings_module}' named by django_settings "
            f"could not be imported: {exc}"
        ) from exc

    django.setup()


if DJANGO_ENABLED:
    setup_django()


def resolve_docs_source_dir() -> Path:
    """Return the documentation source directory.

    Correct even when Sphinx has changed the working directory to the package's
    own location to evaluate this file as the project's fallback conf.py. The
    command sets FAIRDM_DOCS_SOURCE_DIR before invoking Sphinx, the same way it
    sets FAIRDM_DOCS_PROJECT_DIR (#12). When it is absent, as in a test or a
    Sphinx build driven directly, nothing has moved the working directory, so it
    is already the source directory.

    Returns:
        The directory holding the project's documentation source.
    """
    source_dir = os.environ.get("FAIRDM_DOCS_SOURCE_DIR")
    return Path(source_dir) if source_dir else Path.cwd()


def _resolve_branding_assets(docs_source_dir: Path) -> dict[str, str]:
    """Resolve branding asset paths with fallback chain.

    Checks for project-specific branding in docs/_static/brand/,
    falls back to package defaults in fairdm_docs/_static/.

    Returns:
        Dictionary with logo_path and favicon_path
    """
    current_file_path = Path(__file__).parent.absolute()
    fairdm_docs_static = current_file_path / "_static"

    # Project branding location (within the docs source directory)
    project_brand = docs_source_dir / "_static" / "brand"

    project_logo = project_brand / "logo.svg"
    logo_path = (
        str(project_logo)
        if project_logo.exists()
        else str(fairdm_docs_static / "logo.svg")
    )

    project_icon = project_brand / "icon.svg"
    favicon_path = (
        str(project_icon)
        if project_icon.exists()
        else str(fairdm_docs_static / "icon.svg")
    )

    return {
        "logo_path": logo_path,
        "favicon_path": favicon_path,
    }


DAISYUI_THEME = "daisyui"

# The keys [tool.fairdm.docs] accepts: the command's build settings, and the ones
# this module reads.
DECLARATIVE_KEYS = {setting.name for setting in fields(BuildConfiguration)} | {
    "theme",
    "title",
    "theme_options",
}


def daisyui_theme_options(
    metadata: ProjectMetadata, project_root: Path
) -> dict[str, Any]:
    """Return this package's own sphinx-daisyui theme options for a portal.

    Args:
        metadata: The portal's declared identity, whose address the navbar links to
        project_root: The directory holding the portal's pyproject.toml

    Returns:
        Dictionary of sphinx-daisyui theme options
    """
    address = metadata.address
    options: dict[str, Any] = {
        "navbar_align": "left",
        "navbar_center": ["navbar-nav"],
        "header_links_before_dropdown": 6,
        "navbar_end": ["theme-switcher", "navbar-icon-links"],
        "icon_links": [
            {
                "name": "GitHub",
                "url": address,
                "icon": "github",
            }
        ]
        if address
        else [],
    }
    # The changelog is linked where it lives, never copied into the site.
    if address and (project_root / "CHANGELOG.md").exists():
        options["external_links"] = [
            {
                "name": "Changelog",
                "url": f"{address.rstrip('/')}/blob/main/CHANGELOG.md",
            }
        ]
    return options


def extract_fairdm_config(data: dict[str, Any]) -> dict[str, Any]:
    """Return the [tool.fairdm.docs] table, warning about any key it does not accept.

    Args:
        data: Parsed pyproject.toml data

    Returns:
        The table, or an empty one when the portal declares none

    Raises:
        SphinxConfigError: theme_options is not a table.
    """
    config: dict[str, Any] = data.get("tool", {}).get("fairdm", {}).get("docs", {})

    logger = getLogger(__name__)
    for key in sorted(config.keys() - DECLARATIVE_KEYS):
        logger.warning(
            f"Unknown key {key!r} in [tool.fairdm.docs] is ignored. "
            f"Known keys: {', '.join(sorted(DECLARATIVE_KEYS))}."
        )

    if not isinstance(config.get("theme_options", {}), dict):
        raise SphinxConfigError(
            "theme_options in [tool.fairdm.docs] must be a table, such as "
            "[tool.fairdm.docs.theme_options]."
        )

    return config


def read_declaration() -> tuple[ProjectMetadata, dict[str, Any], Path]:
    """Read the portal's declaration once, for the identity and the options.

    Prefer FAIRDM_DOCS_PROJECT_DIR, set by the command, when it is present: it
    names the project directory exactly, whereas a plain upward search from cwd
    can silently find the wrong pyproject.toml once Sphinx has changed cwd to the
    conf.py location (#12), for example the installed package's own in an
    editable install. Search from cwd only when the command did not set it, as
    in a Sphinx build driven directly. Every return value comes from the same
    file, so the optional configuration cannot be read from one pyproject.toml
    while the identity comes from another.

    Returns:
        The portal's declared identity, its [tool.fairdm.docs] configuration, and
        the directory holding its pyproject.toml

    Raises:
        SphinxConfigError: The declaration is missing, unreadable or incomplete.
    """
    path = find_pyproject_toml(use_env_var=True)
    if path is None:
        path = find_pyproject_toml(start_dir=None)

    # Sphinx prints its own ConfigError as a message. Anything else it re-wraps
    # with a traceback embedded (#12).
    if path is None:
        raise SphinxConfigError(f"No pyproject.toml found. Searched from: {Path.cwd()}")
    try:
        metadata = ProjectMetadata.from_file(path.parent)
    except ConfigError as exc:
        raise SphinxConfigError(str(exc)) from exc

    return metadata, extract_fairdm_config(load_pyproject_toml(path)), path.parent


metadata, fairdm_config, project_root = read_declaration()

# Used exactly as declared (docs/adr/0007-a-declaration-is-used-exactly-as-written.md).
project = fairdm_config.get("title") or metadata.name
if "title" in fairdm_config:
    html_title = project
version = metadata.version
release = version
author = ", ".join(metadata.authors)
copyright = metadata.copyright
language = "en"

# The documentation source directory, correct even when Sphinx has changed
# cwd to evaluate this file as the project's fallback conf.py.
docs_source_dir = resolve_docs_source_dir()

branding = _resolve_branding_assets(docs_source_dir)

# Any installed theme, named as Sphinx names it. A project's own conf.py can still
# override html_theme after importing this one.
html_theme = fairdm_config.get("theme") or DAISYUI_THEME

# "_static" is relative to the directory of the conf.py Sphinx is reading: the
# project's own when the project owns conf.py, this package's defaults when this
# is the fallback conf.py. Listing one that does not exist is a build warning.
html_static_path = ["_static"] if Path("_static").is_dir() else []
# When this is the fallback conf.py, the project's docs/_static/ is a different
# directory that must be added explicitly, or its stylesheets and images never
# reach the build.
if docs_source_dir.resolve() != Path.cwd().resolve():
    project_static_dir = docs_source_dir / "_static"
    if project_static_dir.is_dir():
        html_static_path.append(str(project_static_dir))
html_css_files: list[str] = []
html_logo = branding["logo_path"]
html_favicon = branding["favicon_path"]
html_short_title = ""

html_show_copyright = True
html_last_updated_fmt = "%b %d, %Y"

# This package's own theme options are written for sphinx-daisyui. Under any other
# theme the portal's declared options are all there is.
html_theme_options: dict[str, Any] = {}
if html_theme == DAISYUI_THEME:
    html_theme_options = daisyui_theme_options(metadata, project_root)
html_theme_options.update(fairdm_config.get("theme_options", {}))

comments_config = {}
repository_url = metadata.address
if repository_url:
    repo_parts = repository_url.rstrip("/").split("/")[-2:]
    if len(repo_parts) == 2:
        comments_config = {
            "utterances": {
                "repo": "/".join(repo_parts),
                "issue-term": "pathname",
                "theme": "preferred-color-scheme",
                "label": "documentation",
                "crossorigin": "anonymous",
            }
        }


# autodoc2 stays out until the build reads a portal's package list (docs/ROADMAP.md
# R4). With nothing to document it warns in a way the developer cannot act on.
extensions = [
    "sphinx.ext.viewcode",
    "sphinx.ext.duration",
    "sphinx.ext.todo",
    "sphinx.ext.githubpages",
    "sphinx.ext.intersphinx",
    "sphinx.ext.napoleon",
    "sphinx.ext.autosectionlabel",
    "sphinx_copybutton",
    "sphinxext.opengraph",
    "sphinx_comments",
    "myst_parser",
    "sphinx_design",
]

# Model documentation needs Django set up, so it is loaded only when it is.
if DJANGO_ENABLED:
    extensions.append("fairdm_docs.extensions.autodoc_models")

master_doc = "index"

templates_path = ["_templates"]

source_suffix = {
    ".rst": "restructuredtext",
    ".md": "markdown",
}

exclude_patterns = [
    "_build",
]

add_module_names = False

pygments_style = "sphinx"

autodoc_default_options = {
    "exclude-members": "__weakref__",
}

myst_enable_extensions = [
    "amsmath",
    "attrs_inline",
    "colon_fence",
    "deflist",
    "dollarmath",
    "fieldlist",
    "html_admonition",
    "html_image",
    "replacements",
    "smartquotes",
    "strikethrough",
    "substitution",
    "tasklist",
]

autosectionlabel_prefix_document = True

# Section links such as installation.md#install-the-front-end resolve to headings.
myst_heading_anchors = 3

htmlhelp_basename = f"{metadata.name}_docs"

latex_elements: dict[str, str] = {}

latex_documents = [
    (
        "index",
        f"{metadata.name}.tex",
        f"{project} Documentation",
        metadata.authors[0] if metadata.authors else "Unknown",
        "manual",
    ),
]

man_pages = [
    (
        "index",
        metadata.name,
        f"{project} Documentation",
        metadata.authors[0] if metadata.authors else "Unknown",
        1,
    )
]

texinfo_documents = [
    (
        "index",
        metadata.name,
        f"{project} Documentation",
        metadata.authors[0] if metadata.authors else "Unknown",
        metadata.name,
        metadata.description,
        "Miscellaneous",
    ),
]

epub_title = project
