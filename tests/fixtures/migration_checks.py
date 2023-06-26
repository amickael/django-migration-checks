from django_migration_checks.checks import PostMigrationCheck, PreMigrationCheck


class TestPreMigrationCheck(PreMigrationCheck):
    def validate(self):
        pass


class TestPostMigrationCheck(PostMigrationCheck):
    def validate(self):
        pass
