# Operation reach v1 · traces of the remaining misses

This file explains development data. It joins draft source labels with producer results after the
fact. No producer, checker, order or rule reads it. A rule proposed here was found on this
history, so the history cannot show that it transfers.

Fixture runner v1 leaves 81 unchanged definitions unselected that the draft labels call affected:
13 on the Meridian panel and 68 in earlier projects. The table shows what the reach producer does
with them.

| Population | Definitions | Confirmed | Conditional | Open |
| --- | ---: | ---: | ---: | ---: |
| Meridian panel | 13 | 11 | 0 | 2 |
| Earlier projects | 68 | 9 | 5 | 54 |
| All | 81 | 20 | 5 | 56 |

Confirmed means that every followed branch of one row, in both revisions, arrives at a changed
operation. Conditional means that some branches end in an uncaught exception and are set aside.
The [contract](CONTRACT.md) has the exact terms. Neither result says that a test will fail.

Spans are written `line:start–end`. Lines count from one. Columns count UTF-8 bytes from zero, and
the end is exclusive. `816:4–823:98` ends on another line. A span without an end is a position
between two statements or operands. All spans come from the captured text. The producer files have
the combined SHA-256 `58f32b27e9f1236c…`. [trace.json](trace.json) holds the single file hashes,
the parent report hashes, every stable test ID, the recorded parent decisions and the assumptions.

## 1. Four decorated callers

The project is `MeGaNeKoS/logveil`, case `meridian_232`, from `ba5c6a1c713d` to `279f19b3ca97`.
The changed method is `LogOnError._on_error`. Its first condition gains a second operand. Each
caller applies the decorator to a helper that adds an integer and a string.

### Earlier decisions

| Method | Recorded for all four | First refusal |
| --- | --- | --- |
| Constructor flow | `non-constructor` | only `__init__` is a candidate |
| Logging delivery | `base: outside authenticated logging grammar` | `Runner configuration`, `scripts/logging_syntax.py:286` |
| Fixture runner | `Outside authenticated runner grammar or limits` | the same check |
| Meridian | `No supported bilateral operation prefix` | `Unowned change`, `scripts/meridian_reach.py:61` |
| Prism | `No bilateral statement prefix or supported process launch` | `Unknown entry operation`, `scripts/prism_reach.py:69` |
| Horizon | `base: Unverified pyproject settings; head: Unverified pyproject settings` | the captured `addopts` |
| Lifecycle | `Unverified test runner configuration` | the captured settings |

All four definitions were candidates. None carried a veto, and none was in an earlier order.

### First transition without support

The answer depends on how far the earlier method may run. The recorded stop is an admission rule.
The call route itself would stop at the decorator factory.

| Level | Check | First unsupported | Reason |
| --- | --- | --- | --- |
| Recorded | `scripts/logging_syntax.py:286` | Runner configuration | Admission of the changed method `LogOnError._on_error`. The captured `tox.ini` ends the logging and runner grammars before any call is read. Constructor flow takes only `__init__`, and Meridian does not name a method as a candidate. |
| Admission forced | `scripts/meridian_reach_scope.py:455` | collection of the test module | Meridian stops at `import logging` (tests, line 1). Prism stops at the package import, at the `global` statements of `devlog/custom_excepthook.py` 29 and `devlog/stack_trace.py` 9 and 17. |
| On the call route | `scripts/prism_reach.py:54` | `log_on_error(*args, **kwargs)` | Prism, Meridian, constructor flow and logging delivery bind no function that takes `**kwargs`. Fixture runner accepts both variadic forms only in the function that a fixture returns. Every later step depends on this call. |

### Steps of the new proof

**T** is `tests/test_generic.py`, **I** is `devlog/__init__.py` and **D** is
`devlog/decorator.py`. T and I are equal in both revisions, and D is equal through line 268. Each
step with a call, a condition, an exception or an arrival also matches an event that the producer
recorded at the same span in both revisions. The other steps are read from the source.

#### `test_log_on_error` · factory form

| Step | File | Base | Head | Source | Fact |
| --- | --- | --- | --- | --- | --- |
| Collection | T | 108:4–32 | 108:4–32 | `def test_log_on_error(self):` | `testpaths` names `tests`. The class at 41 is a `TestCase`, so this method is one definition with one row. |
| Setup | T | 43:22–46 | 43:22–46 | `logging.Logger("mocked")` | `setUp` (42–45) runs first. `self.logger` is a new standard library logger, not `None`. |
| Decorator call | T | 109:27–84 | 109:27–84 | `devlog.log_on_error(logger=self.logger, trace_stack=True)` | No positional argument, only `logger` and `trace_stack=True` by keyword. |
| Decoration form | I | 22:7–21 | 22:7–21 | `len(args) == 1` | `args` is empty, so the operand is false and `callable` is not called. This is the factory form. |
| Factory return | I | 24:11–38 | 24:11–38 | `LogOnError(*args, **kwargs)` | Creates and returns a `LogOnError`. The undecorated function is not known here yet. |
| Parent constructor | D | 241:8–54 | 241:8–54 | `super().__init__(log_level, message, **kwargs)` | Enters `LoggingDecorator.__init__` (51). The condition at 60 is false without a handler, and the constructor returns. |
| Constructor facts | D | 249:12–37 | 249:12–37 | `on_exceptions is not None` | False. 248–249 store `BaseException`, and 250 stores `reraise=True`. |
| Inherited `__call__` | T | 109:27–98 | 109:27–98 | `devlog.log_on_error(logger=self.logger, trace_stack=True)(generi …` | The class order is `LogOnError` (217), `LoggingDecorator` (33), `WrapCallback` (13). Only the last one defines `__call__` (25). |
| Stored original | D | 27:8–68 | 27:8–68 | `def devlog_wrapper(*args: Tuple[Any], **kwargs: Any) -> Any:` | The returned closure keeps `self` and `fn`, which is `generic_func`. `wraps` at 26 copies metadata and calls nothing. |
| Expected error | T | 110:13–37 | 110:13–37 | `pytest.raises(TypeError)` | The block is entered before the call. It accepts a `TypeError` and says nothing about where one is raised. |
| Invocation | T | 111:12–38 | 111:12–38 | `wrapped_function(1, "abc")` | Runs the wrapper with `(1, "abc")` and no keyword. |
| Override | D | 28:19–61 | 28:19–61 | `self._devlog_executor(fn, *args, **kwargs)` | `self` is the `LogOnError`, so the method at 253 runs and not the one at 22. |
| Super lookup | D | 255:19–64 | 255:19–64 | `super()._devlog_executor(fn, *args, **kwargs)` | The search starts after `LogOnError`. `LoggingDecorator` has no such method, `WrapCallback` has it at 22. |
| Argument binding | D | 23:15–34 | 23:15–34 | `fn(*args, **kwargs)` | Calls `generic_func` (10) with `arg1=1`, `arg2="abc"`, `kwarg1=None`, `kwarg2=None`. |
| Operand types | T | 11:11–22 | 11:11–22 | `arg1 + arg2` | `int + str` has no result in either order. It raises `TypeError`. |
| Handler class | D | 256:8–28 | 256:8–28 | `except BaseException` | `TypeError` is a subclass, so the handler runs with `e` bound to it. |
| Handler call | D | 257:12–50 | 257:12–50 | `self._on_error(fn, e, *args, **kwargs)` | Enters the changed method with that `TypeError` as `exception`. |
| First condition | D | 269:11–62 | 270:11–62 | `issubclass(exception.__class__, self.on_exceptions)` | True for `TypeError` and `BaseException`. In base it is the whole test, in head the left operand of `and`. |
| Short circuit | D | 269:11–62 | 270:11–101 | `issubclass(exception.__class__, self.on_exceptions) and not hasa …` | Base has one operand. In head the right operand is evaluated because the left one is true. |
| Operand only in head | D | 269:62 | 270:67–101 | `not hasattr(exception, "reraised")` | Starts in head. Base has no counterpart, shown as the empty span after its only operand. |
| Last proven fact | D | 269:11–62 | 270:11–101 | `issubclass(exception.__class__, self.on_exceptions) and not hasa …` | The differing test starts in both revisions with the same receiver and exception. The result of `hasattr`, the logging and the `raise` are not claimed. |

