import sys
from unittest.mock import patch

from django_migration_checks.logging import Severity
from django_migration_checks.messages import MigrationCheckMessage
from tests.base import BaseTestCase


class MigrationMessageTestCase(BaseTestCase):
    @patch.object(sys.stdout, "isatty", return_value=True)
    def test_confirm(self, _):
        message = MigrationCheckMessage(
            message="test",
            severity=Severity.INFO,
            prompting=True,
            exiting=False,
        )
        with patch("builtins.input", return_value=" Y ") as patched_input:
            message.confirm()
            patched_input.assert_called_once()
        self.assertFalse(message.exiting)

        message = MigrationCheckMessage(
            message="test",
            severity=Severity.INFO,
            prompting=True,
            exiting=False,
        )
        with patch("builtins.input", return_value="n") as patched_input:
            message.confirm()
            patched_input.assert_called_once()
        self.assertTrue(message.exiting)
