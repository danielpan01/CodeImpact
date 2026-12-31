"""Standard library modules that call back into captured code, as text for the evaluator.

The text is interpreted like captured source, but its frames never appear in a call chain.
Names with a leading underscore that no module defines come from `reach_check_special`.
"""

FUNCTOOLS = """
WRAPPER_ASSIGNMENTS = ("__module__", "__name__", "__qualname__", "__doc__")
WRAPPER_UPDATES = ("__dict__",)

def update_wrapper(wrapper, wrapped, assigned=WRAPPER_ASSIGNMENTS, updated=WRAPPER_UPDATES):
    _update_wrapper(wrapper, wrapped, assigned)
    return wrapper

def wraps(wrapped, assigned=WRAPPER_ASSIGNMENTS, updated=WRAPPER_UPDATES):
    def decorate(wrapper):
        return update_wrapper(wrapper, wrapped, assigned, updated)
    return decorate

class partial:
    def __init__(self, func, /, *args, **keywords):
        if _certain_instance(func, partial):
            args = func.args + args
            keywords = {**func.keywords, **keywords}
            func = func.func
        elif not callable(func):
            raise TypeError("the first argument must be callable")
        self.func, self.args, self.keywords = func, args, keywords
    def __call__(self, /, *args, **keywords):
        return self.func(*self.args, *args, **{**self.keywords, **keywords})
    def __get__(self, obj, cls=None):
        if obj is not None:
            _differs("functools.partial as a method")
        return self

class partialmethod:
    def __init__(self, func, /, *args, **keywords):
        if not callable(func) and not hasattr(func, "__get__"):
            raise TypeError(f"{func!r} is not callable or a descriptor")
        self.func, self.args, self.keywords = func, args, keywords
    def __get__(self, obj, cls=None):
        func = self.func
        getter = getattr(func, "__get__", None)
        if getter is not None:
            func = getter(obj, cls)
            return partial(func, *self.args, **self.keywords)
        return partial(func, *(() if obj is None else (obj,)), *self.args, **self.keywords)

def reduce(function, iterable, *initial):
    source = iter(iterable)
    if initial:
        value = initial[0]
    else:
        try:
            value = next(source)
        except StopIteration:
            raise TypeError("reduce() of empty iterable with no initial value") from None
    for item in source:
        value = function(value, item)
    return value

def _cached(function, maxsize):
    store, counts = {}, [0, 0]
    def wrapper(*args, **kwds):
        key = _cache_key(args, kwds)
        if key is None or maxsize == 0:
            counts[1] += 1
            return function(*args, **kwds)
        if key in store:
            counts[0] += 1
            value = store.pop(key)
        else:
            counts[1] += 1
            value = function(*args, **kwds)
        store[key] = value
        if maxsize is not None and len(store) > maxsize:
            del store[next(iter(store))]
        return value
    def cache_clear():
        store.clear()
        counts[:] = [0, 0]
    def cache_info():
        return _CacheInfo(counts[0], counts[1], maxsize, len(store))
    update_wrapper(wrapper, function)
    wrapper.cache_clear, wrapper.cache_info = cache_clear, cache_info
    wrapper.cache_parameters = lambda: {"maxsize": maxsize, "typed": False}
    return wrapper

class _CacheInfo:
    def __init__(self, hits, misses, maxsize, currsize):
        self.hits, self.misses, self.maxsize, self.currsize = hits, misses, maxsize, currsize
    def __iter__(self):
        return iter((self.hits, self.misses, self.maxsize, self.currsize))
    def __eq__(self, other):
        return tuple(self) == tuple(other)

def lru_cache(maxsize=128, typed=False):
    if callable(maxsize):
        return _cached(maxsize, 128)
    return lambda function: _cached(function, maxsize)

def cache(function):
    return _cached(function, None)

class _Key:
    def __init__(self, compare, obj):
        self.compare, self.obj = compare, obj
    def __lt__(self, other):
        return self.compare(self.obj, other.obj) < 0
    def __gt__(self, other):
        return self.compare(self.obj, other.obj) > 0
    def __eq__(self, other):
        return self.compare(self.obj, other.obj) == 0
    def __le__(self, other):
        return self.compare(self.obj, other.obj) <= 0
    def __ge__(self, other):
        return self.compare(self.obj, other.obj) >= 0

def cmp_to_key(compare):
    return lambda obj: _Key(compare, obj)

def total_ordering(cls):
    known = [n for n in ("__lt__", "__le__", "__gt__", "__ge__") if _defines(cls, n)]
    if not known:
        raise ValueError("must define at least one ordering operation: < > <= >=")
    root = known[0]
    def derive(answer):
        def method(self, other):
            first = getattr(self, root)(other)
            if first is NotImplemented:
                return first
            return answer(first, self, other)
        return method
    rules = {
        "__lt__": {
            "__gt__": lambda r, a, b: not r and a != b,
            "__le__": lambda r, a, b: r or a == b,
            "__ge__": lambda r, a, b: not r,
        },
        "__le__": {
            "__ge__": lambda r, a, b: not r or a == b,
            "__lt__": lambda r, a, b: r and a != b,
            "__gt__": lambda r, a, b: not r,
        },
        "__gt__": {
            "__lt__": lambda r, a, b: not (r or a == b),
            "__ge__": lambda r, a, b: r or a == b,
            "__le__": lambda r, a, b: not r,
        },
        "__ge__": {
            "__le__": lambda r, a, b: not r or a == b,
            "__gt__": lambda r, a, b: r and a != b,
            "__lt__": lambda r, a, b: not r,
        },
    }
    for name, answer in rules[root].items():
        if name not in known:
            setattr(cls, name, derive(answer))
    return cls

def singledispatch(function):
    registry = {object: function}
    def dispatch(cls):
        for base in cls.__mro__:
            if base in registry:
                return registry[base]
        for base in registry:
            if base is not object and issubclass(cls, base):
                return registry[base]
        return function
    def register(cls, func=None):
        if func is None:
            if isinstance(cls, type):
                return lambda f: register(cls, f)
            func = cls
            hints = _annotations(func)
            cls = next(iter(hints.values()))
        for kind in _union_members(cls):
            registry[kind] = func
        return func
    def wrapper(*args, **kw):
        if not args:
            raise TypeError(f"{function.__name__} requires at least 1 positional argument")
        return dispatch(type(args[0]))(*args, **kw)
    wrapper.register, wrapper.dispatch, wrapper.registry = register, dispatch, registry
    update_wrapper(wrapper, function)
    return wrapper

class singledispatchmethod:
    def __init__(self, func):
        self.dispatcher, self.func = singledispatch(func), func
    def register(self, cls, method=None):
        return self.dispatcher.register(cls, func=method)
    def __get__(self, obj, cls=None):
        def method(*args, **kwargs):
            chosen = self.dispatcher.dispatch(type(args[0]))
            return chosen.__get__(obj, cls)(*args, **kwargs)
        method.register = self.register
        return method
"""