#### `test_log_on_error_wo_parentheses` · direct form

| Step | File | Base | Head | Source | Fact |
| --- | --- | --- | --- | --- | --- |
| Collection | T | 116:4–47 | 116:4–47 | `def test_log_on_error_wo_parentheses(self):` | `testpaths` names `tests`. The class at 41 is a `TestCase`, so this method is one definition with one row. |
| Setup | T | 43:22–46 | 43:22–46 | `logging.Logger("mocked")` | `setUp` (42–45) runs first. `self.logger` is a new standard library logger, not `None`. |
| Decorator call | T | 117:42–95 | 117:42–95 | `devlog.log_on_error(generic_func, logger=self.logger)` | One positional argument, the function `generic_func`, and the keyword `logger`. |
| Decoration form | I | 22:7–43 | 22:7–43 | `len(args) == 1 and callable(args[0])` | Both operands are true. This is the direct form. |
| Factory return | I | 23:15–35 | 23:15–35 | `LogOnError(**kwargs)` | Creates a `LogOnError` from the keywords alone. |
| Parent constructor | D | 241:8–54 | 241:8–54 | `super().__init__(log_level, message, **kwargs)` | Enters `LoggingDecorator.__init__` (51). The condition at 60 is false without a handler, and the constructor returns. |
| Constructor facts | D | 249:12–37 | 249:12–37 | `on_exceptions is not None` | False. 248–249 store `BaseException`, and 250 stores `reraise=True`. |
| Inherited `__call__` | I | 23:15–44 | 23:15–44 | `LogOnError(**kwargs)(args[0])` | The class order is `LogOnError` (217), `LoggingDecorator` (33), `WrapCallback` (13). Only the last one defines `__call__` (25). |
| Stored original | D | 27:8–68 | 27:8–68 | `def devlog_wrapper(*args: Tuple[Any], **kwargs: Any) -> Any:` | The returned closure keeps `self` and `fn`, which is `generic_func`. `wraps` at 26 copies metadata and calls nothing. |
| Expected error | T | 118:13–37 | 118:13–37 | `pytest.raises(TypeError)` | The block is entered before the call. It accepts a `TypeError` and says nothing about where one is raised. |
| Invocation | T | 119:12–53 | 119:12–53 | `wrapped_function_wo_parentheses(2, "abc")` | Runs the wrapper with `(2, "abc")` and no keyword. |
| Override | D | 28:19–61 | 28:19–61 | `self._devlog_executor(fn, *args, **kwargs)` | `self` is the `LogOnError`, so the method at 253 runs and not the one at 22. |
| Super lookup | D | 255:19–64 | 255:19–64 | `super()._devlog_executor(fn, *args, **kwargs)` | The search starts after `LogOnError`. `LoggingDecorator` has no such method, `WrapCallback` has it at 22. |
| Argument binding | D | 23:15–34 | 23:15–34 | `fn(*args, **kwargs)` | Calls `generic_func` (10) with `arg1=2`, `arg2="abc"`, `kwarg1=None`, `kwarg2=None`. |
| Operand types | T | 11:11–22 | 11:11–22 | `arg1 + arg2` | `int + str` has no result in either order. It raises `TypeError`. |
| Handler class | D | 256:8–28 | 256:8–28 | `except BaseException` | `TypeError` is a subclass, so the handler runs with `e` bound to it. |
| Handler call | D | 257:12–50 | 257:12–50 | `self._on_error(fn, e, *args, **kwargs)` | Enters the changed method with that `TypeError` as `exception`. |
| First condition | D | 269:11–62 | 270:11–62 | `issubclass(exception.__class__, self.on_exceptions)` | True for `TypeError` and `BaseException`. In base it is the whole test, in head the left operand of `and`. |
| Short circuit | D | 269:11–62 | 270:11–101 | `issubclass(exception.__class__, self.on_exceptions) and not hasa …` | Base has one operand. In head the right operand is evaluated because the left one is true. |
| Operand only in head | D | 269:62 | 270:67–101 | `not hasattr(exception, "reraised")` | Starts in head. Base has no counterpart, shown as the empty span after its only operand. |
| Last proven fact | D | 269:11–62 | 270:11–101 | `issubclass(exception.__class__, self.on_exceptions) and not hasa …` | The differing test starts in both revisions with the same receiver and exception. The result of `hasattr`, the logging and the `raise` are not claimed. |

#### `test_log_on_error_w_parentheses` · factory form

