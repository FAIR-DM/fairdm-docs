### Added

- A FairDM portal's data model is documented from its registry. With `django = true`, a build generates a page for every registered sample and measurement type, with its description, keywords, authority and citation, a table of the fields it declares and a table of its relationships, and lists them under **Data model** in the site's navigation. The `autodoc-model` directive places one model's description on a page you write yourself.
- `django_settings` in `[tool.fairdm.docs]` names the Django settings module a build loads.

### Changed

- `django = true` needs `django_settings` beside it, and a build stops with a message naming the missing setting. A build no longer assumes `config.settings`. A settings module that cannot be imported is reported by name, where the build used to say Django was not installed.

### Removed

- The `jinja2` dependency, which only the old model template used.
