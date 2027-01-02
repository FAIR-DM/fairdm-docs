"""A stand-in for `fairdm.registry`, with the interface FairDM's registry has.

`samples` and `measurements` list the registered model classes, `is_registered` says
whether a model is registered, and `get_for_model` returns its configuration, whose
`metadata` holds the description, keywords, authority and citation.
"""

from types import SimpleNamespace


class Registry:
    """Registers the test portal's rock sample and density measurement."""

    def __init__(self) -> None:
        self.configs: dict[type, SimpleNamespace] = {}

    def register(self, model: type, metadata: SimpleNamespace) -> None:
        self.configs[model] = SimpleNamespace(
            model=model, metadata=metadata, description=""
        )

    def ensure(self) -> None:
        if self.configs:
            return
        from rocks.models import DensityMeasurement, RockSample

        self.register(
            RockSample,
            SimpleNamespace(
                description="Rock collected from a field site.",
                keywords=["geology", "petrology"],
                authority=SimpleNamespace(
                    name="Rock Society", website="https://rocks.example.org"
                ),
                citation=SimpleNamespace(text="Stone et al. 2020", doi="10.1234/rocks"),
                repository_url="",
                maintainer="",
            ),
        )
        self.register(
            DensityMeasurement,
            SimpleNamespace(
                description="",
                keywords=[],
                authority=None,
                citation=None,
                repository_url="",
                maintainer="",
            ),
        )

    @property
    def samples(self) -> list[type]:
        from rocks.models import RockSample

        self.ensure()
        return [model for model in self.configs if issubclass(model, RockSample)]

    @property
    def measurements(self) -> list[type]:
        from rocks.models import DensityMeasurement

        self.ensure()
        return [
            model for model in self.configs if issubclass(model, DensityMeasurement)
        ]

    def is_registered(self, model: type) -> bool:
        self.ensure()
        return model in self.configs

    def get_for_model(self, model: type) -> SimpleNamespace:
        self.ensure()
        return self.configs[model]


registry = Registry()