CONTEXTLIB = """
from functools import wraps

class ContextDecorator:
    def _recreate_cm(self):
        return self
    def __call__(self, func):
        @wraps(func)
        def inner(*args, **kwds):
            with self._recreate_cm():
                return func(*args, **kwds)
        return inner

class _GeneratorContextManager(ContextDecorator):
    def __init__(self, func, args, kwds):
        self.gen = func(*args, **kwds)
        self.func, self.args, self.kwds = func, args, kwds
    def _recreate_cm(self):
        return self.__class__(self.func, self.args, self.kwds)
    def __enter__(self):
        try:
            return next(self.gen)
        except StopIteration:
            raise RuntimeError("generator didn't yield") from None
    def __exit__(self, typ, value, traceback):
        if typ is None:
            try:
                next(self.gen)
            except StopIteration:
                return False
            raise RuntimeError("generator didn't stop")
        if value is None:
            value = typ()
        try:
            self.gen.throw(value)
        except StopIteration as exc:
            return exc is not value
        except RuntimeError as exc:
            if exc is value:
                return False
            if isinstance(value, StopIteration) and exc.__cause__ is value:
                return False
            raise
        except BaseException as exc:
            if exc is not value:
                raise
            return False
        raise RuntimeError("generator didn't stop after throw()")

def contextmanager(func):
    @wraps(func)
    def helper(*args, **kwds):
        return _GeneratorContextManager(func, args, kwds)
    return helper

class _AsyncGeneratorContextManager:
    def __init__(self, func, args, kwds):
        self.gen = func(*args, **kwds)
    async def __aenter__(self):
        async for value in self.gen:
            return value
        raise RuntimeError("generator didn't yield")
    async def __aexit__(self, typ, value, traceback):
        if typ is None:
            async for value in self.gen:
                raise RuntimeError("generator didn't stop")
            return False
        try:
            _throw(self.gen, value)
        except StopIteration as exc:
            return exc is not value
        except BaseException as exc:
            if exc is not value:
                raise
            return False
        raise RuntimeError("generator didn't stop after athrow()")

def asynccontextmanager(func):
    @wraps(func)
    def helper(*args, **kwds):
        return _AsyncGeneratorContextManager(func, args, kwds)
    return helper

class suppress:
    def __init__(self, *exceptions):
        self._exceptions = exceptions
    def __enter__(self):
        pass
    def __exit__(self, kind, value, trace):
        return kind is not None and issubclass(kind, self._exceptions)

class closing:
    def __init__(self, thing):
        self.thing = thing
    def __enter__(self):
        return self.thing
    def __exit__(self, *info):
        self.thing.close()

class nullcontext:
    def __init__(self, enter_result=None):
        self.enter_result = enter_result
    def __enter__(self):
        return self.enter_result
    def __exit__(self, *excinfo):
        pass
    async def __aenter__(self):
        return self.enter_result
    async def __aexit__(self, *excinfo):
        pass

class _redirect:
    def __init__(self, new_target):
        self._new_target = new_target
    def __enter__(self):
        return self._new_target
    def __exit__(self, *info):
        pass

redirect_stdout = redirect_stderr = _redirect

class ExitStack:
    def __init__(self):
        self._exits = []
    def push(self, thing):
        leave = getattr(thing, "__exit__", None)
        self._exits.append(leave if leave is not None else thing)
        return thing
    def enter_context(self, manager):
        value = manager.__enter__()
        self._exits.append(manager.__exit__)
        return value
    def callback(self, callback, /, *args, **kwds):
        self._exits.append(lambda *info: callback(*args, **kwds) and None)
        return callback
    def pop_all(self):
        other = ExitStack()
        other._exits, self._exits = self._exits, []
        return other
    def close(self):
        self.__exit__(None, None, None)
    def __enter__(self):
        return self
    def __exit__(self, kind, value, trace):
        swallowed = False
        pending = value
        while self._exits:
            leave = self._exits.pop()
            try:
                if leave(*((None,) * 3 if pending is None else (type(pending), pending, trace))):
                    swallowed, pending = True, None
            except BaseException as error:
                pending = error
        if pending is not None and pending is not value:
            raise pending
        return value is not None and swallowed and pending is None
"""

