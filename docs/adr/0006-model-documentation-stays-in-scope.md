# ADR 0006 — Model documentation stays in scope

**Status:** accepted — implemented

## Decision

Generating documentation for a portal's registered models is a capability this package delivers.

It is delivered by this package's own extension, `fairdm_docs.extensions.autodoc_models`, which
reads FairDM's registry and builds the pages itself. An existing package was assessed first, as
this decision required, and none fits.

## Why

Turning a portal's own model definitions into documentation is the part of this package that
cannot be obtained anywhere else. The portal developer has already described their data model to
the framework, in the registry, and asking them to describe it a second time in prose is the
duplication this package exists to remove.

Preferring an existing package follows from the same reasoning applied one level up. Documenting
Django models is a general problem that other people have already solved, and maintaining a
private answer to a general problem is a cost this package should only take on if the available
ones genuinely do not fit.

They do not fit. sphinxcontrib-django, the established one, adds a model's fields to the class
documentation autodoc writes, so it describes models a developer has already placed on a page with
`autoclass`. It does not know which models a portal registers, does not read the description,
keywords, authority and citation a registry entry holds, and writes no pages of its own. Using it
would still need the code that reads the registry and writes the pages, which is most of this
extension, and would add a dependency and autodoc's class layout for the rest. The extension
therefore builds its output as document nodes directly, so the same description appears in a
Markdown or a reStructuredText page, with no template of its own to maintain.

## Revisit if

A package appears that generates pages from a model registry, or FairDM's registry gains a
description of its own models that another tool can read.
