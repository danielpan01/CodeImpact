"""Text for the evaluator: pytest, unittest and unittest.mock.

An `assert` in this text follows the same rule as one in captured source: a decided condition
raises, an undecided one is assumed to hold.
"""

PYTEST = """
import re

class OutcomeException(BaseException):
    def __init__(self, msg=None, pytrace=True):
        super().__init__(msg)
        self.msg = msg

class Failed(OutcomeException):
    pass

def fail(reason="", pytrace=True, msg=None):
    raise Failed(reason)

def skip(reason="", *, allow_module_level=False, msg=None):
    _skip_row(reason)

def xfail(reason=""):
    _skip_row(reason)

def importorskip(modname, minversion=None, reason=None, **kw):
    return _import(modname)

class ExceptionInfo:
    value = type = tb = None
    def _fill(self, kind, value, trace):
        self.type, self.value, self.tb = kind, value, trace
    @property
    def typename(self):
        return self.type.__name__
    def exconly(self, tryshort=False):
        return f"{self.type.__name__}: {self.value}"
    def errisinstance(self, exc):
        return isinstance(self.value, exc)
    def match(self, regexp):
        assert re.search(regexp, str(self.value))
        return True

class _Raises:
    def __init__(self, expected, match, check=None):
        self.expected, self.match, self.check, self.info = expected, match, check, None
    def __enter__(self):
        self.info = ExceptionInfo()
        _expect(BaseException if self.expected is None else self.expected)
        return self.info
    def __exit__(self, kind, value, trace):
        _expect()
        if kind is None:
            fail("DID NOT RAISE")
        if self.expected is not None and not issubclass(kind, self.expected):
            return False
        if self.check is not None and not self.check(value):
            return False
        self.info._fill(kind, value, trace)
        if self.match is not None:
            self.info.match(self.match)
        return True

def raises(expected_exception=None, *args, match=None, check=None, **kwargs):
    if not args:
        if kwargs:
            raise TypeError("Unexpected keyword arguments passed to pytest.raises")
        return _Raises(expected_exception, match, check)
    with _Raises(expected_exception, None) as info:
        args[0](*args[1:], **kwargs)
    return info

class _Warns:
    def __init__(self, expected, match):
        self._expected, self._match = expected, match
        self.list = _undecided("recorded warnings", list)
    def __enter__(self):
        _listen()
        return self.list
    def __exit__(self, kind, value, trace):
        if kind is not None and not issubclass(kind, Exception):
            _unlisten()
        elif not _heard(self._expected, self._match):
            if kind is not None:
                _differs("an exception in pytest.warns")
            fail("DID NOT WARN")
        return False

def warns(expected_warning=Warning, *args, match=None, **kwargs):
    if not args:
        if kwargs:
            raise TypeError("Unexpected keyword arguments passed to pytest.warns")
        return _Warns(expected_warning, match)
    with _Warns(expected_warning, None):
        return args[0](*args[1:], **kwargs)

def deprecated_call(*args, **kwargs):
    kinds = DeprecationWarning, PendingDeprecationWarning, FutureWarning
    return warns(kinds, *args, **kwargs)

class approx:
    def __init__(self, expected, rel=None, abs=None, nan_ok=False):
        self.expected, self.rel, self.abs, self.nan_ok = expected, rel, abs, nan_ok
    def _near(self, actual, expected):
        if isinstance(expected, (str, bytes)) or expected is None:
            return actual == expected
        if isinstance(expected, dict):
            return actual.keys() == expected.keys() and all(
                self._near(actual[key], value) for key, value in expected.items()
            )
        if isinstance(expected, (list, tuple)):
            return len(actual) == len(expected) and all(
                self._near(a, e) for a, e in zip(actual, expected)
            )
        if actual == expected:
            return True
        rel = 1e-6 if self.rel is None else self.rel
        low = 1e-12 if self.abs is None else self.abs
        limit = low if self.abs is not None and self.rel is None else max(rel * _abs(expected), low)
        return _abs(actual - expected) <= limit
    def __eq__(self, actual):
        return self._near(actual, self.expected)
    def __ne__(self, actual):
        return not self == actual
    def __repr__(self):
        return f"approx({self.expected!r})"

class ParameterSet:
    def __init__(self, values, marks, id):
        self.values, self.marks, self.id = values, marks, id

def param(*values, marks=(), id=None):
    return ParameterSet(values, marks if isinstance(marks, (list, tuple)) else [marks], id)

class Mark:
    def __init__(self, name, args=(), kwargs=None):
        self.name, self.args, self.kwargs = name, args, kwargs or {}
    def with_args(self, *args, **kwargs):
        return Mark(self.name, self.args + args, {**self.kwargs, **kwargs})
    def __call__(self, *args, **kwargs):
        if len(args) == 1 and not kwargs and _can_mark(args[0]):
            _store_mark(args[0], self)
            return args[0]
        return self.with_args(*args, **kwargs)

MarkDecorator = Mark

class _Marks:
    def __getattr__(self, name):
        return Mark(name)

mark = _Marks()

class FixtureDef:
    def __init__(self, scope, params, autouse, ids, name):
        self.scope, self.autouse, self.ids, self.name = scope, autouse, ids, name
        self.params = None if params is None else list(params)
        self.func = None
    def __call__(self, func):
        made = FixtureDef(self.scope, self.params, self.autouse, self.ids, self.name)
        made.func = func
        return made
    def __get__(self, obj, cls=None):
        return self

def fixture(fixture_function=None, *, scope="function", params=None, autouse=False,
            ids=None, name=None, **kw):
    for key in kw:
        if key != "loop_scope":
            raise TypeError(f"fixture() got an unexpected keyword argument {key!r}")
    made = FixtureDef(scope, params, autouse, ids, name)
    return made if fixture_function is None else made(fixture_function)

yield_fixture = fixture

class MonkeyPatch:
    def __init__(self):
        self._undo = []
    @classmethod
    def context(cls):
        return _PatchContext(cls())
    def setattr(self, target, name, value=_MISSING, raising=True):
        if value is _MISSING:
            path, _, attribute = target.rpartition(".")
            target, name, value = _resolve(path), attribute, name
        if raising and not _holds(target, name):
            raise AttributeError(f"{target!r} has no attribute {name!r}")
        self._undo.append(_replace_attribute(target, name, value))
    def delattr(self, target, name=_MISSING, raising=True):
        if name is _MISSING:
            path, _, name = target.rpartition(".")
            target = _resolve(path)
        if not _holds(target, name):
            if raising:
                raise AttributeError(name)
            return
        self._undo.append(_replace_attribute(target, name, _MISSING))
    def setitem(self, dic, name, value):
        old = dic.get(name, _MISSING)
        dic[name] = value
        def undo():
            if old is _MISSING:
                dic.pop(name, None)
            else:
                dic[name] = old
        self._undo.append(undo)
    def delitem(self, dic, name, raising=True):
        if name not in dic:
            if raising:
                raise KeyError(name)
            return
        old = dic[name]
        del dic[name]
        def undo():
            dic[name] = old
        self._undo.append(undo)
    def setenv(self, name, value, prepend=None):
        import os
        if not isinstance(value, str):
            value = str(value)
        self.setitem(os.environ, name, value)
    def delenv(self, name, raising=True):
        import os
        self.delitem(os.environ, name, raising)
    def syspath_prepend(self, path):
        import sys
        sys.path.insert(0, path)
    def chdir(self, path):
        import os
        os.chdir(path)
    def undo(self):
        while self._undo:
            self._undo.pop()()

class _PatchContext:
    def __init__(self, patch):
        self._patch = patch
    def __enter__(self):
        return self._patch
    def __exit__(self, *info):
        self._patch.undo()

class _Request:
    def __init__(self, item, scope):
        self._item, self.scope = item, scope
    def getfixturevalue(self, name):
        return _fixture_value(name)
    def addfinalizer(self, finalizer):
        _add_finalizer(self, finalizer)
    def applymarker(self, marker):
        pass
    def __getattr__(self, name):
        if name == "param":
            raise AttributeError("param")
        return _undecided(f"request.{name}", None)
"""