| Step | File | Base | Head | Source | Fact |
| --- | --- | --- | --- | --- | --- |
| Collection | T | 125:4–46 | 125:4–46 | `def test_log_on_error_w_parentheses(self):` | `testpaths` names `tests`. The class at 41 is a `TestCase`, so this method is one definition with one row. |
| Setup | T | 43:22–46 | 43:22–46 | `logging.Logger("mocked")` | `setUp` (42–45) runs first. `self.logger` is a new standard library logger, not `None`. |
| Decorator call | T | 126:39–78 | 126:39–78 | `devlog.log_on_error(logger=self.logger)` | No positional argument, only `logger` by keyword. |
| Decoration form | I | 22:7–21 | 22:7–21 | `len(args) == 1` | `args` is empty, so the operand is false and `callable` is not called. This is the factory form. |
| Factory return | I | 24:11–38 | 24:11–38 | `LogOnError(*args, **kwargs)` | Creates and returns a `LogOnError`. The undecorated function is not known here yet. |
| Parent constructor | D | 241:8–54 | 241:8–54 | `super().__init__(log_level, message, **kwargs)` | Enters `LoggingDecorator.__init__` (51). The condition at 60 is false without a handler, and the constructor returns. |
| Constructor facts | D | 249:12–37 | 249:12–37 | `on_exceptions is not None` | False. 248–249 store `BaseException`, and 250 stores `reraise=True`. |
| Inherited `__call__` | T | 126:39–92 | 126:39–92 | `devlog.log_on_error(logger=self.logger)(generic_func)` | The class order is `LogOnError` (217), `LoggingDecorator` (33), `WrapCallback` (13). Only the last one defines `__call__` (25). |
| Stored original | D | 27:8–68 | 27:8–68 | `def devlog_wrapper(*args: Tuple[Any], **kwargs: Any) -> Any:` | The returned closure keeps `self` and `fn`, which is `generic_func`. `wraps` at 26 copies metadata and calls nothing. |
| Expected error | T | 127:13–37 | 127:13–37 | `pytest.raises(TypeError)` | The block is entered before the call. It accepts a `TypeError` and says nothing about where one is raised. |
| Invocation | T | 128:12–50 | 128:12–50 | `wrapped_function_parentheses(3, "abc")` | Runs the wrapper with `(3, "abc")` and no keyword. |
| Override | D | 28:19–61 | 28:19–61 | `self._devlog_executor(fn, *args, **kwargs)` | `self` is the `LogOnError`, so the method at 253 runs and not the one at 22. |
| Super lookup | D | 255:19–64 | 255:19–64 | `super()._devlog_executor(fn, *args, **kwargs)` | The search starts after `LogOnError`. `LoggingDecorator` has no such method, `WrapCallback` has it at 22. |
| Argument binding | D | 23:15–34 | 23:15–34 | `fn(*args, **kwargs)` | Calls `generic_func` (10) with `arg1=3`, `arg2="abc"`, `kwarg1=None`, `kwarg2=None`. |
| Operand types | T | 11:11–22 | 11:11–22 | `arg1 + arg2` | `int + str` has no result in either order. It raises `TypeError`. |
| Handler class | D | 256:8–28 | 256:8–28 | `except BaseException` | `TypeError` is a subclass, so the handler runs with `e` bound to it. |
| Handler call | D | 257:12–50 | 257:12–50 | `self._on_error(fn, e, *args, **kwargs)` | Enters the changed method with that `TypeError` as `exception`. |
| First condition | D | 269:11–62 | 270:11–62 | `issubclass(exception.__class__, self.on_exceptions)` | True for `TypeError` and `BaseException`. In base it is the whole test, in head the left operand of `and`. |
| Short circuit | D | 269:11–62 | 270:11–101 | `issubclass(exception.__class__, self.on_exceptions) and not hasa …` | Base has one operand. In head the right operand is evaluated because the left one is true. |
| Operand only in head | D | 269:62 | 270:67–101 | `not hasattr(exception, "reraised")` | Starts in head. Base has no counterpart, shown as the empty span after its only operand. |
| Last proven fact | D | 269:11–62 | 270:11–101 | `issubclass(exception.__class__, self.on_exceptions) and not hasa …` | The differing test starts in both revisions with the same receiver and exception. The result of `hasattr`, the logging and the `raise` are not claimed. |

#### `test_log_on_error_w_trace_stack` · factory form

| Step | File | Base | Head | Source | Fact |
| --- | --- | --- | --- | --- | --- |
| Collection | T | 134:4–46 | 134:4–46 | `def test_log_on_error_w_trace_stack(self):` | `testpaths` names `tests`. The class at 41 is a `TestCase`, so this method is one definition with one row. |
| Setup | T | 43:22–46 | 43:22–46 | `logging.Logger("mocked")` | `setUp` (42–45) runs first. `self.logger` is a new standard library logger, not `None`. |
| Expected error | T | 135:13–37 | 135:13–37 | `pytest.raises(TypeError)` | The block is entered before the call. It accepts a `TypeError` and says nothing about where one is raised. |
| Decorator call | T | 136:31–137:68 | 136:31–137:68 | `devlog.log_on_error(logger=self.logger, …` | No positional argument, only `logger` and `trace_stack=True` by keyword. |
| Decoration form | I | 22:7–21 | 22:7–21 | `len(args) == 1` | `args` is empty, so the operand is false and `callable` is not called. This is the factory form. |
| Factory return | I | 24:11–38 | 24:11–38 | `LogOnError(*args, **kwargs)` | Creates and returns a `LogOnError`. The undecorated function is not known here yet. |
| Parent constructor | D | 241:8–54 | 241:8–54 | `super().__init__(log_level, message, **kwargs)` | Enters `LoggingDecorator.__init__` (51). The condition at 60 is false without a handler, and the constructor returns. |
| Constructor facts | D | 249:12–37 | 249:12–37 | `on_exceptions is not None` | False. 248–249 store `BaseException`, and 250 stores `reraise=True`. |
| Inherited `__call__` | T | 136:31–137:82 | 136:31–137:82 | `devlog.log_on_error(logger=self.logger, …` | The class order is `LogOnError` (217), `LoggingDecorator` (33), `WrapCallback` (13). Only the last one defines `__call__` (25). |
| Stored original | D | 27:8–68 | 27:8–68 | `def devlog_wrapper(*args: Tuple[Any], **kwargs: Any) -> Any:` | The returned closure keeps `self` and `fn`, which is `generic_func`. `wraps` at 26 copies metadata and calls nothing. |
| Invocation | T | 138:12–38 | 138:12–38 | `wrapped_function(4, "abc")` | Runs the wrapper with `(4, "abc")` and no keyword. |
| Override | D | 28:19–61 | 28:19–61 | `self._devlog_executor(fn, *args, **kwargs)` | `self` is the `LogOnError`, so the method at 253 runs and not the one at 22. |
| Super lookup | D | 255:19–64 | 255:19–64 | `super()._devlog_executor(fn, *args, **kwargs)` | The search starts after `LogOnError`. `LoggingDecorator` has no such method, `WrapCallback` has it at 22. |
| Argument binding | D | 23:15–34 | 23:15–34 | `fn(*args, **kwargs)` | Calls `generic_func` (10) with `arg1=4`, `arg2="abc"`, `kwarg1=None`, `kwarg2=None`. |
| Operand types | T | 11:11–22 | 11:11–22 | `arg1 + arg2` | `int + str` has no result in either order. It raises `TypeError`. |
| Handler class | D | 256:8–28 | 256:8–28 | `except BaseException` | `TypeError` is a subclass, so the handler runs with `e` bound to it. |
| Handler call | D | 257:12–50 | 257:12–50 | `self._on_error(fn, e, *args, **kwargs)` | Enters the changed method with that `TypeError` as `exception`. |
| First condition | D | 269:11–62 | 270:11–62 | `issubclass(exception.__class__, self.on_exceptions)` | True for `TypeError` and `BaseException`. In base it is the whole test, in head the left operand of `and`. |
| Short circuit | D | 269:11–62 | 270:11–101 | `issubclass(exception.__class__, self.on_exceptions) and not hasa …` | Base has one operand. In head the right operand is evaluated because the left one is true. |
| Operand only in head | D | 269:62 | 270:67–101 | `not hasattr(exception, "reraised")` | Starts in head. Base has no counterpart, shown as the empty span after its only operand. |
| Last proven fact | D | 269:11–62 | 270:11–101 | `issubclass(exception.__class__, self.on_exceptions) and not hasa …` | The differing test starts in both revisions with the same receiver and exception. The result of `hasattr`, the logging and the `raise` are not claimed. |

