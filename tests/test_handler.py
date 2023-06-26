import logging
import sys
from unittest.mock import MagicMock, patch

from django.db.migrations import Migration

from django_migration_checks.handler import MigrationCheckHandler
from django_migration_checks.logging import MigrationLogger
from tests.base import BaseTestCase
from tests.fixtures.migration_checks import (
    TestPostMigrationCheck,
    TestPreMigrationCheck,
)


class MigrationCheckHandlerTestCase(BaseTestCase):
    def get_handler(self) -> MigrationCheckHandler:
        return MigrationCheckHandler(self.logger, self.stream)

    def test_check_registration(self):
        handler = self.get_handler()

        handler.register_check(TestPreMigrationCheck, "pre-test")
        self.assertEqual(len(handler.pre_checks), 1)
        self.assertEqual(handler.pre_checks["pre-test"], TestPreMigrationCheck)

        handler.register_check(TestPostMigrationCheck, "post-test")
        self.assertEqual(len(handler.post_checks), 1)
        self.assertEqual(handler.post_checks["post-test"], TestPostMigrationCheck)

        handler.deregister_check("pre-test")
        self.assertEqual(len(handler.pre_checks), 0)

        handler.register_check(TestPreMigrationCheck, "pre-test")
        handler.clear_checks()
        self.assertEqual(len(handler.pre_checks), 0)
        self.assertEqual(len(handler.post_checks), 0)

    @patch.object(sys, "exit", return_value=None)
    def test_terminate(self, mock_exit: MagicMock):
        handler = self.get_handler()
        handler.terminate()
        mock_exit.assert_called_once_with(1)

    @patch.object(TestPreMigrationCheck, "validate", return_value=None)
    def test_pre_evaluate(self, mock_validate: MagicMock):
        handler = self.get_handler()
        handler.register_check(TestPreMigrationCheck, "test")

        with patch.object(handler, "get_connection", return_value=self.connection):
            handler.pre_evaluate(
                signal="test",
                using="default",
                plan=[(Migration("0001_initial", "tests"), False)],
            )
        mock_validate.assert_called_once()

    @patch.object(TestPostMigrationCheck, "validate", return_value=None)
    def test_post_evaluate(self, mock_validate: MagicMock):
        handler = self.get_handler()
        handler.register_check(TestPostMigrationCheck, "test")

        with patch.object(handler, "get_connection", return_value=self.connection):
            handler.post_evaluate(
                signal="test",
                using="default",
                plan=[(Migration("0001_initial", "tests"), False)],
            )
        mock_validate.assert_called_once()

    def test_logger(self):
        handler = self.get_handler()
        handler.logger = "test"
        self.assertIsInstance(handler.logger, logging.Logger)
        self.assertEqual(handler.logger.name, "test")

        migration_logger = handler.get_migration_logger(
            Migration("0001_initial", "tests")
        )
        self.assertIsInstance(migration_logger, MigrationLogger)
        self.assertEqual(migration_logger.logger, handler.logger)
