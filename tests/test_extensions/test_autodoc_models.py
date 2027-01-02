"""Tests for fairdm_docs.extensions.autodoc_models.

FairDM's registry yields the model classes it holds: `registry.samples` and
`registry.measurements` are lists of model classes, and `get_for_model` returns a
configuration whose `metadata` describes the type.

The tests that build a whole site run each build in a process of its own. Django can be
set up only once in a process, with one settings module, and the portal they build
installs an app no other test knows about.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import django
import pytest
from django.conf import settings

if not settings.configured:
    settings.configure(
        INSTALLED_APPS=["django.contrib.contenttypes", "django.contrib.auth"],
        DATABASES={},
        USE_TZ=True,
    )
    django.setup()

from django.db import models

from fairdm_docs.extensions import autodoc_models


class HeatFlowSite(models.Model):
    """Stand-in for a registered Sample model, as the real registry yields."""

    class Meta:
        app_label = "heat_flow"
        verbose_name = "Heat Flow Site"


class Conductivity(models.Model):
    """Stand-in for a registered Measurement model."""

    class Meta:
        app_label = "heat_flow"
        verbose_name = "Thermal Conductivity"


def stand_in_registry(metadata=None):
    """A registry holding one sample type and one measurement type."""
    configs = {
        HeatFlowSite: SimpleNamespace(metadata=metadata, description=""),
        Conductivity: SimpleNamespace(metadata=None, description=""),
    }
    return SimpleNamespace(
        samples=[HeatFlowSite],
        measurements=[Conductivity],
        is_registered=lambda model: model in configs,
        get_for_model=lambda model: configs[model],
    )


class TestGeneratedModelPages:
    def test_writes_an_index_and_a_page_per_registered_type(
        self, tmp_path, monkeypatch
    ):
        monkeypatch.setattr(autodoc_models, "fairdm_registry", stand_in_registry)
        pages = autodoc_models.GeneratedModelPages()

        pages.write(SimpleNamespace(srcdir=str(tmp_path)))

        folder = Path(tmp_path) / "data-model"
        index = (folder / "index.md").read_text()
        site = (folder / "heat_flow-heatflowsite.md").read_text()
        conductivity = (folder / "heat_flow-conductivity.md").read_text()
        assert ":caption: Sample types" in index
        assert ":caption: Measurement types" in index
        assert "# Heat Flow Site" in site
        assert "{autodoc-model} heat_flow.HeatFlowSite" in site
        assert "{autodoc-model} heat_flow.Conductivity" in conductivity

    def test_writes_nothing_when_the_portal_is_not_built_on_fairdm(
        self, tmp_path, monkeypatch
    ):
        monkeypatch.setattr(autodoc_models, "fairdm_registry", lambda: None)
        pages = autodoc_models.GeneratedModelPages()

        pages.write(SimpleNamespace(srcdir=str(tmp_path)))

        assert not (Path(tmp_path) / "data-model").exists()

    def test_removes_what_it_wrote(self, tmp_path, monkeypatch):
        monkeypatch.setattr(autodoc_models, "fairdm_registry", stand_in_registry)
        pages = autodoc_models.GeneratedModelPages()
        app = SimpleNamespace(srcdir=str(tmp_path))
        pages.write(app)

        pages.remove(app, None)

        assert not (Path(tmp_path) / "data-model").exists()


class TestModelDocumentation:
    def test_the_description_comes_from_the_registry_metadata(self):
        metadata = SimpleNamespace(description="Sites where heat flow was measured.")

        documentation = autodoc_models.ModelDocumentation(
            HeatFlowSite, SimpleNamespace(metadata=metadata, description="")
        )

        assert documentation.description() == "Sites where heat flow was measured."

    def test_a_model_with_no_configuration_has_no_description(self):
        assert autodoc_models.ModelDocumentation(HeatFlowSite).description() == ""

    def test_the_automatic_primary_key_is_not_listed_as_a_field(self):
        documentation = autodoc_models.ModelDocumentation(HeatFlowSite)

        assert [field.name for field in documentation.own_fields()] == []


FIXTURE = Path(__file__).parent.parent / "fixtures" / "registry_portal"


def build(portal_dir: Path) -> subprocess.CompletedProcess[str]:
    """Run `fairdm-docs build` in the portal's directory, in a new process."""
    env = {
        name: value
        for name, value in os.environ.items()
        if not name.startswith(("FAIRDM_DOCS_", "DJANGO_SETTINGS_MODULE"))
    }
    return subprocess.run(
        [sys.executable, "-m", "fairdm_docs.cli", "build"],
        cwd=portal_dir,
        env=env,
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )


@pytest.fixture
def rock_portal(tmp_path: Path) -> Path:
    """A copy of a portal that registers a rock sample and a density measurement."""
    portal_dir = tmp_path / "portal"
    shutil.copytree(FIXTURE, portal_dir)
    return portal_dir