Result for all four: confirmed, row 0, one branch in each revision. Assumed: installed packages
(`pytest`); outside calls (`logging.Logger`); values of outside objects (attribute, method). The
statements after each raising call never run, so no assertion of these tests is part of the claim.

The same module has eleven definitions with an unaffected label. The producer proves none of them.

## 2. The other nine panel definitions

Seven are proved and two stay open.

### A library calls back an overridden method · `meridian_026`, datakortet/dkjason

Earlier method: The changed method `DkJSONEncoder.default` is refused at admission, for the
captured `requirements.txt` and `setup.cfg`. With admission forced, Meridian stops at the fixtures
of `conftest.py` (`scripts/meridian_reach_scope.py:265`).

Facts that the proof needs: The default `cls=DkJSONEncoder` at 95 reaches `json.dumps`. The
documented `json` contract calls `default(o)` for a value it cannot encode, and a `datetime` is
one. The five conditions before it are false, and `isinstance(o, datetime.datetime)` at 62 is
true.

`tests/test_jason.py::test_dumps`

| Step | File | Base | Head | Source | Fact |
| --- | --- | --- | --- | --- | --- |
| Test | `tests/test_jason.py` | 38:0–17 | 38:0–17 | `def test_dumps():` | Collected and called by pytest. |
| Call | `tests/test_jason.py` | 40:11–73 | 40:11–73 | `jason.dumps(datetime.datetime(2012, 4, 2, 6, 12), indent=None)` | Enters `dumps` with val = datetime.datetime(2012, 4, 2, 6, 12); indent = None; sort_keys = True. |
| Call | `dkjason/jason.py` | 98:11–71 | 98:11–71 | `json.dumps(val, indent=indent, sort_keys=sort_keys, cls=cls)` | Enters `DkJSONEncoder.default` with o = datetime.datetime(2012, 4, 2, 6, 12). |
| Condition | `dkjason/jason.py` | 50:11–41 | 50:11–41 | `isinstance(o, decimal.Decimal)` | False. |
| Condition | `dkjason/jason.py` | 52:11–33 | 52:11–33 | `hasattr(o, '__json__')` | False. |
| Condition | `dkjason/jason.py` | 54:11–29 | 54:11–29 | `isinstance(o, set)` | False. |
| Condition | `dkjason/jason.py` | 57:11–36 | 57:11–36 | `isinstance(o, ttcal.Year)` | False. |
| Condition | `dkjason/jason.py` | 59:11–40 | 59:11–40 | `isinstance(o, ttcal.Duration)` | False. |
| Condition | `dkjason/jason.py` | 62:11–43 | 62:11–43 | `isinstance(o, datetime.datetime)` | True. |
| Arrival | `dkjason/jason.py` | 63:19–49 | 63:19–47 | `'@datetime:%s' % o.isoformat()` → `f'@datetime:{o.isoformat()}'` | The differing operation starts in both revisions. |

Result: confirmed, one branch in each revision, all with an arrival. Assumed: installed packages
(`django`, `numpy`, `pytest`, `six`, `ttcal`); outside calls (`class test`, `os.path.dirname`).

### A visitor selected by the node class · `meridian_132`, python-formate/astatine

Earlier method: Meridian records `Conditionally evaluated edit` (`scripts/meridian_reach.py:92`).
The changed condition contains `and`, and that check does not decide which operand runs. With
admission forced it stops at a file path that is no module name
(`scripts/meridian_reach_scope.py:255`).

Facts that the proof needs: Row 0 parses literal text to one `If` node. `ast.NodeVisitor.visit`
selects `visit_If` from the class name of the node. The function replaces the node by its test at
113–114. The changed condition is the next statement.

`tests/test_astatine.py::test_is_type_checking`

| Step | File | Base | Head | Source | Fact |
| --- | --- | --- | --- | --- | --- |
| Test | `tests/test_astatine.py` | 80:0–55 | 80:0–55 | `def test_is_type_checking(source: str, expected: bool):` | Collected and called by pytest. |
| Call | `tests/test_astatine.py` | 89:1–22 | 89:1–22 | `Visitor().visit(tree)` | Enters `test_is_type_checking.Visitor.visit_If` with node = host. |
| Call | `tests/test_astatine.py` | 87:10–32 | 87:10–32 | `is_type_checking(node)` | Enters `is_type_checking` with node = host. |
| Condition | `astatine/__init__.py` | 113:4–28 | 113:4–28 | `isinstance(node, ast.If)` | True. |
| Arrival | `astatine/__init__.py` | 116:4–62 | 116:4–30 | `isinstance(node, ast.NameConstant) and node.valu …` → `sys.version_info < (3, 12)` | The differing operation starts in both revisions. |

Result: confirmed, two branches in each revision, all with an arrival. Assumed: installed packages
(`asttokens`, `coincidence`, `domdf_python_tools`, `pytest`, `typed_ast`); outside calls
(`typed_ast.ast3.parse`); values of outside objects (attribute, subscript).

### A command line entry and a file writer · `meridian_356`, szikszail/yamltopy

Earlier method: Meridian records `Conditionally evaluated edit`, for the `and` in the changed
condition. With admission forced it stops at a private name
(`scripts/meridian_reach_scope.py:90`), Prism at the module initialization
(`scripts/prism_events.py:234`).

Facts that the proof needs: `run` patches `sys.argv` around `main()`. Three conditions on the way
stay undecided: the old output file, the verbose option and the word `datetime` in the data. Every
one of their eight combinations calls `save_py`, whose first condition is the changed one.

`tests/test_yamltopy.py::test_should_handle_custom_name`