UNITTEST = """
class SkipTest(Exception):
    pass

def _skipping(condition, negated):
    def decorate(item):
        _store_skip(item, condition, negated)
        return item
    return decorate

def skip(reason):
    return _skipping(True, False)

def skipIf(condition, reason):
    return _skipping(condition, False)

def skipUnless(condition, reason):
    return _skipping(condition, True)

def expectedFailure(item):
    item.__unittest_expecting_failure__ = True
    return item

class _Expected:
    def __init__(self, case, expected, regex=None):
        self._case, self._expected, self._regex = case, expected, regex
        self.exception = None
    def __enter__(self):
        _expect(self._expected)
        return self
    def __exit__(self, kind, value, trace):
        _expect()
        if kind is None:
            raise self._case.failureException("not raised")
        if not issubclass(kind, self._expected):
            return False
        self.exception = value
        if self._regex is not None:
            import re
            assert re.search(self._regex, str(value))
        return True

class _Recorded:
    def __init__(self, label, expected=None, match=None, quiet=False):
        self._expected, self._match, self._quiet = expected, match, quiet
        self.output = _undecided(f"{label}.output", list)
        self.records = _undecided(f"{label}.records", list)
        self.warnings = _undecided(f"{label}.warnings", list)
        self.warning = _undecided(f"{label}.warning", None)
    def __enter__(self):
        _listen()
        return None if self._quiet else self
    def __exit__(self, kind, value, trace):
        if kind is not None:
            _unlisten()
        elif _heard(self._expected, self._match) == self._quiet:
            raise AssertionError("not triggered")
        return False

class _SubTest:
    def __enter__(self):
        pass
    def __exit__(self, *info):
        return False

class TestCase:
    failureException = AssertionError
    longMessage = True
    maxDiff = 640
    def __init__(self, methodName="runTest"):
        self._testMethodName, self._cleanups = methodName, []
    def setUp(self):
        pass
    def tearDown(self):
        pass
    @classmethod
    def setUpClass(cls):
        pass
    @classmethod
    def tearDownClass(cls):
        pass
    def addCleanup(self, function, /, *args, **kwargs):
        self._cleanups.append((function, args, kwargs))
    @classmethod
    def addClassCleanup(cls, function, /, *args, **kwargs):
        pass
    def doCleanups(self):
        while self._cleanups:
            function, args, kwargs = self._cleanups.pop()
            function(*args, **kwargs)
    def enterContext(self, manager):
        value = manager.__enter__()
        self.addCleanup(manager.__exit__, None, None, None)
        return value
    def id(self):
        return f"{self.__class__.__name__}.{self._testMethodName}"
    def shortDescription(self):
        return None
    def skipTest(self, reason):
        _skip_row(reason)
    def subTest(self, msg=None, **params):
        return _SubTest()
    def fail(self, msg=None):
        raise self.failureException(msg)
    def assertTrue(self, expr, msg=None):
        assert expr
    def assertFalse(self, expr, msg=None):
        assert not expr
    def assertEqual(self, first, second, msg=None):
        assert first == second
    def assertNotEqual(self, first, second, msg=None):
        assert first != second
    def assertIs(self, expr1, expr2, msg=None):
        assert expr1 is expr2
    def assertIsNot(self, expr1, expr2, msg=None):
        assert expr1 is not expr2
    def assertIsNone(self, obj, msg=None):
        assert obj is None
    def assertIsNotNone(self, obj, msg=None):
        assert obj is not None
    def assertIn(self, member, container, msg=None):
        assert member in container
    def assertNotIn(self, member, container, msg=None):
        assert member not in container
    def assertIsInstance(self, obj, cls, msg=None):
        assert isinstance(obj, cls)
    def assertNotIsInstance(self, obj, cls, msg=None):
        assert not isinstance(obj, cls)
    def assertGreater(self, a, b, msg=None):
        assert a > b
    def assertGreaterEqual(self, a, b, msg=None):
        assert a >= b
    def assertLess(self, a, b, msg=None):
        assert a < b
    def assertLessEqual(self, a, b, msg=None):
        assert a <= b
    def assertAlmostEqual(self, first, second, places=None, msg=None, delta=None):
        if first == second:
            return
        if delta is not None:
            assert abs(first - second) <= delta
        else:
            assert round(abs(first - second), 7 if places is None else places) == 0
    def assertNotAlmostEqual(self, first, second, places=None, msg=None, delta=None):
        if delta is not None:
            assert not (first == second) and abs(first - second) > delta
        else:
            assert round(abs(first - second), 7 if places is None else places) != 0
    def assertCountEqual(self, first, second, msg=None):
        first, second = list(first), list(second)
        assert len(first) == len(second)
        for item in first:
            assert item in second
            second.remove(item)
    def assertDictContainsSubset(self, subset, dictionary, msg=None):
        for key, value in subset.items():
            assert key in dictionary and dictionary[key] == value
    def assertRegex(self, text, expected_regex, msg=None):
        import re
        assert re.search(expected_regex, text)
    def assertNotRegex(self, text, unexpected_regex, msg=None):
        import re
        assert not re.search(unexpected_regex, text)
    def assertRaises(self, expected_exception, *args, **kwargs):
        context = _Expected(self, expected_exception)
        if not args:
            return context
        with context:
            args[0](*args[1:], **kwargs)
    def assertRaisesRegex(self, expected_exception, expected_regex, *args, **kwargs):
        context = _Expected(self, expected_exception, expected_regex)
        if not args:
            return context
        with context:
            args[0](*args[1:], **kwargs)
    def assertWarns(self, expected_warning, *args, **kwargs):
        return self.assertWarnsRegex(expected_warning, None, *args, **kwargs)
    def assertWarnsRegex(self, expected_warning, expected_regex, *args, **kwargs):
        context = _Recorded("assertWarns()", expected_warning, expected_regex)
        if not args:
            return context
        with context:
            args[0](*args[1:], **kwargs)
    def assertLogs(self, logger=None, level=None):
        return _Recorded("assertLogs()")
    def assertNoLogs(self, logger=None, level=None):
        _since(10, "assertNoLogs")
        return _Recorded("assertNoLogs()", quiet=True)
    assertListEqual = assertTupleEqual = assertSetEqual = assertDictEqual = assertEqual
    assertSequenceEqual = assertMultiLineEqual = assertItemsEqual = assertEqual
    assertEquals = assertEqual
    assertNotEquals = assertNotEqual
    assert_ = assertTrue
    assertRaisesRegexp = assertRaisesRegex
    assertRegexpMatches = assertRegex
    assertAlmostEquals = assertAlmostEqual

class IsolatedAsyncioTestCase(TestCase):
    async def asyncSetUp(self):
        pass
    async def asyncTearDown(self):
        pass
    def addAsyncCleanup(self, func, /, *args, **kwargs):
        self._cleanups.append((lambda: _drive(func(*args, **kwargs)), (), {}))
"""

