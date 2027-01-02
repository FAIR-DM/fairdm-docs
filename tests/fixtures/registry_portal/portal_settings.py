"""The Django settings the test portal's documentation is built with."""

# A test portal's placeholder, never a real key.
SECRET_KEY = "not-a-secret"  # noqa: S105
INSTALLED_APPS = ["django.contrib.contenttypes", "rocks"]
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"