@pytest.fixture(scope="module")
def built_site(
    tmp_path_factory: pytest.TempPathFactory,
) -> tuple[Path, subprocess.CompletedProcess[str]]:
    """The rock portal, built once for the tests that only read the result."""
    portal_dir = tmp_path_factory.mktemp("built") / "portal"
    shutil.copytree(FIXTURE, portal_dir)
    return portal_dir, build(portal_dir)


def page(portal_dir: Path, name: str) -> str:
    return (portal_dir / "docs" / "_build" / "html" / name).read_text(encoding="utf-8")


class TestGeneratedPages:
    def test_the_build_succeeds(self, built_site):
        _, result = built_site

        assert result.returncode == 0, result.stdout + result.stderr

    def test_the_index_lists_every_registered_type_under_its_family(self, built_site):
        portal_dir, _ = built_site

        index = page(portal_dir, "data-model/index.html")

        assert "Sample types" in index
        assert "Measurement types" in index
        assert 'href="rocks-rocksample.html"' in index
        assert 'href="rocks-densitymeasurement.html"' in index

    def test_a_type_page_describes_its_own_fields(self, built_site):
        portal_dir, _ = built_site

        rock = page(portal_dir, "data-model/rocks-rocksample.html")

        assert "<h1>Rock sample" in rock
        assert "Lithology" in rock and "<code" in rock
        assert "CharField" in rock
        assert "The rock type." in rock
        assert "One of: granite (Granite), basalt (Basalt)." in rock
        assert "Depth below the surface in metres." in rock

    def test_a_type_page_leaves_inherited_fields_to_the_model_it_inherits_from(
        self, built_site
    ):
        portal_dir, _ = built_site

        rock = page(portal_dir, "data-model/rocks-rocksample.html")

        assert "rocks.Specimen" in rock
        assert "What the team calls it." not in rock

    def test_a_type_page_describes_its_relationships(self, built_site):
        portal_dir, _ = built_site

        rock = page(portal_dir, "data-model/rocks-rocksample.html")

        assert "Relationships" in rock
        assert "Many to one" in rock
        assert "rocks.Site" in rock

    def test_a_type_page_carries_the_registry_metadata(self, built_site):
        portal_dir, _ = built_site

        rock = page(portal_dir, "data-model/rocks-rocksample.html")

        assert "Rock collected from a field site." in rock
        assert "geology, petrology" in rock
        assert 'href="https://rocks.example.org"' in rock
        assert 'href="https://doi.org/10.1234/rocks"' in rock

    def test_the_site_navigation_reaches_the_pages_without_the_portal_wiring_them(
        self, built_site
    ):
        portal_dir, _ = built_site

        index_source = (portal_dir / "docs" / "index.md").read_text(encoding="utf-8")
        home = page(portal_dir, "index.html")

        assert "data-model" not in index_source
        assert 'href="data-model/index.html"' in home

    def test_the_generated_pages_do_not_survive_the_build(self, built_site):
        portal_dir, _ = built_site

        assert not (portal_dir / "docs" / "data-model").exists()


class TestOneModelOnAPageOfYourOwn:
    def test_the_directive_describes_the_named_model(self, built_site):
        portal_dir, _ = built_site

        guide = page(portal_dir, "guide.html")

        assert "Samples are collected at sites." in guide
        assert "rocks.Site" in guide
        assert "The site\u2019s name." in guide

    def test_a_name_that_names_no_model_is_reported(self, rock_portal):
        (rock_portal / "docs" / "guide.md").write_text(
            "# Sites\n\n```{autodoc-model} rocks.Volcano\n```\n", encoding="utf-8"
        )

        result = build(rock_portal)

        assert (
            "'rocks.Volcano' names no installed model" in result.stdout + result.stderr
        )


class TestTheSettingsTheBuildReads:
    def test_a_settings_module_that_cannot_be_imported_is_named_in_the_error(
        self, rock_portal
    ):
        pyproject = rock_portal / "pyproject.toml"
        pyproject.write_text(
            pyproject.read_text().replace(
                '"portal_settings"', '"portal_missing_settings"'
            )
        )

        result = build(rock_portal)
        output = result.stdout + result.stderr

        assert result.returncode != 0
        assert "The Django settings module 'portal_missing_settings'" in output
        assert "could not be imported" in output
        assert "not installed" not in output

    def test_a_portal_folder_of_the_same_name_is_left_alone(self, rock_portal):
        own = rock_portal / "docs" / "data-model"
        own.mkdir()
        (own / "index.md").write_text("# Our own data model\n", encoding="utf-8")
        index = rock_portal / "docs" / "index.md"
        index.write_text(
            index.read_text().replace("guide\n", "guide\ndata-model/index\n")
        )

        result = build(rock_portal)

        assert result.returncode == 0, result.stdout + result.stderr
        assert (own / "index.md").read_text(
            encoding="utf-8"
        ) == "# Our own data model\n"
        assert not (own / "rocks-rocksample.md").exists()
