"""The test portal's sample and measurement types."""

from django.db import models


class Specimen(models.Model):
    """The shared base every sample type inherits from, as FairDM's Sample is."""

    name = models.CharField("name", max_length=100, help_text="What the team calls it.")


class Site(models.Model):
    """A place samples are collected from."""

    name = models.CharField("name", max_length=100, help_text="The site's name.")


class RockSample(Specimen):
    """A rock sample."""

    lithology = models.CharField(
        "lithology",
        max_length=20,
        choices=[("granite", "Granite"), ("basalt", "Basalt")],
        help_text="The rock type.",
    )
    depth = models.FloatField(
        "depth", blank=True, null=True, help_text="Depth below the surface in metres."
    )
    collected_from = models.ForeignKey(
        Site,
        on_delete=models.CASCADE,
        verbose_name="collected from",
        help_text="The site it was collected at.",
    )


class DensityMeasurement(models.Model):
    """A density measured on a rock sample."""

    sample = models.ForeignKey(
        RockSample,
        on_delete=models.CASCADE,
        verbose_name="sample",
        help_text="The sample measured.",
    )
    density = models.FloatField(
        "density", help_text="Density in kilograms per cubic metre."
    )
