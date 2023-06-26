# API Reference

## `BaseMigrationCheck`

Represents a check to validate migrations, `validate()` should be overridden with validation logic.

### Attributes

| Attribute       | Description                                                                                                                                                                          |
|-----------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `migration`     | [Migration object](https://docs.djangoproject.com/en/dev/howto/writing-migrations/) being evaluated                                                                                  |
| `backwards`     | `True` if migration is being un-applied                                                                                                                                              |
| `schema_editor` | [Schema editor](https://docs.djangoproject.com/en/dev/ref/schema-editor/) object passed to migration, use `schema_editor.connection` to interact with the database during validation |
| `project_state` | Django project state object                                                                                                                                                          |
| `plan`          | Migration plan being evaluated                                                                                                                                                       |
| `loader`        | `MigrationLoader` object                                                                                                                                                             |
| `logger`        | `logging.Logger` object used for output                                                                                                                                              |
| `stream`        | Writable IO stream for output, typically `sys.stdout` or `sys.stderr`                                                                                                                |
| `messages`      | Instance of `MigrationCheckMessagePool`                                                                                                                                              |

### Methods

```python
def validate() -> None
```
Perform validation for a given migration, all custom logic goes here. This is the primary way end users interact with this project.

---

```python
def filter() -> bool
```
Returning `True` will prevent the check from being evaluated, override to disable checks based on certain conditions. 

---

```python
def add_message(message: str, severity: Union[Severity, SeverityLiteral] = Severity.INFO, prompting: bool = False, exiting: bool = False) -> None
```
Parameters:
* `message`: Message to user and logs
* `severity`: Severity of message. Can either be a member of `Severity` or an integer between 0 - 4
* `prompting`: `True` to prompt the user for confirmation before continuing migration
* `exiting`: `True` to end the program, prevents the migration from being executed if instance is of type `PreMigrationCheck`

Add a message to display to the user and record in logs if configured. May also be instructed to end the program after evaluation,
or prompt the user for confirmation before continuing.

---

```python
def evaluate() -> MigrationCheckResult
```
Evaluate check by invoking `validate` and recording the results, returning `MigrationCheckResult` which is a named tuple
defined as:
```python
MigrationCheckResult = NamedTuple(
    "MigrationCheckResult",
    exiting=bool,
    msg_count=int,
)
```

## `MigrationCheckHandler`

Handles check registration and evaluation

### Attributes

| Attribute          | Description                                                           |
|--------------------|-----------------------------------------------------------------------|
| `logger`           | `logging.Logger` object used for output                               |
| `stream`           | Writable IO stream for output, typically `sys.stdout` or `sys.stderr` |
| `pre_checks`       | Dictionary of `PreMigrationCheck` classes                             |
| `post_checks`      | Dictionary of `PostMigrationCheck` classes                            |

### Methods

```python
def register_check(cls: MigrationCheck, name: str) -> None
```

Add a new check class to handler with a unique name.

---

```python
def deregister_check(name: str) -> None
```
Remove a check class from handler by name.

---

```python
def clear_checks() -> None
```
Clear all checks for handler.

---

```python
def terminate() -> None
```
Release all locks and exit program.

---

```python
def pre_evaluate(**kwargs) -> None
```
Parameters:
* `**kwargs`: Keyword arguments passed from Django signal

Instantiate all `PreMigrationCheck` registered checks and execute their `validate` method for all pending migrations.

Used as the receiver for the `pre_migrate` [Django signal](https://docs.djangoproject.com/en/dev/ref/signals/#pre-migrate).

---

```python
def post_evaluate(**kwargs) -> None
```
Parameters:
* `**kwargs`: Keyword arguments passed from Django signal

Instantiate all `PostMigrationCheck` registered checks and execute their `validate` method for all pending migrations.

Used as the receiver for the `post_migrate` [Django signal](https://docs.djangoproject.com/en/dev/ref/signals/#post-migrate).

## `MigrationCheckMessage`

Represents a message to be displayed to the user and logged if configured

### Attributes

| Attribute   | Description                                                                           |
|-------------|---------------------------------------------------------------------------------------|
| `message`   | Message to display to user and logged if configured                                   |
| `severity`  | Severity of message. Can either be a member of `Severity` or an integer between 0 - 4 |
| `prompting` | `True` to prompt the user for confirmation before continuing migration                |
| `exiting`   | `True` to instruct the handler to end the program                                     |

### Methods

```python
def confirm(cls: MigrationCheck, name: str) -> None
```

Display confirmation message to user, mark `self.exiting=True` if input is not `y`

---

```python
def evaluate(logger: Optional[Logger] = None, stream: Optional[IO] = None, prefix: Optional[str] = None) -> MigrationCheckMessage
```
Write output message to stream and logs if configured, prompt if `self.prompting=True`. If `prefix` is supplied it will
be added to the output. Returns itself.

## `MigrationCheckMessagePool`

Represents a pool of messages related to a check

### Attributes

| Attribute | Description           |
|-----------|-----------------------|
| `items`   | Frozenset of messages |

### Methods

```python
def add(message: MigrationCheckMessage) -> None
```

Add a message to the pool.

---

```python
def clear() -> None
```
Clear all messages from pool.

---

```python
def evaluate(logger: Optional[Logger] = None, stream: Optional[IO] = None, evict: bool = False, prefix: Optional[str] = None) -> List[MigrationCheckMessage]
```
Call `evaluate` method on all items in pool, returning list of evaluated messages. If `evict=True` messages will be
removed from the pool as they are evaluated. If `prefix` is supplied it will be added to the output.