ITERTOOLS = """
class chain:
    def __init__(self, *iterables):
        self._items = _chained(iterables)
    @classmethod
    def from_iterable(cls, iterables):
        made = cls()
        made._items = _chained(iterables)
        return made
    def __iter__(self):
        return self
    def __next__(self):
        return next(self._items)

def _chained(iterables):
    for iterable in iterables:
        for item in iterable:
            yield item

_NO_NUMBER = (str, bytes, bytearray, list, tuple, dict, set, frozenset, type(None))

class count:
    def __init__(self, start=0, step=1):
        if isinstance(start, _NO_NUMBER) or isinstance(step, _NO_NUMBER):
            raise TypeError("a number is required")
        self._next, self._step = start, step
    def __iter__(self):
        return self
    def __next__(self):
        value = self._next
        self._next = value + self._step
        return value

def cycle(iterable):
    saved = []
    for item in iterable:
        yield item
        saved.append(item)
    while saved:
        for item in saved:
            yield item

def repeat(obj, times=None):
    if times is None:
        while True:
            yield obj
    else:
        for _ in range(times):
            yield obj

def islice(iterable, *args):
    for limit in args:
        if type(limit) in (str, bytes, float, list, tuple, dict, set):
            raise ValueError("a limit of islice() must be None or an integer")
    return _sliced(iter(iterable), slice(*args))

def _sliced(source, limits):
    start, stop, step = limits.start or 0, limits.stop, limits.step or 1
    index, wanted = 0, start
    while stop is None or index < stop:
        try:
            item = next(source)
        except StopIteration:
            return
        if index == wanted:
            yield item
            wanted += step
        index += 1

def takewhile(predicate, iterable):
    for item in iterable:
        if not predicate(item):
            return
        yield item

def dropwhile(predicate, iterable):
    dropping = True
    for item in iterable:
        if dropping and predicate(item):
            continue
        dropping = False
        yield item

def filterfalse(predicate, iterable):
    for item in iterable:
        if not (item if predicate is None else predicate(item)):
            yield item

def starmap(function, iterable):
    for args in iterable:
        yield function(*args)

def compress(data, selectors):
    for item, keep in zip(data, selectors):
        if keep:
            yield item

def pairwise(iterable):
    before = _missing = object()
    for item in iterable:
        if before is not _missing:
            yield before, item
        before = item

def batched(iterable, n):
    row = []
    for item in iterable:
        row.append(item)
        if len(row) == n:
            yield tuple(row)
            row = []
    if row:
        yield tuple(row)

def accumulate(iterable, func=None, *, initial=None):
    total = initial
    first = initial is None
    if not first:
        yield total
    for item in iterable:
        if first:
            total, first = item, False
        else:
            total = total + item if func is None else func(total, item)
        yield total

def groupby(iterable, key=None):
    group, current, started = [], None, False
    for item in iterable:
        value = item if key is None else key(item)
        if started and value == current:
            group.append(item)
            continue
        if started:
            yield current, iter(group)
        group, current, started = [item], value, True
    if started:
        yield current, iter(group)

def product(*iterables, repeat=1):
    rows = [()]
    for pool in [tuple(p) for p in iterables] * repeat:
        rows = [(*row, item) for row in rows for item in pool]
    return iter(rows)

def permutations(iterable, r=None):
    pool = tuple(iterable)
    size = len(pool) if r is None else r
    def build(chosen):
        if len(chosen) == size:
            yield tuple(pool[i] for i in chosen)
            return
        for index in range(len(pool)):
            if index not in chosen:
                yield from build((*chosen, index))
    return build(())

def combinations(iterable, r):
    pool = tuple(iterable)
    def build(start, chosen):
        if len(chosen) == r:
            yield tuple(pool[i] for i in chosen)
            return
        for index in range(start, len(pool)):
            yield from build(index + 1, (*chosen, index))
    return build(0, ())

def combinations_with_replacement(iterable, r):
    pool = tuple(iterable)
    def build(start, chosen):
        if len(chosen) == r:
            yield tuple(pool[i] for i in chosen)
            return
        for index in range(start, len(pool)):
            yield from build(index, (*chosen, index))
    return build(0, ())

def zip_longest(*iterables, fillvalue=None):
    sources = [iter(i) for i in iterables]
    live = len(sources)
    done = [False] * live
    while live:
        row = []
        for index, source in enumerate(sources):
            item = fillvalue
            if not done[index]:
                try:
                    item = next(source)
                except StopIteration:
                    done[index] = True
                    live -= 1
            row.append(item)
        if live:
            yield tuple(row)

def tee(iterable, n=2):
    items = list(iterable)
    return tuple(iter(items) for _ in range(n))
"""