| Step | File | Base | Head | Source | Fact |
| --- | --- | --- | --- | --- | --- |
| Test | `tests/test_yamltopy.py` | 61:0–37 | 61:0–37 | `def test_should_handle_custom_name():` | Collected and called by pytest. |
| Condition | `tests/test_yamltopy.py` | 22:7–29 | 22:7–29 | `os.path.exists(output)` | Undecided. Both branches are followed. |
| Call | `tests/test_yamltopy.py` | 64:8–14 | 64:8–14 | `main()` | Enters `main`. |
| Condition | `yamltopy/yamltopy.py` | 67:7–19 | 67:7–19 | `args.verbose` | Undecided. Both branches are followed. |
| Condition | `yamltopy/yamltopy.py` | 29:7–30 | 29:7–30 | `"datetime" in str(data)` | Undecided. Both branches are followed. |
| Call | `yamltopy/yamltopy.py` | 71:4–33 | 71:4–33 | `save_py(args.output, content)` | Enters `save_py` with content = undecided str. |
| Arrival | `yamltopy/yamltopy.py` | 39:7–33 | 39:7–44 | `not os.path.exists(folder)` → `folder and not os.path.exists(folder)` | The differing operation starts in both revisions. |

The other two differ only in the first steps.

| Definition | Step | Base | Head | Source |
| --- | --- | --- | --- | --- |
| `test_should_handle_json` | Test | 44:0–30 | 44:0–30 | `def test_should_handle_json():` |
| `test_should_handle_json` | Call | 47:8–14 | 47:8–14 | `main()` |
| `test_should_handle_yaml` | Test | 53:0–30 | 53:0–30 | `def test_should_handle_yaml():` |
| `test_should_handle_yaml` | Call | 56:8–14 | 56:8–14 | `main()` |

Result: confirmed, eight branches in each revision, all with an arrival. Assumed: installed
packages (`pytest`, `yaml`); outside calls (`argparse.ArgumentParser`, `builtins.open`,
`logging.basicConfig`, `logging.getLogger`, `os.path.dirname`, `os.path.exists`, `os.remove`,
`yaml.load`); values of outside objects (attribute, builtins.open, builtins.str, context manager,
membership, method, method.append, method.join).

### A changed first statement and named tuples as keys · `meridian_051`, ozan2003/dfa

Earlier method: Meridian records `Missing or competing binding` (`scripts/meridian_reach.py:82`).
The first differing statement is an assignment, and that check takes a changed `if`, a changed
`return` or a call in the only `try` statement. With admission forced it sees two source roots
(`scripts/meridian_reach_scope.py:261`).

Facts that the proof needs: Both tests build a `Dfa` and then call `minimize`. `test_minimize`
first adds 18 transitions one by one. Each of these calls looks a `State` up in a dictionary, so a
named tuple has to compare as a key. `test_minimize_2` passes a complete table. The new first
statement of `minimize` is the changed operation, and in base the same position is a gap.

`tests/test_dfa.py::TestDFA.test_minimize`

| Step | File | Base | Head | Source | Fact |
| --- | --- | --- | --- | --- | --- |
| Test | `tests/test_dfa.py` | 151:4–28 | 151:4–28 | `def test_minimize(self):` | Collected and called by pytest. |
| Call | `tests/test_dfa.py` | 206:35–62 | 206:35–62 | `minimize(non_minimized_dfa)` | Enters `minimize` with dfa = instance of Dfa. |
| Arrival | `src/dfa/minimize.py` | 25:4 | 24:4–32 | `new_state_name = "s{number}"` | New in head. Base arrives at the same position between two statements. |

The other one differs only in the first steps.

| Definition | Step | Base | Head | Source |
| --- | --- | --- | --- | --- |
| `test_minimize_2` | Test | 212:4–30 | 212:4–30 | `def test_minimize_2(self):` |
| `test_minimize_2` | Call | 273:40–67 | 273:40–67 | `minimize(non_minimized_dfa)` |

Result: confirmed, one branch in each revision, all with an arrival. Assumed: nothing.

### The two that stay open

**`test_make_single_phased` and `test_set_loads`** · `meridian_027`, bsgip/epyjson

| File | Base | Head | Source | Note |
| --- | --- | --- | --- | --- |
| `tests/test_epyjson.py` | 113:11–90 | 113:11–90 | `epj.EJson.read_from_file(test_netws_path / 'netw_test_make_single_phased.json' …` | input of `test_make_single_phased` |
| `tests/test_epyjson.py` | 105:11–76 | 105:11–76 | `epj.EJson.read_from_file(test_netws_path / 'netw_generic_a.json')` | input of `test_set_loads` |
| `src/epyjson/ejson.py` | 112:16–28 | 112:16–28 | `json.load(f)` | the components come from a file |
| `src/epyjson/ejson.py` | 76:21–36 | 76:21–36 | `nx.MultiGraph()` | an outside container stores them |
| `src/epyjson/ejson.py` | 153:32–61 | 153:32–61 | `self.graph.nodes(data='comp')` | the loops read them back |
| `tests/test_epyjson.py` | 116:4–35 | 116:4–35 | `epj.make_single_phased(netw_sp)` | would reach the change once per line |
| `tests/test_epyjson.py` | 106:4–45 | 106:4–45 | `epj.set_balanced_loads(netw, 12.0 + 3.0j)` | would reach the change once per load |
| `src/epyjson/utils.py` | 796:8 | 798:8–32 | `make_single_phased` | first changed operation for `test_make_single_phased` |
| `src/epyjson/utils.py` | 869:8–26 | 894:8–896:47 | `set_balanced_loads` | first changed operation for `test_set_loads` |

Earlier method: Meridian records `Missing or competing binding` (`scripts/meridian_reach.py:82`).
The first differing statement of each function is a loop. With admission forced it stops at a
private name (`scripts/meridian_reach_scope.py:90`), Prism at the module initialization
(`scripts/prism_events.py:234`).

Producer: `state carried between repeated iterations`. The changed statements stand inside loops
over `Line` and `Load` components. Both captured JSON files hold 11 lines and 3 loads, but the
components pass through `networkx`, which is not in the captured source. Without its storage
contract the loops may be empty.

Smallest rule: Read captured JSON text for a constant path, and give `MultiGraph` a small written
contract: nodes and edges come back with the data they were stored with. Both parts are needed.

## 3. Earlier projects

### First refusal of the earlier methods

Each definition counts once, at the first check that refused its changed function or its route.

| Recorded text | Check | Meaning | Projects | Definitions |
| --- | --- | --- | ---: | ---: |
| `Runner configuration` | `scripts/logging_syntax.py:286` | A captured settings file other than `pyproject.toml` or `requirements-dev.txt` exists. | 8 | 29 |
| `Missing or competing binding` | `scripts/meridian_reach.py:82` | The first differing statement is no `if` and no `return`, and the function has not exactly one `try` statement. | 5 | 12 |
| `Unowned change` | `scripts/meridian_reach.py:61` | The changed name is a class, or the function is async or decorated. | 3 | 4 |
| `Unchanged operation` | `scripts/meridian_reach.py:90` | The first differing `if` has the same condition. The change is below it. | 2 | 5 |
| `Inventory limit` | `scripts/logging_syntax.py:285` | The project has more than 16 files or 100,000 characters. | 2 | 2 |
| `Private or compiler-owned name` | `scripts/meridian_reach_scope.py:90` | A name with two leading underscores stands in the code to read. | 1 | 7 |
| `Shadowed module` | `scripts/constructor_contract.py:215` | The project has a file name that the constructor grammar refuses, such as `conftest.py`. | 1 | 4 |
| `Unowned protected call` | `scripts/meridian_reach.py:84` | The only `try` statement does not start with a call. | 1 | 2 |
| `Runner effects` | `scripts/logging_syntax.py:330` | The settings name entry points or tools other than `setuptools` and `ruff`. | 1 | 1 |
| `Callable has documentation` | `scripts/meridian_reach.py:548` | The code reads `__doc__` of a function that has a docstring. | 1 | 1 |
| `Unexpected operation` | `scripts/logging_syntax.py:80` | The code differs from the one form that the logging grammar knows. | 1 | 1 |

