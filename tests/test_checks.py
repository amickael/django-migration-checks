import sys
import typing
from unittest.mock import patch

from django.db import connection
from django.db.migrations import Migration
from django.db.migrations.loader import MigrationLoader

from django_migration_checks.checks import BaseMigrationCheck
from tests.base import BaseTestCase
from tests.fixtures.migration_checks import TestPreMigrationCheck


class MigrationCheckTestCase(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.loader = MigrationLoader(connection, replace_migrations=False)
        self.schema_editor = self.loader.connection.schema_editor(
            collect_sql=True, atomic=False
        )
        self.state = self.loader.project_state()

    def setup_migration_check(
        self,
        migration: Migration,
        cls: typing.Type[BaseMigrationCheck],
    ) -> BaseMigrationCheck:
        return cls(
            migration,
            False,
            self.schema_editor,
            self.state,
            [],
            self.loader,
            self.stream,
            self.logger,
        )

    def test_add_message(self):
        migration_check = self.setup_migration_check(
            Migration("0001_initial", "test"),
            TestPreMigrationCheck,
        )

        migration_check.add_message("Test message", 0)
        migration_check.evaluate()
        self.assertEqual(
            "[test.0001_initial] Test message\n",
            self.get_log_output(),
        )
        self.assertEqual(
            self.style.ERROR("[CRITICAL] [test.0001_initial] Test message\n"),
            self.get_stream_output(),
        )

    def test_add_exiting_message(self):
        migration_check = self.setup_migration_check(
            Migration("0001_initial", "test"), TestPreMigrationCheck
        )
        migration_check.add_message("Test message", 0, exiting=True)
        result = migration_check.evaluate()
        self.assertTrue(result.exiting)

    @patch.object(sys.stdout, "isatty", return_value=True)
    def test_add_prompting_message(self, _):
        migration_check = self.setup_migration_check(
            Migration("0001_initial", "test"), TestPreMigrationCheck
        )

        migration_check.add_message("Test message", 0, prompting=True)
        with patch("builtins.input", return_value="Y "):
            result = migration_check.evaluate()
        self.assertFalse(result.exiting)

        migration_check.add_message("Test message", 0, prompting=True)
        with patch("builtins.input", return_value="n"):
            result = migration_check.evaluate()
        self.assertTrue(result.exiting)

    @patch.object(TestPreMigrationCheck, "filter", return_value=True)
    def test_filter(self, _):
        migration_check = self.setup_migration_check(
            Migration("0001_initial", "test"), TestPreMigrationCheck
        )

        migration_check.add_message("Test message", 0, exiting=True)
        result = migration_check.evaluate()
        self.assertFalse(result.exiting)
        self.assertTrue(result.filtered)
        self.assertEqual(result.msg_count, 0)
