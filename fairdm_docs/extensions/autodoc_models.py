"""Model documentation: pages describing a portal's registered models.

The extension does two things. The `autodoc-model` directive describes one Django
model wherever a developer writes it. When the portal is built on FairDM, a page is
generated for every sample and measurement type in its registry, and the pages are added
to the site's navigation for the length of the build.
"""

import shutil
from pathlib import Path
from typing import Any

from django.apps import apps
from django.db import models
from django.db.models.fields import NOT_PROVIDED
from django.utils.text import capfirst
from docutils import nodes
from sphinx.application import Sphinx
from sphinx.util.docutils import SphinxDirective
from sphinx.util.logging import getLogger

logger = getLogger(__name__)

RELATION_KINDS = {
    "ForeignKey": "Many to one",
    "OneToOneField": "One to one",
    "ManyToManyField": "Many to many",
}


def fairdm_registry() -> Any | None:
    """Return FairDM's registry, or None when the portal is not built on FairDM.

    Imported only when asked for, because the registry reads the portal's models and
    Django has to be set up first.

    Returns:
        The registry, or None when FairDM is not installed.
    """
    try:
        from fairdm.registry import registry
    except ImportError:
        return None
    return registry


class ModelDocumentation:
    """The description of one model: its metadata, its fields and its relationships.

    Only what the model declares itself is listed. Fields it inherits are described on
    the page of the model it inherits them from, which is named instead.
    """

    def __init__(self, model: type[models.Model], config: Any | None = None) -> None:
        """Describe a model, with the registry's configuration for it when there is one.

        Args:
            model: The Django model to describe.
            config: The model's FairDM `ModelConfiguration`, or None.
        """
        self.model = model
        self.config = config

    @classmethod
    def for_model(cls, model: type[models.Model]) -> "ModelDocumentation":
        """Describe a model, with its FairDM registry configuration if it has one.

        Args:
            model: The Django model to describe.

        Returns:
            The model's documentation.
        """
        registry = fairdm_registry()
        config = None
        if registry is not None and registry.is_registered(model):
            config = registry.get_for_model(model)
        return cls(model, config)

    @property
    def metadata(self) -> Any | None:
        """The registry's metadata for the model, or None."""
        return getattr(self.config, "metadata", None)

    def description(self) -> str:
        """Return the registry's description of the model, or an empty string."""
        for source in (self.metadata, self.config):
            text = str(getattr(source, "description", "") or "")
            if text:
                return text
        return ""

    def own_fields(self) -> list[models.Field]:
        """Return the fields the model declares itself that hold values, in order."""
        return [
            field
            for field in self.model._meta.local_fields
            if not field.is_relation and not field.auto_created
        ]

    def own_relations(self) -> list[models.Field]:
        """Return the relationships the model declares itself, without parent links."""
        forward = [
            field
            for field in self.model._meta.local_fields
            if field.is_relation
            and not getattr(field.remote_field, "parent_link", False)
        ]
        return forward + list(self.model._meta.local_many_to_many)

    def parents(self) -> list[type[models.Model]]:
        """Return the concrete models this model inherits fields from."""
        return [
            parent
            for parent in self.model._meta.parents
            if not parent._meta.abstract and not parent._meta.proxy
        ]

    def render(self) -> list[nodes.Node]:
        """Return the documentation as docutils nodes, for any source format."""
        result: list[nodes.Node] = []
        description = self.description()
        if description:
            result.append(nodes.paragraph(text=description))
        result.append(self.facts())

        result.append(nodes.rubric(text="Fields"))
        fields = self.own_fields()
        if fields:
            result.append(
                ModelDocumentation.table(
                    ["Field", "Type", "Required", "Description"],
                    [self.field_row(field) for field in fields],
                )
            )
        else:
            result.append(nodes.paragraph(text="It declares no fields of its own."))

        relations = self.own_relations()
        if relations:
            result.append(nodes.rubric(text="Relationships"))
            result.append(
                ModelDocumentation.table(
                    ["Field", "Kind", "Related model", "Required"],
                    [self.relation_row(field) for field in relations],
                )
            )
        return result

    def facts(self) -> nodes.field_list:
        """Return the model's name, parents and registry metadata as a field list."""
        facts = nodes.field_list()
        facts += ModelDocumentation.field_item(
            "Model", nodes.literal(text=self.model._meta.label)
        )
        parents = self.parents()
        if parents:
            facts += ModelDocumentation.field_item(
                "Inherits from", ", ".join(parent._meta.label for parent in parents)
            )

        metadata = self.metadata
        if metadata is None:
            return facts
        if metadata.keywords:
            facts += ModelDocumentation.field_item(
                "Keywords", ", ".join(map(str, metadata.keywords))
            )
        if metadata.authority is not None:
            facts += ModelDocumentation.field_item(
                "Authority",
                ModelDocumentation.linked(
                    str(metadata.authority.name), metadata.authority.website
                ),
            )
        if metadata.citation is not None and (
            metadata.citation.text or metadata.citation.doi
        ):
            citation = metadata.citation
            doi_address = f"https://doi.org/{citation.doi}" if citation.doi else ""
            facts += ModelDocumentation.field_item(
                "Citation",
                ModelDocumentation.linked(
                    str(citation.text or citation.doi), doi_address
                ),
            )
        if metadata.repository_url:
            facts += ModelDocumentation.field_item(
                "Source",
                ModelDocumentation.linked(
                    metadata.repository_url, metadata.repository_url
                ),
            )
        if metadata.maintainer:
            facts += ModelDocumentation.field_item(
                "Maintainer", str(metadata.maintainer)
            )
        return facts

    def field_row(self, field: models.Field) -> list[nodes.Node | str]:
        """Return one row of the fields table."""
        details = [str(field.help_text)] if field.help_text else []
        units = getattr(field, "base_units", None)
        if units:
            details.append(f"Units: {units}.")
        if field.choices:
            options = ", ".join(
                f"{value} ({label})" for value, label in field.flatchoices
            )
            details.append(f"One of: {options}.")
        if field.default is not NOT_PROVIDED and not callable(field.default):
            details.append(f"Default: {field.default}.")
        return [
            ModelDocumentation.name_cell(field),
            type(field).__name__,
            "No" if field.blank else "Yes",
            " ".join(details),
        ]

    def relation_row(self, field: models.Field) -> list[nodes.Node | str]:
        """Return one row of the relationships table."""
        kind_name = type(field).__name__
        related = field.related_model
        related_label = related._meta.label if related is not None else ""
        return [
            ModelDocumentation.name_cell(field),
            RELATION_KINDS.get(kind_name, kind_name),
            nodes.literal(text=related_label),
            "No" if field.blank else "Yes",
        ]

    @staticmethod
    def name_cell(field: models.Field) -> nodes.paragraph:
        """Return a field's readable name followed by the name used in code.

        Args:
            field: The model field.

        Returns:
            A paragraph holding both names.
        """
        cell = nodes.paragraph()
        cell += nodes.Text(f"{capfirst(str(field.verbose_name))} ")
        cell += nodes.literal(text=field.name)
        return cell

    @staticmethod
    def linked(text: str, address: str) -> nodes.Node:
        """Return the text as a link to the address, or as plain text without one.

        Args:
            text: The text to show.
            address: The address to link to, or an empty string.

        Returns:
            A reference node, or a text node.
        """
        if not address:
            return nodes.Text(text)
        return nodes.reference(text, text, refuri=address)

    @staticmethod
    def field_item(name: str, body: nodes.Node | str) -> nodes.field:
        """Return one entry of a field list.

        Args:
            name: The entry's name.
            body: The entry's value, as text or an inline node.

        Returns:
            The field list entry.
        """
        item = nodes.field()
        item += nodes.field_name(text=name)
        item += nodes.field_body("", ModelDocumentation.paragraph_of(body))
        return item

    @staticmethod
    def table(headers: list[str], rows: list[list[nodes.Node | str]]) -> nodes.table:
        """Return a table with a header row.

        Args:
            headers: The column headings.
            rows: The cells of each row, as text or nodes.

        Returns:
            The table node.
        """
        result = nodes.table()
        group = nodes.tgroup(cols=len(headers))
        result += group
        for _ in headers:
            group += nodes.colspec(colwidth=1)
        head = nodes.thead()
        head += ModelDocumentation.table_row(headers)
        group += head
        body = nodes.tbody()
        for row in rows:
            body += ModelDocumentation.table_row(row)
        group += body
        return result

    @staticmethod
    def table_row(cells: list[nodes.Node | str]) -> nodes.row:
        """Return a table row holding each cell in a paragraph.

        Args:
            cells: The row's cells, as text or nodes.

        Returns:
            The row node.
        """
        row = nodes.row()
        for cell in cells:
            entry = nodes.entry()
            entry += (
                cell
                if isinstance(cell, nodes.paragraph)
                else ModelDocumentation.paragraph_of(cell)
            )
            row += entry
        return row

    @staticmethod
    def paragraph_of(content: nodes.Node | str) -> nodes.paragraph:
        """Return the text or the inline node wrapped in a paragraph.

        Args:
            content: Text, or an inline node.

        Returns:
            The paragraph.
        """
        paragraph = nodes.paragraph()
        paragraph += nodes.Text(content) if isinstance(content, str) else content
        return paragraph