### 14 proved

| Case | Project | Definitions | Result | Changed function | Base | Head |
| --- | --- | ---: | --- | --- | --- | --- |
| `life_workers` | lambdapioneer/busybee | 2 | confirmed | `_parse_core_spec` | 65:23–34 | 65:23–39 |
| `horizon_005` | fburic/pandance | 2 | confirmed | `_estimate_mem_cost_cartesian` | 816:4–94 | 816:4–823:98 |
| `horizon_234` | plasma-umass/pytest-cleanslate | 1 | confirmed | `make_polluted_suite` | 27:4–27 | 28:4–16 |
| `horizon_339` | alpsakaci/dino | 1 | confirmed | `Dino.stop` | 118:8 | 118:8–32 |
| `prism_159` | GeorgesAlkhouri/l3wtransformer | 1 | confirmed | `L3wTransformer.text_to_sequence` | 144:8 | 149:8–153:34 |
| `prism_227` | rednafi/fork-purger | 1 | confirmed | `delete_forked_repo` | 69:11–43 | 70:11–68 |
| `prism_242` | jon-edward/py-telegram-notifier | 5 | conditional | `escape_specials` | 60:11–20 | 60:11–42 |
| `prism_320` | robhowley/lambda-warmer-py | 1 | confirmed | `_perform_fan_out_warm_up_calls` | 100:4 | 100:4–78 |

### 54 open, by first missing transition

The table also counts the two open panel definitions, so it adds up to 56. A project can appear in
more than one group. `finished` as a producer reason means that a followed branch ended without an
arrival.

| First missing transition | Projects | Definitions | In the captured source |
| --- | ---: | ---: | --- |
| A library calls back an object that the project registered | 4 | 11 | standard library for two projects, outside code for two |
| The content of a file decides the route | 4 | 6 | text captured, readers partly outside |
| The change runs in a child process | 3 | 10 | captured for one project, outside code for two |
| Reflection on a tracked function | 3 | 7 | captured for two projects, outside code for one |
| An expected failure is given to an outside call | 3 | 3 | captured |
| The project's own pytest plugin | 2 | 5 | captured, then outside code for one project |
| A command line framework selects the function | 2 | 4 | the framework is outside code |
| An asynchronous test needs the captured runner mode | 1 | 3 | captured settings |
| A builtin gets an undecided number of arguments | 1 | 2 | captured |
| Equal branches use up the path limit | 1 | 1 | captured |
| A captured file is executed through its path | 1 | 1 | captured |
| Rows of a data frame | 1 | 1 | not in the captured source |
| A callback runs over an undecided collection | 1 | 1 | captured |
| Type facts of `functools.partial` | 1 | 1 | captured |

#### A library calls back an object that the project registered

Counts: `atlas_forbidden` 1, `prism_068` 1, `prism_124` 1, `prism_137` 8. The producer ends with
`finished` (9), `step limit` (1), `call depth limit` (1).

| Case | File | Base | Head | Source | Note |
| --- | --- | --- | --- | --- | --- |
| `prism_137` | `tests/test_color_bucket_logger.py` | 74:4–30 | 74:4–30 | `logger.addHandler(handler)` | registers a project handler |
| `prism_137` | `tests/test_color_bucket_logger.py` | 86:18–37 | 86:18–37 | `self.format(record)` | standard dispatch to the project formatter |
| `prism_137` | `color_bucket_logger/formatter.py` | 165:17–99 | 165:17–99 | `self.color_mapper.get_colors_for_record(record_context, self …` | call of the changed method |
| `prism_124` | `telegraph/utils.py` | 178:4–29 | 178:4–29 | `parser.feed(html_content)` | standard parser on literal text |
| `prism_068` | `full_yaml_metadata.py` | 23:8–34 | 23:8–34 | `md.preprocessors.register(` | Python-Markdown keeps and calls it |
| `atlas_forbidden` | `tests/test_ middleware.py` | 15:8–40 | 15:8–40 | `self.client.get("/secret-area/")` | Django runs the middleware |

Rule: Follow the documented callbacks of the standard library when the registered object is
tracked: a logger call to `Handler.handle`, `emit` and `Formatter.format`, and `HTMLParser.feed`
on literal text to `handle_starttag` and its relatives. Other frameworks stay undecided.

Needed as well: `test_stuff`: the outside `logging_tree.tree()` at 52, walked recursively at 46.

#### The content of a file decides the route

Counts: `life_registry` 1, `life_tokens` 1, `meridian_027` 2, `prism_250` 2. The producer ends
with `operation on constants that is not evaluated` (2),
`state carried between repeated iterations` (2), `dynamic parameter rows` (1), `dynamic namespace`
(1).

| Case | File | Base | Head | Source | Note |
| --- | --- | --- | --- | --- | --- |
| `prism_250` | `tests/conftest.py` | 19:16–37 | 19:16–37 | `dst.write(src.read())` | copies a captured sample |
| `prism_250` | `flake8_pytestrail.py` | 61:25–61 | 61:25–61 | `pycodestyle.readlines(self.filename)` | an outside reader returns its lines |
| `life_registry` | `tests/test_ast.py` | 11:45–62 | 11:45–62 | `ROOT.glob('*.py')` | the changed source file is itself the input text |
| `life_tokens` | `pressagio/predictor.py` | 86:15–23 | 86:15–23 | `locals()` | stops the import first, `property(**probability())` at 88 |
| `meridian_027` | `src/epyjson/ejson.py` | 112:16–28 | 112:16–28 | `json.load(f)` | see section 2 |

Rule: Read a captured text file when its path is built from `__file__` and constants. Only the
text is read. Nothing else about the file system is assumed.

Needed as well: `life_registry`: a separate evidence kind, because no changed operation runs;
`life_tokens`: `locals()` in a function without parameters; `prism_250`: a contract for
`pycodestyle.readlines`; `meridian_027`: a contract for `networkx.MultiGraph`.

#### The change runs in a child process

Counts: `horizon_234` 1, `prism_310` 8, `sem_expand` 1. The producer ends with `finished` (10).

