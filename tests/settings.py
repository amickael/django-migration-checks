import os

SECRET_KEY = "test-key"

INSTALLED_APPS = [
    "tests",
    "django_migration_checks",
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    },
}

MIGRATION_CHECKS_CLASSES = [
    "tests.fixtures.migration_checks.TestPostMigrationCheck",
    "tests.fixtures.migration_checks.TestPreMigrationCheck",
]

MIGRATION_CHECKS_STREAM = open(os.devnull, "w")