class AutoDocModelDirective(SphinxDirective):
    """Describe one Django model, named by its app label and class name.

    Usage, in Markdown::

        ```{autodoc-model} samples.RockSample
        ```
    """

    required_arguments = 1
    optional_arguments = 0
    has_content = False

    def run(self) -> list[nodes.Node]:
        """Return the model's documentation, or report a name that names no model."""
        label = self.arguments[0]
        try:
            model = apps.get_model(label)
        except (LookupError, ValueError):
            logger.warning(
                "autodoc-model: '%s' names no installed model. "
                "Write it as <app_label>.<ModelName>.",
                label,
                location=self.get_location(),
            )
            return []
        return ModelDocumentation.for_model(model).render()


class GeneratedModelPages:
    """The data model pages written into the source for the length of one build.

    A page is written for every sample and measurement type in FairDM's registry, with
    an index that lists them, and the index is added to the root page's contents as a
    hidden entry so the site's navigation reaches it. Nothing is written when the source
    already has a folder of the same name, which stays the developer's.
    """

    FOLDER = "data-model"
    INDEX = f"{FOLDER}/index"

    def __init__(self) -> None:
        """Start with nothing written."""
        self.written: Path | None = None

    def write(self, app: Sphinx) -> None:
        """Write the pages when the portal registers any types.

        Connected to builder-inited.

        Args:
            app: The Sphinx application, whose source directory receives the pages.
        """
        registry = fairdm_registry()
        if registry is None:
            return
        groups = {
            "Sample types": list(registry.samples),
            "Measurement types": list(registry.measurements),
        }
        if not any(groups.values()):
            return
        folder = Path(app.srcdir) / self.FOLDER
        if folder.exists():
            logger.info(
                "Model documentation: %s already exists in the source, so no "
                "data model pages are generated.",
                self.FOLDER,
            )
            return

        folder.mkdir()
        self.written = folder
        (folder / "index.md").write_text(self.index_page(groups), encoding="utf-8")
        for group in groups.values():
            for model in group:
                (folder / f"{self.page_name(model)}.md").write_text(
                    self.type_page(model), encoding="utf-8"
                )

    def add_to_contents(self, app: Sphinx, docname: str, source: list[str]) -> None:
        """Add the index to the root page's contents. Connected to source-read.

        Args:
            app: The Sphinx application.
            docname: The name of the page being read.
            source: The page's text, as a one-item list Sphinx lets handlers change.
        """
        if self.written is None or docname != app.config.root_doc:
            return
        if self.INDEX in source[0]:
            return
        if str(app.env.doc2path(docname)).endswith(".md"):
            source[0] += f"\n\n```{{toctree}}\n:hidden:\n\n{self.INDEX}\n```\n"
        else:
            source[0] += f"\n\n.. toctree::\n   :hidden:\n\n   {self.INDEX}\n"

    def remove(self, app: Sphinx, exception: Exception | None) -> None:
        """Remove what was written. Connected to build-finished.

        Args:
            app: The Sphinx application.
            exception: The error the build stopped with, or None.
        """
        if self.written is not None:
            shutil.rmtree(self.written, ignore_errors=True)
            self.written = None

    @staticmethod
    def page_name(model: type[models.Model]) -> str:
        """Return the file name, without suffix, of a type's page.

        Args:
            model: The registered type.

        Returns:
            Its app label and model name, joined by a hyphen.
        """
        return model._meta.label_lower.replace(".", "-")

    def index_page(self, groups: dict[str, list[type[models.Model]]]) -> str:
        """Return the index page, listing each family of types under its own caption.

        Args:
            groups: The registered types, by the caption they are listed under.

        Returns:
            The page's Markdown.
        """
        lines = [
            "# Data model",
            "",
            "The sample and measurement types this portal registers, with their "
            "fields and relationships.",
        ]
        for caption, group in groups.items():
            if not group:
                continue
            lines += ["", "```{toctree}", f":caption: {caption}", ":maxdepth: 1", ""]
            lines += [self.page_name(model) for model in group]
            lines.append("```")
        return "\n".join(lines) + "\n"

    @staticmethod
    def type_page(model: type[models.Model]) -> str:
        """Return a type's page: its name as the title, and the directive describing it.

        Args:
            model: The registered type.

        Returns:
            The page's Markdown.
        """
        title = capfirst(str(model._meta.verbose_name))
        return f"# {title}\n\n```{{autodoc-model}} {model._meta.label}\n```\n"


def setup(app: Sphinx) -> dict[str, Any]:
    """Register the autodoc-model directive and the generated data model pages."""
    app.add_directive("autodoc-model", AutoDocModelDirective)
    pages = GeneratedModelPages()
    app.connect("builder-inited", pages.write)
    app.connect("source-read", pages.add_to_contents)
    app.connect("build-finished", pages.remove)

    return {
        "version": "0.2.0",
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