| Case | File | Base | Head | Source | Note |
| --- | --- | --- | --- | --- | --- |
| `prism_310` | `tests/conftest.py` | 54:15–65 | 54:15–65 | `subprocess.run(f"{sys.executable} setup.py {cmd}",` | the text of `setup.py` is the literal at 16–22 |
| `sem_expand` | `tests/helpers.py` | 253:12–48 | 253:12–48 | `SimplePty.spawn(['python', example])` | then key events of `prompt_toolkit` |
| `horizon_234` | `tests/test_reduce.py` | 156:8–73 | 156:8–73 | `subprocess.run([sys.executable, '-m', 'pytest_cleanslate.red …` | then the result file of a nested pytest run |

Rule: Start a child from a literal command: the interpreter, a script whose whole text the test
writes, and its working directory. The script then runs as the main module of that child.

Needed as well: `sem_expand`: the key bindings of `prompt_toolkit`, which are outside;
`horizon_234`: the results of a nested pytest run, which are outside.

#### Reflection on a tracked function

Counts: `prism_072` 1, `prism_257` 2, `sem_schema` 4. The producer ends with `dynamic code` (4),
`finished` (1), `loop limit` (1), `branch limit` (1).

| Case | File | Base | Head | Source | Note |
| --- | --- | --- | --- | --- | --- |
| `prism_257` | `binfootprint/util.py` | 148:23–37 | 150:23–37 | `signature(fnc)` | stored for the hash of the arguments |
| `prism_257` | `binfootprint/util.py` | 162:13–47 | 164:13–47 | `self.fnc_sig.bind(*args, **kwargs)` | the arguments then reach `_dump` |
| `prism_072` | `python/llm_tool/tool.py` | 68:26–60 | 70:26–60 | `inspect.signature(func).parameters` | the annotation reaches `get_type_name` at 88 |
| `sem_schema` | `pyopenapi/operations.py` | 146:16–64 | 146:16–64 | `inspect.getmembers(endpoint, inspect.isfunction)` | then `strong_typing` evaluates annotations |

Rule: `inspect.signature` of a tracked function gives its parameter names, defaults and
annotations. `bind`, `apply_defaults` and `arguments` follow the call binding that the engine
already has.

Needed as well: `test_cache_integral`: type facts of `functools.partial`.

#### An expected failure is given to an outside call

Counts: `prism_227` 1, `prism_242` 1, `sem_parser` 1. The producer ends with `finished` (3).

| Case | File | Base | Head | Source | Note |
| --- | --- | --- | --- | --- | --- |
| `prism_242` | `tests/test_notifier.py` | 101:20–25 | 101:20–25 | `1 / 0` | raises the expected error after the block was entered |
| `sem_parser` | `fastapi_sa_orm_filter/main.py` | 73:12–90 | 73:12–90 | `raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, …` | raises the expected error |
| `prism_227` | `purger/__main__.py` | 70:12–62 | 71:12–62 | `raise Exception(f"HTTP error: {res.status_code}.")` | raises the expected error, below the change |

Rule: Let an outside call raise the expected exception only when no captured statement raises it
on the path where every outside call returns.

Needed as well: `sem_parser`: the rule for equal branches.

Tried on a scratch copy: it proves one in `prism_227` (confirmed), one in `prism_242`
(conditional). No definition with an unaffected label gains a proof.

Control: without any such split, one definition with an unaffected label would gain a proof,
`test_should_fail_if_input_is_not_found` in `meridian_356`.

#### The project's own pytest plugin

Counts: `horizon_189` 4, `safe_color` 1. The producer ends with `fixture without a definition`
(4), `parameter without an argument` (1).

| Case | File | Base | Head | Source | Note |
| --- | --- | --- | --- | --- | --- |
| `horizon_189` | `pyproject.toml` | 44:0–40 | 44:0–40 | `django = "pytest_pexpect.pexpect_plugin"` | the entry point |
| `horizon_189` | `tests/test_pexpect.py` | 40:4–37 | 40:4–37 | `test_make_pexpects(make_pexpects)` | only the plugin defines this fixture |
| `safe_color` | `setup.py` | 55:17–72 | 55:17–72 | `{"pytest11": ["image_diff = pytest_image_diff.plugin"]}` | the entry point |
| `safe_color` | `pytest_image_diff/image_diff.py` | 57:7–28 | 57:7–28 | `im.mode == color_mode` | then a value of an outside image |

Rule: Load the module that a literal `pytest11` entry point in the captured project metadata
names, as a plugin whose fixtures the tests can request. The reach producer receives only Python
files today, so `pyproject.toml` has to be passed in.

Needed as well: `safe_color`: the mode of an image that Pillow creates, which is outside.

Tried on a scratch copy: it proves four in `horizon_189` (confirmed). No definition with an
unaffected label gains a proof.

#### A command line framework selects the function

Counts: `atlas_preprocess` 2, `prism_102` 2. The producer ends with
`dynamic code in a received function` (4).

| Case | File | Base | Head | Source | Note |
| --- | --- | --- | --- | --- | --- |
| `prism_102` | `tests/test_cli.py` | 12:10–64 | 12:10–64 | `runner.invoke(hscli.cli, '-nv eval -e THIS .'.split())` | literal arguments |
| `atlas_preprocess` | `tests/test_preprocess.py` | 58:17–31 | 58:17–31 | `runner.invoke(` | arguments from a fixture |

Rule: Give `CliRunner.invoke` a written contract: a literal argument list goes through the
captured group and command decorators to one function with bound options. No shell and no
environment is assumed.

Needed as well: `atlas_preprocess`: rows of a data frame.

#### An asynchronous test needs the captured runner mode

Counts: `sem_parser` 3. The producer ends with `coroutine test without a runner` (3).

| Case | File | Base | Head | Source | Note |
| --- | --- | --- | --- | --- | --- |
| `sem_parser` | `pytest.ini` | 5:0–19 | 5:0–19 | `asyncio_mode = auto` | the setting |
| `sem_parser` | `tests/conftest.py` | 73:0–50 | 73:0–50 | `async def session(create_session) -> AsyncSession:` | a coroutine fixture with the plain decorator |
| `sem_parser` | `tests/test_join_filter.py` | 6:0–85 | 6:0–85 | `async def test_relation_search(session, get_custom_company_f …` | a coroutine test without a marker |

Rule: Read `asyncio_mode = auto` from the captured runner settings. The asyncio plugin then awaits
every coroutine test and fixture, also without its own marker. The settings file has to be passed
in for this as well.

Needed as well: `sem_parser`: the rule for equal branches.

Tried on a scratch copy: it proves none of the missed definitions. Three of them then stop at
`branch limit`. No definition with an unaffected label gains a proof.

#### A builtin gets an undecided number of arguments

Counts: `horizon_005` 2. The producer ends with `dynamic call arguments` (2).