MOCK = """
import functools
import asyncio
import inspect

class _Named:
    def __init__(self, name):
        self.name = name
    def __repr__(self):
        return f"sentinel.{self.name}"

class _Sentinels:
    def __getattr__(self, name):
        made = _Named(name)
        setattr(self, name, made)
        return made

sentinel = _Sentinels()
DEFAULT = sentinel.DEFAULT

class _Any:
    def __eq__(self, other):
        return True
    def __ne__(self, other):
        return False
    def __repr__(self):
        return "<ANY>"

ANY = _Any()

class _Call:
    def __init__(self, name="", args=(), kwargs=None, two=False, path=None, above=None):
        self._name, self.args, self.kwargs = name, args, kwargs or {}
        self._two, self._path, self._above = two, name if path is None else path, above
    def __call__(self, *args, **kwargs):
        return _Call(self._path, args, kwargs, path=self._path + "()", above=self)
    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return _Call(path=f"{self._path}.{name}" if self._path else name, above=self)
    def _row(self):
        return (self.args, self.kwargs) if self._two else (self._name, self.args, self.kwargs)
    def _parts(self, other):
        # Another call or tuple as a name, arguments and keywords.
        if isinstance(other, _Call):
            return other._name, other.args, other.kwargs
        if len(other) == 3:
            return other
        if len(other) == 0:
            return "", (), {}
        first, last = other[0], other[-1]
        if len(other) == 2 and not isinstance(first, str):
            return "", first, last
        if len(other) == 1 and isinstance(first, str):
            return first, (), {}
        name = first if len(other) == 2 else ""
        return (name, last, {}) if isinstance(last, tuple) else (name, (), last)
    def __eq__(self, other):
        if not isinstance(other, (_Call, tuple)):
            return NotImplemented
        if isinstance(other, tuple) and len(other) > 3:
            return False
        name, args, kwargs = self._parts(other)
        if self._name and name != self._name:
            return False
        return (args, kwargs) == (self.args, self.kwargs)
    def __getitem__(self, index):
        return self._row()[index]
    def __iter__(self):
        return iter(self._row())
    def __len__(self):
        return len(self._row())
    def __repr__(self):
        return f"call{self.args!r}{self.kwargs!r}"

call = _Call()

class _Calls(list):
    def __contains__(self, value):
        if not isinstance(value, list):
            return any(value is item or item == value for item in self)
        size = len(value)
        return any(self[i : i + size] == value for i in range(len(self) - size + 1))

class _Magic:
    # A magic method. The mock behind it is made when it is needed.
    def __init__(self, name, value=DEFAULT, effect=None):
        self._name, self._value, self._effect = name, value, effect
    def __get__(self, obj, cls=None):
        if obj is None:
            return self
        magics = obj.__dict__["_magics"]
        if self._name not in magics:
            kind = AsyncMock if self._name in _AWAITED else MagicMock
            made = kind(parent=obj, _new_name=self._name)
            made.__dict__["_result"] = self._value
            made.__dict__["side_effect"] = self._effect and self._effect(obj)
            magics[self._name] = made
        found = magics[self._name]
        return found if _is_mock(found) else functools.partial(found, obj)
    def __set__(self, obj, value):
        obj.__dict__["_magics"][self._name] = value

def _given(obj, name):
    return obj.__dict__["_magics"][name].__dict__["_result"]

def _equal(obj):
    def __eq__(other):
        value = _given(obj, "__eq__")
        return value if value is not DEFAULT else True if obj is other else NotImplemented
    return __eq__

def _unequal(obj):
    def __ne__(other):
        if _given(obj, "__ne__") is not DEFAULT:
            return DEFAULT
        return False if obj is other else NotImplemented
    return __ne__

def _items(obj):
    def __iter__():
        value = _given(obj, "__iter__")
        return iter([]) if value is DEFAULT else iter(value)
    return __iter__

def _later_items(obj):
    def __aiter__():
        value = _given(obj, "__aiter__")
        return _async_items([] if value is DEFAULT else value)
    return __aiter__

async def _async_items(items):
    for item in items:
        yield item

_AWAITED = ("__aenter__", "__aexit__", "__anext__")
_magic_methods = {
    name: _Magic(name) for name in (
        "__enter__", "__getitem__", "__setitem__", "__delitem__", "__next__", "__aenter__",
        "__anext__", "__add__", "__radd__", "__iadd__", "__sub__", "__rsub__", "__isub__",
        "__mul__", "__rmul__", "__imul__", "__truediv__", "__rtruediv__", "__itruediv__",
        "__floordiv__", "__rfloordiv__", "__mod__", "__rmod__", "__pow__", "__rpow__",
        "__matmul__", "__divmod__", "__and__", "__or__", "__xor__", "__lshift__", "__rshift__",
        "__iand__", "__ior__", "__neg__", "__pos__", "__abs__", "__invert__", "__round__",
        "__trunc__", "__floor__", "__ceil__",
    )
}
_magic_methods.update({
    name: _Magic(name, value) for name, value in (
        ("__exit__", False), ("__aexit__", False), ("__len__", 0), ("__contains__", False),
        ("__bool__", True), ("__int__", 1), ("__float__", 1.0), ("__complex__", 1j),
        ("__index__", 1), ("__lt__", NotImplemented), ("__gt__", NotImplemented),
        ("__le__", NotImplemented), ("__ge__", NotImplemented),
    )
})
_magic_methods.update({
    "__eq__": _Magic("__eq__", effect=_equal), "__ne__": _Magic("__ne__", effect=_unequal),
    "__iter__": _Magic("__iter__", effect=_items),
    "__aiter__": _Magic("__aiter__", effect=_later_items),
    "__str__": _Magic("__str__", effect=lambda obj: lambda: _undecided("str(mock)", str)),
    "__hash__": _Magic("__hash__", effect=lambda obj: lambda: id(obj)),
})
_COUNTS = ("called", "call_count", "call_args", "call_args_list", "await_count", "await_args",
           "await_args_list")
_LISTS = ("mock_calls", "method_calls")

class NonCallableMock:
    _supported = {}
    def __new__(cls, /, *args, **kwargs):
        bases = (cls,)
        for spec in (kwargs.get("spec_set"), kwargs.get("spec"), *args[:1]):
            if _shape_of(spec) not in ("none", "class") and not issubclass(cls, _Awaited):
                if asyncio.iscoroutinefunction(spec):
                    bases = (_Awaited, cls)
        return object.__new__(_own_class(cls.__name__, bases, {"_base": cls, **cls._supported}))
    def __init__(self, spec=None, wraps=None, name=None, spec_set=None, parent=None,
                 _spec_state=None, _new_name="", _new_parent=None, unsafe=False, **kwargs):
        data = self.__dict__
        data["_children"], data["_magics"], data["_checks"] = {}, {}, None
        data["_label"], data["_name"], data["_parent"] = name, _new_name, parent
        data["_method"], data["_wraps"], data["_unsafe"] = False, wraps, unsafe
        data["_auto"] = False
        data["side_effect"], data["_result"] = None, DEFAULT
        strict = _shape_of(spec_set) != "none"
        self._specify(spec_set if strict else spec, strict)
        self._clear()
        self.configure_mock(**kwargs)
    def _specify(self, spec, strict):
        data = self.__dict__
        if _is_mock(spec):
            raise TypeError("Cannot spec a Mock object")
        data["_spec"], data["_strict"], data["_signature"] = spec, strict, None
        shape = _shape_of(spec)
        names = data["_spec_names"] = None if shape == "none" else _names_of(spec)
        data["_spec_class"] = spec if shape in ("class", "outside") else (
            type(spec) if shape == "object" else None
        )
        if names is not None:
            for name in self._supported:
                if name not in names and name in type(self).__dict__:
                    delattr(type(self), name)
        if shape == "object" and (inspect.isfunction(spec) or inspect.ismethod(spec)):
            data["_signature"] = inspect.signature(spec)
    def mock_add_spec(self, spec, spec_set=False):
        self._specify(spec, spec_set)
    def _clear(self):
        data = self.__dict__
        data["called"], data["call_count"], data["call_args"] = False, 0, None
        data["await_count"], data["await_args"] = 0, None
        for name in ("call_args_list", "await_args_list", *_LISTS):
            data[name] = _Calls()
        data["_unsure"] = data["_unsure_lists"] = False
    def _received(self):
        # Outside code can call and change a mock that it gets. Return what it still leads to.
        data = self.__dict__
        if data["_unsure"] and data["side_effect"] is None:
            return ()
        held = [data["side_effect"], data["_wraps"], data["_spec_class"]]
        for name in (*_COUNTS, *_LISTS):
            data[name] = _undecided(f"mock.{name}", None)
        data["_unsure"] = data["_unsure_lists"] = True
        data["side_effect"] = data["_wraps"] = None
        for table in (data["_children"], data["_magics"], {"_result": data["_result"]}):
            for name, value in list(table.items()):
                if _is_mock(value):
                    held.extend(value._received())
                elif value is not _MISSING and value is not DEFAULT:
                    held.append(value)
                    table[name] = _undecided(f"mock.{name}", None)
        if not _is_mock(data["_result"]):
            data["_result"] = _undecided("mock()", None)
        above = data["_parent"]
        while above is not None:
            above = above.__dict__
            above["_unsure_lists"] = True
            for name in _LISTS:
                above[name] = _undecided(f"mock.{name}", None)
            above = above["_parent"]
        return tuple(held)
    def configure_mock(self, **kwargs):
        for path, value in sorted(kwargs.items(), key=lambda item: item[0].count(".")):
            *way, last = path.split(".")
            target = self
            for name in way:
                target = getattr(target, name)
            setattr(target, last, value)
    def _child(self, name):
        data, kind = self.__dict__, type(self)._base
        listed = data["_spec_names"] is not None and name in data["_spec_names"]
        if _is_async(data["_spec"], name):
            kind = AsyncMock
        elif isinstance(self, _Awaited):
            kind = MagicMock if listed else AsyncMock
        elif not issubclass(kind, Mock):
            kind = MagicMock if issubclass(kind, NonCallableMagicMock) else Mock
        made = kind(parent=self, _new_name=name)
        made.__dict__["_method"] = name != "()"
        if data["_auto"]:
            signature = _signature_in(data["_spec"], name)
            made.__dict__["_checks"] = made.__dict__["_signature"] = signature
        return made
    def _adopt(self, value, name):
        # An unnamed mock reports its calls to the mock that it is assigned to.
        value = _behind(value)
        if not _is_mock(value):
            return
        data, above = value.__dict__, self
        if data["_label"] or data["_name"] or data["_parent"] is not None:
            return
        while above is not None:
            if above is value:
                return
            above = above.__dict__["_parent"]
        data["_parent"], data["_name"], data["_method"] = self, name, name.isidentifier()
    @property
    def return_value(self):
        data = self.__dict__
        if data["_result"] is DEFAULT:
            data["_result"] = self._child("()")
        return data["_result"]
    @return_value.setter
    def return_value(self, value):
        self.__dict__["_result"] = value
        self._adopt(value, "()")
    def __getattr__(self, name):
        data = self.__dict__
        if name in data["_children"]:
            found = data["_children"][name]
            if found is _MISSING:
                raise AttributeError(name)
            return found
        names = data["_spec_names"]
        if name.startswith("__") and name.endswith("__"):
            raise AttributeError(name)
        if names is not None and name not in names:
            raise AttributeError(f"Mock object has no attribute {name!r}")
        if names is None and not data["_unsafe"]:
            if name.startswith(("assert", "assret", "asert", "aseert", "assrt")):
                raise AttributeError(f"{name!r} is not a valid assertion")
            if f"assert_{name}" in _ASSERTIONS:  # refused since Python 3.12
                return _undecided(f"mock.{name}", None)
        child = self._child(name)
        if data["_wraps"] is not None:
            child.__dict__["_wraps"] = getattr(data["_wraps"], name)
        data["_children"][name] = child
        return child
    def __setattr__(self, name, value):
        data = self.__dict__
        names = data["_spec_names"]
        if name == "return_value":
            data["_result"] = value
            self._adopt(value, "()")
        elif name == "side_effect":
            data["side_effect"] = _effects(value)
        elif name in _COUNTS or name in _LISTS:
            data[name] = value
        elif name == "__class__":
            data["_spec_class"] = value
        elif names is not None and name not in names and (data["_strict"] or name in _supports):
            raise AttributeError(f"Mock object has no attribute {name!r}")
        elif name in _supports:
            if name not in type(self).__dict__:
                setattr(type(self), name, _Magic(name))
            data["_magics"][name] = value
            self._adopt(value, name)
        else:
            self._adopt(value, name)
            data["_children"][name] = value
    def __delattr__(self, name):
        if self.__dict__["_children"].get(name) is _MISSING:
            raise AttributeError(name)
        self.__dict__["_children"][name] = _MISSING
    def attach_mock(self, mock, attribute):
        data = _behind(mock).__dict__
        data["_parent"], data["_name"], data["_label"] = None, "", None
        setattr(self, attribute, mock)
    def reset_mock(self, visited=None, *, return_value=False, side_effect=False):
        data = self.__dict__
        self._clear()
        if return_value:
            data["_result"] = DEFAULT
        if side_effect:
            data["side_effect"] = None
        for child in (*data["_children"].values(), *data["_magics"].values()):
            if _is_mock(child):
                child.reset_mock(return_value=return_value, side_effect=side_effect)
        if _is_mock(data["_result"]) and data["_result"] is not self:
            data["_result"].reset_mock()
        if "_front" in data:
            _show(self, data["_front"])
    def _bound(self, made):
        # A call in the form that the signature of the specification gives it.
        signature = self.__dict__["_signature"]
        if signature is None or made._name:
            return made
        try:
            fixed = signature.bind(*made.args, **made.kwargs)
        except TypeError as error:
            return error
        return _Call(made._name, fixed.args, fixed.kwargs)
    def _expected(self, args, kwargs):
        return self._bound(_Call("", args, kwargs))
    def _decided(self, lists=False):
        # False when outside code may have called the mock. The assertion then holds.
        if self.__dict__["_unsure_lists" if lists else "_unsure"]:
            assert _undecided("the calls of a mock", bool)
            return False
        return True
    def assert_not_called(self):
        assert not self._decided() or self.call_count == 0
    def assert_called(self):
        assert not self._decided() or self.call_count != 0
    def assert_called_once(self):
        assert not self._decided() or self.call_count == 1
    def assert_called_with(self, /, *args, **kwargs):
        if self._decided():
            assert self.call_args is not None
            assert self._bound(self.call_args) == self._expected(args, kwargs)
    def assert_called_once_with(self, /, *args, **kwargs):
        if self._decided():
            assert self.call_count == 1
            return self.assert_called_with(*args, **kwargs)
    def assert_any_call(self, /, *args, **kwargs):
        if self._decided():
            wanted = self._expected(args, kwargs)
            assert any(self._bound(made) == wanted for made in self.call_args_list)
    def assert_has_calls(self, calls, any_order=False):
        if self._decided(True):
            self._contains(self.mock_calls, calls, any_order)
    def _contains(self, made, wanted, any_order):
        made = _Calls(self._bound(item) for item in made)
        wanted = [self._bound(item) for item in wanted]
        if not any_order:
            assert wanted in made
            return
        for item in wanted:
            assert item in made
            made.remove(item)

_supports = {
    *_magic_methods, "__reversed__", "__missing__", "__repr__", "__dir__", "__format__",
    "__sizeof__", "__fspath__", "__get__", "__set__", "__delete__", "__reduce__",
    "__reduce_ex__", "__getstate__", "__setstate__", "__imatmul__", "__rmatmul__",
    "__rdivmod__", "__rand__", "__ror__", "__rxor__", "__ixor__", "__rlshift__",
    "__rrshift__", "__ilshift__", "__irshift__", "__ifloordiv__", "__imod__", "__ipow__",
}
_ASSERTIONS = {name for name in dir(NonCallableMock) if name.startswith("assert_")}

def _effects(value):
    if value is None or callable(value) or _is_error(value):
        return value
    try:
        return iter(value)
    except TypeError:
        return value

def _is_error(value):
    return isinstance(value, BaseException) or (
        isinstance(value, type) and issubclass(value, BaseException)
    )

class Mock(NonCallableMock):
    def __init__(self, spec=None, side_effect=None, return_value=DEFAULT, wraps=None, name=None,
                 spec_set=None, unsafe=False, **kwargs):
        super().__init__(spec=spec, wraps=wraps, name=name, spec_set=spec_set, unsafe=unsafe,
                         **kwargs)
        self.__dict__["side_effect"] = _effects(side_effect)
        if return_value is not DEFAULT:
            self.__dict__["_result"] = return_value
    def _record(self, args, kwargs):
        data = self.__dict__
        if data["_checks"] is not None:
            data["_checks"].bind(*args, **kwargs)
        if not data["_unsure"]:
            data["called"] = True
            data["call_count"] += 1
            data["call_args"] = _Call("", args, kwargs, True)
            data["call_args_list"].append(data["call_args"])
        if not data["_unsure_lists"]:
            data["mock_calls"].append(_Call("", args, kwargs))
        if "_front" in data:
            _show(self, data["_front"])
        name, method, parent = data["_name"], data["_method"], data["_parent"]
        while parent is not None:
            entry = _Call(name, args, kwargs)
            above = parent.__dict__
            if not above["_unsure_lists"]:
                above["mock_calls"].append(entry)
                if method:
                    above["method_calls"].append(entry)
            method = method and above["_method"]
            if above["_name"]:
                name = above["_name"] + ("" if name.startswith("(") else ".") + name
            parent = above["_parent"]
    def _effect(self):
        data = self.__dict__
        if "_front" in data:
            front = data["_front"]
            front.side_effect = data["side_effect"] = _effects(front.side_effect)
            data["_result"] = front.return_value
        return data["side_effect"]
    def _ready(self):
        # Whether the call has an answer of its own and does not reach a wrapped object.
        data = self.__dict__
        return data["_result"] is not DEFAULT or data["_wraps"] is None
    def __call__(self, /, *args, **kwargs):
        self._record(args, kwargs)
        effect = self._effect()
        if effect is not None:
            if _is_error(effect):
                raise effect
            value = effect(*args, **kwargs) if callable(effect) else next(effect)
            if not callable(effect) and _is_error(value):
                raise value
            if value is not DEFAULT:
                return value
        if self._ready():
            return self.return_value
        return self.__dict__["_wraps"](*args, **kwargs)

class MagicMock(Mock):
    _supported = _magic_methods

class NonCallableMagicMock(NonCallableMock):
    _supported = _magic_methods

class _Awaited:
    # A mock whose call returns a coroutine.
    def __call__(self, /, *args, **kwargs):
        self._record(args, kwargs)
        return self._answer(args, kwargs)
    async def _answer(self, args, kwargs):
        data = self.__dict__
        if not data["_unsure"]:
            data["await_count"] += 1
            data["await_args"] = _Call("", args, kwargs, True)
            data["await_args_list"].append(data["await_args"])
        if "_front" in data:
            _show(self, data["_front"])
        effect = self._effect()
        if effect is not None:
            if _is_error(effect):
                raise effect
            if callable(effect):
                value = effect(*args, **kwargs)
                if asyncio.iscoroutinefunction(effect):
                    value = await value
            else:
                value = next(effect, _MISSING)
                if value is _MISSING:
                    raise StopAsyncIteration
                if _is_error(value):
                    raise value
            if value is not DEFAULT:
                return value
        if self._ready():
            return self.return_value
        value = data["_wraps"](*args, **kwargs)
        return await value if asyncio.iscoroutinefunction(data["_wraps"]) else value
    def assert_awaited(self):
        assert not self._decided() or self.await_count != 0
    def assert_awaited_once(self):
        assert not self._decided() or self.await_count == 1
    def assert_not_awaited(self):
        assert not self._decided() or self.await_count == 0
    def assert_awaited_with(self, /, *args, **kwargs):
        if self._decided():
            assert self.await_args is not None
            assert self._bound(self.await_args) == self._expected(args, kwargs)
    def assert_awaited_once_with(self, /, *args, **kwargs):
        if self._decided():
            assert self.await_count == 1
            return self.assert_awaited_with(*args, **kwargs)
    def assert_any_await(self, /, *args, **kwargs):
        if self._decided():
            wanted = self._expected(args, kwargs)
            assert any(self._bound(made) == wanted for made in self.await_args_list)
    def assert_has_awaits(self, calls, any_order=False):
        if self._decided():
            self._contains(self.await_args_list, calls, any_order)

setattr(_Awaited.__call__, " coroutine", True)

class AsyncMock(_Awaited, Mock):
    _supported = _magic_methods

class PropertyMock(Mock):
    def __get__(self, obj, obj_type=None):
        return self()
    def __set__(self, obj, value):
        self(value)

class _patch:
    def __init__(self, getter, attribute, new, spec, create, spec_set, autospec, new_callable,
                 kwargs):
        if new_callable is not None and (new is not DEFAULT or autospec is not None):
            raise ValueError("Cannot use 'new_callable' with 'new' or 'autospec'")
        self.getter, self.attribute, self.new, self.spec = getter, attribute, new, spec
        self.create, self.spec_set, self.autospec = create, spec_set, autospec
        self.new_callable, self.kwargs, self.attribute_name = new_callable, kwargs, None
        self._restore = None
    def _received(self):
        return [*_forget(self.getter, self.attribute), self.new, self.new_callable, self.kwargs]
    def copy(self):
        made = _patch(self.getter, self.attribute, self.new, self.spec, self.create, self.spec_set,
                      self.autospec, self.new_callable, self.kwargs)
        made.attribute_name = self.attribute_name
        return made
    def __call__(self, func):
        if isinstance(func, type):
            for name in dir(func):
                if name.startswith(patch.TEST_PREFIX) and callable(getattr(func, name)):
                    setattr(func, name, self.copy()(getattr(func, name)))
            return func
        if hasattr(func, "patchings"):
            func.patchings.append(self)
            return func
        def enter(patchings, args, kwargs, active):
            for patching in patchings:
                value = patching.__enter__()
                active.append(patching)
                if patching.attribute_name is not None:
                    kwargs.update(value)
                elif patching.new is DEFAULT:
                    args.append(value)
        def leave(active, info):
            while active:
                active.pop().__exit__(*info)
        if asyncio.iscoroutinefunction(func):
            @functools.wraps(func)
            async def patched(*args, **keywargs):
                extra, active = [], []
                try:
                    enter(patched.patchings, extra, keywargs, active)
                    return await func(*args, *extra, **keywargs)
                finally:
                    leave(active, (None, None, None))
        else:
            @functools.wraps(func)
            def patched(*args, **keywargs):
                extra, active = [], []
                try:
                    enter(patched.patchings, extra, keywargs, active)
                    return func(*args, *extra, **keywargs)
                finally:
                    leave(active, (None, None, None))
        patched.patchings = [self]
        return patched
    def __enter__(self):
        target, name, new = self.getter(), self.attribute, self.new
        known = _holds(target, name)
        if not self.create and not known:
            raise AttributeError(f"{target!r} does not have the attribute {name!r}")
        if new is DEFAULT:
            original = getattr(target, name) if known else None
            if self.autospec:
                spec = original if self.autospec is True else self.autospec
                new = create_autospec(spec, bool(self.spec_set), **self.kwargs)
            else:
                new = self._made(original)
        elif self.kwargs or self.autospec:
            raise TypeError("Can't pass kwargs or autospec to a mock we aren't creating")
        self._restore = _replace_attribute(target, name, new)
        if self.attribute_name is not None:
            return {self.attribute_name: new}
        return new
    def _made(self, original):
        given, strict = _shape_of(self.spec), _shape_of(self.spec_set)
        like = self.spec if strict in ("none", "true") else self.spec_set
        if strict == "true" and given == "none" or given == "true" and strict in ("none", "true"):
            like = original
        shape = _shape_of(like)
        maker = self.new_callable
        if maker is None and asyncio.iscoroutinefunction(original if shape == "none" else like):
            maker = AsyncMock
        if maker is None:
            called = shape in ("none", "class", "outside") or (
                "__call__" in like if shape == "list" else callable(like)
            )
            maker = MagicMock if called else NonCallableMagicMock
        options = {} if shape == "none" else {"spec" if strict == "none" else "spec_set": like}
        if isinstance(maker, type) and issubclass(maker, NonCallableMock):
            options["name"] = self.attribute
        new = maker(**{**options, **self.kwargs})
        if options and shape != "none" and _shape_of(original) == "class" and _is_mock(new):
            if shape == "class" and not _defines(like, "__call__"):
                maker = NonCallableMagicMock
            options.pop("name", None)
            new.return_value = maker(**{**options, **self.kwargs})
        return new
    def __exit__(self, *info):
        if self._restore is not None:
            self._restore()
            self._restore = None
    def start(self):
        value = self.__enter__()
        _started.append(self)
        return value
    def stop(self):
        if self in _started:
            _started.remove(self)
        return self.__exit__(None, None, None)

_started = []

class _Patcher:
    TEST_PREFIX = "test"
    def __call__(self, target, new=DEFAULT, spec=None, create=False, spec_set=None, autospec=None,
                 new_callable=None, **kwargs):
        path, _, attribute = target.rpartition(".")
        if not path:
            raise TypeError(f"Need a valid target to patch. You supplied: {target!r}")
        return _patch(lambda: _resolve(path), attribute, new, spec, create, spec_set, autospec,
                      new_callable, kwargs)
    def object(self, target, attribute, new=DEFAULT, spec=None, create=False, spec_set=None,
               autospec=None, new_callable=None, **kwargs):
        if _shape_of(target) == "object" and isinstance(target, str):
            raise TypeError(f"{target!r} must be the actual object to be patched, not a str")
        return _patch(lambda: target, attribute, new, spec, create, spec_set, autospec,
                      new_callable, kwargs)
    def multiple(self, target, spec=None, create=False, spec_set=None, autospec=None,
                 new_callable=None, **kwargs):
        if not kwargs:
            raise ValueError("Must supply at least one keyword argument with patch.multiple")
        return _Multiple([
            self._named(target, name, new, spec, create, spec_set, autospec, new_callable)
            for name, new in kwargs.items()
        ])
    def _named(self, target, name, new, *options):
        getter = (lambda: _resolve(target)) if isinstance(target, str) else (lambda: target)
        made = _patch(getter, name, new, *options, {})
        made.attribute_name = name
        return made
    def dict(self, in_dict, values=(), clear=False, **kwargs):
        return _patch_dict(in_dict, values, clear, kwargs)
    def stopall(self):
        for item in list(reversed(_started)):
            item.stop()

class _Multiple:
    def __init__(self, patches):
        self.patches = patches
    def _received(self):
        return list(self.patches)
    def __call__(self, func):
        for item in self.patches:
            func = item(func)
        return func
    def __enter__(self):
        made = {}
        for item in self.patches:
            if item.new is DEFAULT:
                made.update(item.__enter__())
            else:
                item.__enter__()
        return made
    def __exit__(self, *info):
        for item in reversed(self.patches):
            item.__exit__(*info)
    start = __enter__
    def stop(self):
        self.__exit__()

class _patch_dict:
    def __init__(self, in_dict, values, clear, kwargs):
        self.in_dict, self.clear = in_dict, clear
        self.values = dict(values)
        self.values.update(kwargs)
        self._original = None
    def _received(self):
        return [*_forget(self.in_dict, None), self.values, self._original]
    def __call__(self, func):
        if isinstance(func, type):
            for name in dir(func):
                if name.startswith(patch.TEST_PREFIX) and callable(getattr(func, name)):
                    setattr(func, name, self(getattr(func, name)))
            return func
        if asyncio.iscoroutinefunction(func):
            @functools.wraps(func)
            async def inner(*args, **kw):
                with self:
                    return await func(*args, **kw)
        else:
            @functools.wraps(func)
            def inner(*args, **kw):
                with self:
                    return func(*args, **kw)
        return inner
    def __enter__(self):
        if isinstance(self.in_dict, str):
            self.in_dict = _resolve(self.in_dict)
        self._original = self.in_dict.copy()
        if self.clear:
            self.in_dict.clear()
        self.in_dict.update(self.values)
        return self.in_dict
    def __exit__(self, *info):
        self.in_dict.clear()
        self.in_dict.update(self._original)
    def start(self):
        _started.append(self)
        return self.__enter__()
    def stop(self):
        if self in _started:
            _started.remove(self)
            self.__exit__()

patch = _Patcher()

def create_autospec(spec, spec_set=False, instance=False, _parent=None, _name=None, **kwargs):
    if _is_mock(spec):
        raise TypeError("Cannot autospec a Mock object")
    shape = _shape_of(spec)
    if shape == "list":
        spec, shape = type(spec), "class"
    is_type = shape == "class"
    kind = AsyncMock if shape != "class" and asyncio.iscoroutinefunction(spec) else MagicMock
    called = _defines(spec, "__call__") if is_type and instance else (
        shape != "object" or callable(spec)
    )
    if not called:
        kind = NonCallableMagicMock
    options = {} if shape == "none" else {"spec_set" if spec_set else "spec": spec}
    made = kind(**options, **kwargs)
    if inspect.isfunction(spec) or inspect.ismethod(spec):
        return _function_for(made, spec)
    data = made.__dict__
    data["_auto"] = "wraps" not in kwargs
    if is_type:
        name = "__call__" if instance else "__init__"
        data["_checks"] = data["_signature"] = _signature_in(spec, name)
        if not instance and "return_value" not in kwargs:
            made.return_value = create_autospec(spec, spec_set, instance=True)
    return made

def _function_for(made, spec):
    signature = inspect.signature(spec)
    def front(*args, **kwargs):
        signature.bind(*args, **kwargs)
        return made(*args, **kwargs)
    setattr(front, " coroutine", asyncio.iscoroutinefunction(spec))
    front.__name__, front.mock = spec.__name__, made
    front.return_value, front.side_effect = made.return_value, made.side_effect
    for name in dir(type(made)):
        if name.startswith("assert_") or name in ("reset_mock", "attach_mock", "configure_mock"):
            setattr(front, name, getattr(made, name))
    made.__dict__["_front"] = front
    _show(made, front)
    return front

def _show(made, front):
    for name in (*_COUNTS, *_LISTS):
        setattr(front, name, made.__dict__[name])

def seal(mock):
    pass

def mock_open(mock=None, read_data=""):
    import io
    mock = MagicMock() if mock is None else mock
    def opened(*args, **kwargs):
        source = io.StringIO(read_data) if isinstance(read_data, str) else io.BytesIO(read_data)
        handle.read.side_effect = source.read
        handle.readline.side_effect = source.readline
        handle.readlines.side_effect = source.readlines
        handle.__iter__.side_effect = lambda: iter(source)
        return DEFAULT
    handle = MagicMock()
    handle.__enter__.return_value = handle
    mock.side_effect = opened
    mock.return_value = handle
    return mock

class _MockerPatch:
    def __init__(self, made):
        self._made = made
    def _start(self, patching, plain=False):
        value = patching.start()
        self._made.append((value, patching))
        if isinstance(value, MagicMock) and not plain:
            value.__enter__.side_effect = lambda: None
        return value
    def __call__(self, target, *args, **kwargs):
        return self._start(patch(target, *args, **kwargs))
    def object(self, target, attribute, *args, **kwargs):
        return self._start(patch.object(target, attribute, *args, **kwargs))
    def context_manager(self, target, attribute, *args, **kwargs):
        return self._start(patch.object(target, attribute, *args, **kwargs), True)
    def multiple(self, target, *args, **kwargs):
        return self._start(patch.multiple(target, *args, **kwargs))
    def dict(self, in_dict, *args, **kwargs):
        return self._start(patch.dict(in_dict, *args, **kwargs))

class _Mocker:
    Mock, MagicMock, AsyncMock, PropertyMock = Mock, MagicMock, AsyncMock, PropertyMock
    NonCallableMock, NonCallableMagicMock = NonCallableMock, NonCallableMagicMock
    ANY, DEFAULT, call, sentinel = ANY, DEFAULT, call, sentinel
    create_autospec, mock_open = staticmethod(create_autospec), staticmethod(mock_open)
    seal = staticmethod(seal)
    def __init__(self):
        self._made = []
        self.patch = _MockerPatch(self._made)
    def stopall(self):
        while self._made:
            self._made.pop()[1].stop()
    def stop(self, mock):
        for index, item in enumerate(self._made):
            if item[0] is mock:
                del self._made[index]
                item[1].stop()
                return
        raise ValueError("This mock object is not registered")
    def resetall(self, *, return_value=False, side_effect=False):
        for value, _ in self._made:
            if hasattr(value, "reset_mock"):
                value.reset_mock(return_value=return_value, side_effect=side_effect)
    def stub(self, name=None):
        return MagicMock(spec=lambda *args, **kwargs: None, name=name)
    def async_stub(self, name=None):
        return AsyncMock(spec=lambda *args, **kwargs: None, name=name)
    def spy(self, obj, name):
        method = getattr(obj, name)
        fixed = isinstance(obj, type) and isinstance(
            inspect.getattr_static(obj, name), (classmethod, staticmethod)
        )
        like = not fixed and (inspect.ismethod(method) or inspect.isfunction(method))
        like = True if like else False
        def note(result, error):
            made.spy_return, made.spy_exception = result, error
            if error is None:
                made.spy_return_list.append(result)
        if asyncio.iscoroutinefunction(method):
            async def wrapper(*args, **kwargs):
                try:
                    result = await method(*args, **kwargs)
                except BaseException as error:
                    note(None, error)
                    raise
                note(result, None)
                return result
        else:
            def wrapper(*args, **kwargs):
                try:
                    result = method(*args, **kwargs)
                except BaseException as error:
                    note(None, error)
                    raise
                note(result, None)
                return result
        made = self.patch.object(obj, name, side_effect=wrapper, autospec=like)
        made.spy_return, made.spy_exception, made.spy_return_list = None, None, []
        return made
"""

TEXTS = {"pytest": PYTEST, "unittest": UNITTEST, "unittest.mock": MOCK, "mock": MOCK}