COLLECTIONS = """
class Counter(dict):
    def __init__(self, iterable=None, /, **kwds):
        self.update(iterable, **kwds)
    def __missing__(self, key):
        return 0
    def update(self, iterable=None, /, **kwds):
        if iterable is not None:
            if hasattr(iterable, "keys"):
                for key in iterable:
                    self[key] = self.get(key, 0) + iterable[key]
            else:
                for key in iterable:
                    self[key] = self.get(key, 0) + 1
        for key, value in kwds.items():
            self[key] = self.get(key, 0) + value
    def subtract(self, iterable=None, /, **kwds):
        for key, value in Counter(iterable, **kwds).items():
            self[key] = self.get(key, 0) - value
    def most_common(self, n=None):
        rows = sorted(self.items(), key=lambda pair: pair[1], reverse=True)
        return rows if n is None else rows[:n]
    def elements(self):
        for key, value in self.items():
            for _ in range(value):
                yield key
    def total(self):
        return sum(self.values())
    def copy(self):
        return Counter(self)
    def __add__(self, other):
        made = Counter()
        for key in {**self, **other}:
            if self[key] + other[key] > 0:
                made[key] = self[key] + other[key]
        return made
    def __sub__(self, other):
        made = Counter()
        for key in {**self, **other}:
            if self[key] - other[key] > 0:
                made[key] = self[key] - other[key]
        return made

class deque:
    def __init__(self, iterable=(), maxlen=None):
        self._items, self.maxlen = [], maxlen
        self.extend(iterable)
    def append(self, item):
        self._items.append(item)
        if self.maxlen is not None and len(self._items) > self.maxlen:
            del self._items[0]
    def appendleft(self, item):
        self._items.insert(0, item)
        if self.maxlen is not None and len(self._items) > self.maxlen:
            del self._items[-1]
    def extend(self, iterable):
        for item in iterable:
            self.append(item)
    def extendleft(self, iterable):
        for item in iterable:
            self.appendleft(item)
    def pop(self):
        if not self._items:
            raise IndexError("pop from an empty deque")
        return self._items.pop()
    def popleft(self):
        if not self._items:
            raise IndexError("pop from an empty deque")
        return self._items.pop(0)
    def clear(self):
        self._items.clear()
    def copy(self):
        return deque(self._items, self.maxlen)
    def count(self, item):
        return self._items.count(item)
    def index(self, item, *args):
        return self._items.index(item, *args)
    def insert(self, index, item):
        self._items.insert(index, item)
    def remove(self, item):
        self._items.remove(item)
    def reverse(self):
        self._items.reverse()
    def rotate(self, n=1):
        if self._items:
            n %= len(self._items)
            self._items = self._items[-n:] + self._items[:-n]
    def __len__(self):
        return len(self._items)
    def __iter__(self):
        return iter(self._items)
    def __reversed__(self):
        return reversed(self._items)
    def __contains__(self, item):
        return item in self._items
    def __getitem__(self, index):
        return self._items[index]
    def __setitem__(self, index, value):
        self._items[index] = value
    def __delitem__(self, index):
        del self._items[index]
    def __eq__(self, other):
        return isinstance(other, deque) and self._items == other._items
    def __repr__(self):
        return f"deque({self._items!r})"

class ChainMap:
    def __init__(self, *maps):
        self.maps = list(maps) or [{}]
    def __getitem__(self, key):
        for table in self.maps:
            if key in table:
                return table[key]
        raise KeyError(key)
    def get(self, key, default=None):
        return self[key] if key in self else default
    def __contains__(self, key):
        return any(key in table for table in self.maps)
    def __iter__(self):
        joined = {}
        for table in reversed(self.maps):
            joined.update(table)
        return iter(joined)
    def __len__(self):
        return len(list(iter(self)))
    def __bool__(self):
        return any(self.maps)
    def __setitem__(self, key, value):
        self.maps[0][key] = value
    def __delitem__(self, key):
        del self.maps[0][key]
    def keys(self):
        return list(self)
    def values(self):
        return [self[key] for key in self]
    def items(self):
        return [(key, self[key]) for key in self]
    def new_child(self, m=None):
        return ChainMap({} if m is None else m, *self.maps)
    @property
    def parents(self):
        return ChainMap(*self.maps[1:])

class UserDict:
    def __init__(self, dict=None, /, **kwargs):
        self.data = {}
        if dict is not None:
            self.update(dict)
        if kwargs:
            self.update(kwargs)
    def __len__(self):
        return len(self.data)
    def __getitem__(self, key):
        if key in self.data:
            return self.data[key]
        if hasattr(self.__class__, "__missing__"):
            return self.__class__.__missing__(self, key)
        raise KeyError(key)
    def __setitem__(self, key, item):
        self.data[key] = item
    def __delitem__(self, key):
        del self.data[key]
    def __iter__(self):
        return iter(self.data)
    def __contains__(self, key):
        return key in self.data
    def __repr__(self):
        return repr(self.data)
    def __eq__(self, other):
        return dict(self.items()) == dict(other.items())
    def copy(self):
        made = self.__class__()
        made.update(self)
        return made
    def get(self, key, default=None):
        return self[key] if key in self else default
    def keys(self):
        return self.data.keys()
    def values(self):
        return [self[key] for key in self]
    def items(self):
        return [(key, self[key]) for key in self]
    def update(self, other=(), /, **kwds):
        for key, value in dict(other, **kwds).items():
            self[key] = value
    def setdefault(self, key, default=None):
        if key not in self:
            self[key] = default
        return self[key]
    def pop(self, key, *default):
        if key not in self and default:
            return default[0]
        value = self[key]
        del self[key]
        return value
    def clear(self):
        for key in list(self):
            del self[key]

class UserList:
    def __init__(self, initlist=None):
        self.data = [] if initlist is None else list(initlist)
    def __len__(self):
        return len(self.data)
    def __getitem__(self, index):
        if isinstance(index, slice):
            return self.__class__(self.data[index])
        return self.data[index]
    def __setitem__(self, index, item):
        self.data[index] = item
    def __delitem__(self, index):
        del self.data[index]
    def __iter__(self):
        return iter(self.data)
    def __contains__(self, item):
        return item in self.data
    def __eq__(self, other):
        return self.data == (other.data if isinstance(other, UserList) else other)
    def __repr__(self):
        return repr(self.data)
    def __add__(self, other):
        return self.__class__(self.data + list(other))
    def append(self, item):
        self.data.append(item)
    def insert(self, index, item):
        self.data.insert(index, item)
    def pop(self, index=-1):
        return self.data.pop(index)
    def remove(self, item):
        self.data.remove(item)
    def clear(self):
        self.data.clear()
    def copy(self):
        return self.__class__(self)
    def count(self, item):
        return self.data.count(item)
    def index(self, item, *args):
        return self.data.index(item, *args)
    def reverse(self):
        self.data.reverse()
    def sort(self, /, *args, **kwds):
        self.data.sort(*args, **kwds)
    def extend(self, other):
        self.data.extend(other)
"""