| Case | File | Base | Head | Source | Note |
| --- | --- | --- | --- | --- | --- |
| `horizon_005` | `pandance/pandance.py` | 198:42–65 | 198:42–65 | `zip(*index_association)` | the list was filled from an outside search tree |

Rule: A builtin that calls no project code returns an undecided value when the number of its
arguments is undecided.

Needed as well: `horizon_005`: the rule for equal branches.

Tried on a scratch copy: it proves none of the missed definitions. Two of them then stop at
`branch limit`. No definition with an unaffected label gains a proof.

#### Equal branches use up the path limit

Counts: `prism_242` 1. The producer ends with `branch limit` (1).

| Case | File | Base | Head | Source | Note |
| --- | --- | --- | --- | --- | --- |
| `prism_242` | `telegram_notifier/__init__.py` | 84:7–46 | 84:7–46 | `config.has_option("DEFAULT", "chat_id")` | asked again for each of three blocks |

Rule: When a callee returns the same immutable value on several undecided branches and changed
nothing that its caller can see, continue once. A larger limit alone is the weaker form of the
same rule.

Tried on a scratch copy: it proves one in `prism_242` (conditional). No definition with an
unaffected label gains a proof.

#### A captured file is executed through its path

Counts: `prism_157` 1. The producer ends with `finished` (1).

| Case | File | Base | Head | Source | Note |
| --- | --- | --- | --- | --- | --- |
| `prism_157` | `tests/test_static_analysis.py` | 34:11–82 | 34:11–82 | `importlib.util.spec_from_file_location("test_launch", launch …` | the path ends in a constant |
| `prism_157` | `tests/fixtures/topic_relays.launch.py` | 10:4–72 | 10:4–72 | `l.topic_relay(from_="/input/camera", to="/output/camera", la …` | reaches the change |

Rule: `spec_from_file_location` with a path built from `__file__` and constants names one captured
file. `exec_module` runs its body as a new module.

Tried on a scratch copy: it proves one in `prism_157` (conditional). No definition with an
unaffected label gains a proof.

#### Rows of a data frame

Counts: `horizon_005` 1. The producer ends with `finished` (1).

| Case | File | Base | Head | Source | Note |
| --- | --- | --- | --- | --- | --- |
| `horizon_005` | `pandance/pandance.py` | 715:21–72 | 717:21–72 | `query_min <= lookup_max and query_max >= lookup_min` | depends on minimum and maximum of outside columns |

Rule: None. The values come from `pandas`, and a hand-made model of it would carry the result.

#### A callback runs over an undecided collection

Counts: `horizon_005` 1. The producer ends with `untracked callback iteration` (1).

| Case | File | Base | Head | Source | Note |
| --- | --- | --- | --- | --- | --- |
| `horizon_005` | `pandance/pandance.py` | 745:8–93 | 747:8–93 | `lambda row: _get_ineq_match_results(match_entries, lookup, l …` | mapped over `query.values` |
| `horizon_005` | `test/test_ops.py` | 405:22–90 | 405:22–90 | `dance.theta_join(df_a, df_b, on='val', condition=lambda x, y …` | the later call that reaches the change |

Rule: A callback over a collection of unknown size runs zero times or at least once with undecided
items. Both continue.

Tried on a scratch copy: it proves one in `horizon_005` (confirmed). No definition with an
unaffected label gains a proof.

#### Type facts of `functools.partial`

Counts: `prism_257` 1. The producer ends with `branch limit` (1).

| Case | File | Base | Head | Source | Note |
| --- | --- | --- | --- | --- | --- |
| `prism_257` | `tests/test_binfootprint.py` | 212:23–54 | 212:23–54 | `binfootprint.dump(partial_of_f)` | six partials in turn |
| `prism_257` | `binfootprint/binfootprint.py` | 442:9–33 | 442:9–33 | `hasattr(ob, "__bfkey__")` | the last question before the change |

Rule: A tracked partial is an instance of `functools.partial`. It is no instance of the other
builtin types, and a name that neither it nor its type defines is absent.

## 4. Rules by independent projects

Projects are those where the captured source and the documented standard library could close at
least one definition. That count is a judgment unless the last column shows a trial. First counts
the definitions of these projects that stop here first. Later counts definitions that need the
rule after another one, so they appear in two rows. Trials ran on all 404 labelled definitions of
the 32 projects with a miss, on a scratch copy of an earlier producer version,
`f772299247dc9db6…`.

| Transition | Projects | First | Later | Cases | Trial |
| --- | ---: | ---: | ---: | --- | --- |
| Equal branches use up the path limit | 3 | 1 | 6 | `sem_parser`, `horizon_005`, `prism_242` | closes one, no unaffected definition gains a proof |
| An expected failure is given to an outside call | 3 | 3 | 0 | `prism_242`, `sem_parser`, `prism_227` | closes two, no unaffected definition gains a proof |
| A library calls back an object that the project registered | 2 | 9 | 0 | `prism_137`, `prism_124` | not tried |
| Reflection on a tracked function | 2 | 3 | 0 | `prism_257`, `prism_072` | not tried |
| The change runs in a child process | 1 | 8 | 0 | `prism_310` | not tried |
| The project's own pytest plugin | 1 | 4 | 0 | `horizon_189` | closes four, no unaffected definition gains a proof |
| An asynchronous test needs the captured runner mode | 1 | 3 | 0 | `sem_parser` | closes none alone, no unaffected definition gains a proof |
| A builtin gets an undecided number of arguments | 1 | 2 | 0 | `horizon_005` | closes none alone, no unaffected definition gains a proof |
| Type facts of `functools.partial` | 1 | 1 | 1 | `prism_257` | not tried |
| A callback runs over an undecided collection | 1 | 1 | 0 | `horizon_005` | closes one, no unaffected definition gains a proof |
| A captured file is executed through its path | 1 | 1 | 0 | `prism_157` | closes one, no unaffected definition gains a proof |
| The content of a file decides the route | 1 | 1 | 0 | `life_tokens` | not tried |
| A command line framework selects the function | 0 | 0 | 0 | none without an outside contract | not tried |
| Rows of a data frame | 0 | 0 | 0 | none without an outside contract | not tried |

The producer already has three rules that this trace asked for: the argument order of a patched
test, the named tuple as a dictionary key and both ways out of an outside context manager.

The engine rules with a trial were also switched on together: a larger branch limit, the callback
over an undecided collection, the expected failure rule, the undecided argument count. That proves
five more missed definitions and no unaffected one. One of them needs two rules at once:
`test_fail_relation_filter` in `sem_parser`. The plugin, path and runner mode trials edit the
captured text in memory instead, so they are not part of this count.

## Limits

* The labels are draft source judgments. Human review is pending.
* A stop is the first one that this producer meets. A later step may stop again, as the notes on
  further needs show.
* Trials ran on scratch copies of the producer. They show an effect on this history and are no
  part of the results.
