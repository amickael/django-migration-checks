from unittest.mock import MagicMock, patch

from django.db.migrations import Migration
from django.db.models.signals import post_migrate, pre_migrate

from tests.base import BaseTestCase
from tests.fixtures.migration_checks import (
    TestPostMigrationCheck,
    TestPreMigrationCheck,
)


class DJMCAppTestCase(BaseTestCase):
    @patch.object(TestPreMigrationCheck, "validate", return_value=None)
    @patch.object(TestPostMigrationCheck, "validate", return_value=None)
    def test_signals(self, mock_pre_validate: MagicMock, mock_post_validate: MagicMock):
        plan = [(Migration("0001_initial", "tests"), False)]
        with patch(
            "django_migration_checks.handler.MigrationCheckHandler.get_connection",
            return_value=self.connection,
        ):
            pre_migrate.send(None, using="default", plan=plan)
            post_migrate.send(None, using="default", plan=plan)

        mock_pre_validate.assert_called_once()
        mock_post_validate.assert_called_once()
        mock_pre_validate.reset_mock()
        mock_post_validate.reset_mock()

        with self.settings(MIGRATION_CHECKS_ENABLED=False):
            pre_migrate.send(None, using="default", plan=plan)
            post_migrate.send(None, using="default", plan=plan)

        mock_pre_validate.assert_not_called()
        mock_post_validate.assert_not_called()