ABSTRACT = """
def Mapping_get(self, key, default=None):
    try:
        return self[key]
    except KeyError:
        return default
def Mapping___contains__(self, key):
    try:
        self[key]
    except KeyError:
        return False
    return True
def Mapping_keys(self):
    return KeysView(self)
def Mapping_values(self):
    return ValuesView(self)
def Mapping_items(self):
    return ItemsView(self)
def Mapping___eq__(self, other):
    if not isinstance(other, (dict, Mapping)):
        return NotImplemented
    return dict(self.items()) == dict(other.items())
_missing = object()
def MutableMapping_pop(self, key, default=_missing):
    try:
        value = self[key]
    except KeyError:
        if default is _missing:
            raise
        return default
    del self[key]
    return value
def MutableMapping_popitem(self):
    try:
        key = next(iter(self))
    except StopIteration:
        raise KeyError from None
    value = self[key]
    del self[key]
    return key, value
def MutableMapping_clear(self):
    try:
        while True:
            self.popitem()
    except KeyError:
        pass
def MutableMapping_update(self, other=(), /, **kwds):
    if hasattr(other, "keys"):
        for key in other.keys():
            self[key] = other[key]
    else:
        for key, value in other:
            self[key] = value
    for key, value in kwds.items():
        self[key] = value
def MutableMapping_setdefault(self, key, default=None):
    try:
        return self[key]
    except KeyError:
        self[key] = default
    return default
def Sequence___iter__(self):
    index = 0
    try:
        while True:
            yield self[index]
            index += 1
    except IndexError:
        return
def Sequence___contains__(self, value):
    for item in self:
        if item is value or item == value:
            return True
    return False
def Sequence___reversed__(self):
    for index in reversed(range(len(self))):
        yield self[index]
def Sequence_index(self, value, start=0, stop=None):
    for index in range(len(self)):
        item = self[index]
        if item is value or item == value:
            return index
    raise ValueError
def Sequence_count(self, value):
    return sum(1 for item in self if item is value or item == value)
def MutableSequence_append(self, value):
    self.insert(len(self), value)
def MutableSequence_extend(self, values):
    for value in list(values):
        self.append(value)
def MutableSequence_pop(self, index=-1):
    value = self[index]
    del self[index]
    return value
def MutableSequence_remove(self, value):
    del self[self.index(value)]
def MutableSequence_clear(self):
    while len(self):
        self.pop()
def MutableSequence___iadd__(self, values):
    self.extend(values)
    return self
def MutableSequence_reverse(self):
    items = list(self)[::-1]
    for index, item in enumerate(items):
        self[index] = item
def Iterator___iter__(self):
    return self
def AsyncIterator___aiter__(self):
    return self
def Set___le__(self, other):
    return len(self) <= len(other) and all(item in other for item in self)
def Set___lt__(self, other):
    return len(self) < len(other) and self <= other
def Set___ge__(self, other):
    return len(self) >= len(other) and all(item in self for item in other)
def Set___gt__(self, other):
    return len(self) > len(other) and self >= other
def Set___eq__(self, other):
    return len(self) == len(other) and self <= other
def Set__from_iterable(cls, it):
    return cls(it)
def Set___and__(self, other):
    return self._from_iterable(value for value in other if value in self)
def Set___or__(self, other):
    return self._from_iterable([*self, *other])
def Set___sub__(self, other):
    return self._from_iterable(value for value in self if value not in other)
def Set_isdisjoint(self, other):
    return not any(value in self for value in other)
def MutableSet_remove(self, value):
    if value not in self:
        raise KeyError(value)
    self.discard(value)
def MutableSet_pop(self):
    value = next(iter(self))
    self.discard(value)
    return value
def MutableSet_clear(self):
    while len(self):
        self.pop()
def MutableSet___ior__(self, it):
    for value in it:
        self.add(value)
    return self
class KeysView:
    def __init__(self, mapping):
        self._mapping = mapping
    def __len__(self):
        return len(self._mapping)
    def __iter__(self):
        return iter(self._mapping)
    def __contains__(self, key):
        return key in self._mapping
class ValuesView(KeysView):
    def __iter__(self):
        for key in self._mapping:
            yield self._mapping[key]
    def __contains__(self, value):
        return any(item is value or item == value for item in self)
class ItemsView(KeysView):
    def __iter__(self):
        for key in self._mapping:
            yield key, self._mapping[key]
    def __contains__(self, item):
        return item[0] in self._mapping and self._mapping[item[0]] == item[1]
"""

TEXTS = {
    "functools": FUNCTOOLS,
    "contextlib": CONTEXTLIB,
    "itertools": ITERTOOLS,
    "collections": COLLECTIONS,
    "collections.abc": ABSTRACT,
}
