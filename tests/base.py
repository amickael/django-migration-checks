import io
import logging

from django.core.management.color import color_style
from django.db import connection
from django.db.backends.sqlite3.schema import DatabaseSchemaEditor
from django.test import TestCase


class DummySchemaEditor(DatabaseSchemaEditor):
    def __enter__(self):
        pass

    def __exit__(self, exc_type, exc_val, exc_tb):
        pass


class BaseTestCase(TestCase):
    def setUp(self):
        self.style = color_style()
        self.stream = io.StringIO()

        self.logstream = io.StringIO()
        self.logger = logging.Logger("test_logger", logging.DEBUG)
        self.handler = logging.StreamHandler(self.logstream)
        for handler in self.logger.handlers:
            self.logger.removeHandler(handler)
        self.logger.addHandler(self.handler)
        self.connection = connection
        self.connection.SchemaEditorClass = DummySchemaEditor

    def get_log_output(self) -> str:
        self.handler.flush()
        return self.logstream.getvalue()

    def get_stream_output(self) -> str:
        self.stream.flush()
        return self.stream.getvalue()
