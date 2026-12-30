"""Text for the evaluator: operators, buffers, syntax trees, JSON and asyncio."""

OPERATOR = """
def add(a, b): return a + b
def sub(a, b): return a - b
def mul(a, b): return a * b
def truediv(a, b): return a / b
def floordiv(a, b): return a // b
def mod(a, b): return a % b
def pow(a, b): return a ** b
def matmul(a, b): return a @ b
def and_(a, b): return a & b
def or_(a, b): return a | b
def xor(a, b): return a ^ b
def lshift(a, b): return a << b
def rshift(a, b): return a >> b
def neg(a): return -a
def pos(a): return +a
def inv(a): return ~a
def not_(a): return not a
def truth(a): return bool(a)
def eq(a, b): return a == b
def ne(a, b): return a != b
def lt(a, b): return a < b
def le(a, b): return a <= b
def gt(a, b): return a > b
def ge(a, b): return a >= b
def is_(a, b): return a is b
def is_not(a, b): return a is not b
def contains(a, b): return b in a
def getitem(a, b): return a[b]
def concat(a, b): return a + b
def index(a): return a.__index__()
def countOf(a, b): return sum(1 for item in a if item is b or item == b)
def setitem(a, b, c): a[b] = c
def delitem(a, b): del a[b]
def iadd(a, b):
    a += b
    return a
def ior(a, b):
    a |= b
    return a
def indexOf(a, b):
    for index, item in enumerate(a):
        if item is b or item == b:
            return index
    raise ValueError("sequence.index(x): x not in sequence")

class itemgetter:
    def __init__(self, item, *items):
        self._items = (item, *items)
    def __call__(self, obj):
        if len(self._items) == 1:
            return obj[self._items[0]]
        return tuple(obj[item] for item in self._items)

class attrgetter:
    def __init__(self, attr, *attrs):
        for name in (attr, *attrs):
            if type(name) in (int, float, bytes, type(None), list, tuple, dict):
                raise TypeError("attribute name must be a string")
        self._attrs = (attr, *attrs)
    def _find(self, obj, path):
        for name in path.split("."):
            obj = getattr(obj, name)
        return obj
    def __call__(self, obj):
        if len(self._attrs) == 1:
            return self._find(obj, self._attrs[0])
        return tuple(self._find(obj, attr) for attr in self._attrs)

class methodcaller:
    def __init__(self, name, /, *args, **kwargs):
        self._name, self._args, self._kwargs = name, args, kwargs
    def __call__(self, obj):
        return getattr(obj, self._name)(*self._args, **self._kwargs)
"""

IO = r"""
class _Buffer:
    def __init__(self, initial, newline=None):
        self._data, self._at, self.closed = initial or self._empty, 0, False
    def _check(self):
        if self.closed:
            raise ValueError("I/O operation on closed file")
    def write(self, data):
        self._check()
        if not isinstance(data, self._kinds):
            raise TypeError("a value of the wrong kind is written")
        pad = self._fill * max(0, self._at - len(self._data))
        self._data = self._data[: self._at] + pad + data + self._data[self._at + len(data) :]
        self._at += len(data)
        return len(data)
    def writelines(self, lines):
        for line in lines:
            self.write(line)
    def read(self, size=-1):
        self._check()
        end = len(self._data) if size is None or size < 0 else self._at + size
        data = self._data[self._at : end]
        self._at += len(data)
        return data
    def readline(self, size=-1):
        self._check()
        end = self._data.find(self._line, self._at) + 1 or len(self._data)
        data = self._data[self._at : end]
        self._at += len(data)
        return data
    def readlines(self, hint=-1):
        return list(self)
    def __iter__(self):
        return self
    def __next__(self):
        line = self.readline()
        if not line:
            raise StopIteration
        return line
    def getvalue(self):
        self._check()
        return self._data
    def seek(self, offset, whence=0):
        self._check()
        start = 0 if whence == 0 else self._at if whence == 1 else len(self._data)
        self._at = max(0, start + offset)
        return self._at
    def tell(self):
        return self._at
    def truncate(self, size=None):
        self._data = self._data[: self._at if size is None else size]
        return len(self._data)
    def close(self):
        self.closed = True
    def flush(self):
        self._check()
    def readable(self):
        return True
    def writable(self):
        return True
    def seekable(self):
        return True
    def isatty(self):
        return False
    def __enter__(self):
        self._check()
        return self
    def __exit__(self, *info):
        self.close()

class StringIO(_Buffer):
    _empty, _fill, _line, _kinds = "", "\0", "\n", str
    def __init__(self, initial_value="", newline="\n"):
        _accept("io.StringIO", initial_value, newline)
        super().__init__(initial_value)

class BytesIO(_Buffer):
    _empty, _fill, _line, _kinds = b"", b"\0", b"\n", (bytes, bytearray)
    def __init__(self, initial_bytes=b""):
        _accept("io.BytesIO", initial_bytes)
        super().__init__(initial_bytes)
    def getbuffer(self):
        return self._data
"""

HEAPQ = """
def heappush(heap, item):
    heap.append(item)
    _down(heap, 0, len(heap) - 1)

def heappop(heap):
    last = heap.pop()
    if heap:
        first = heap[0]
        heap[0] = last
        _up(heap, 0)
        return first
    return last

def heapify(heap):
    for index in reversed(range(len(heap) // 2)):
        _up(heap, index)

def heappushpop(heap, item):
    if heap and heap[0] < item:
        item, heap[0] = heap[0], item
        _up(heap, 0)
    return item

def heapreplace(heap, item):
    first = heap[0]
    heap[0] = item
    _up(heap, 0)
    return first

def _down(heap, start, at):
    item = heap[at]
    while at > start:
        above = (at - 1) >> 1
        if item < heap[above]:
            heap[at] = heap[above]
            at = above
            continue
        break
    heap[at] = item

def _up(heap, at):
    end, start, item = len(heap), at, heap[at]
    below = 2 * at + 1
    while below < end:
        right = below + 1
        if right < end and not heap[below] < heap[right]:
            below = right
        heap[at] = heap[below]
        at = below
        below = 2 * at + 1
    heap[at] = item
    _down(heap, start, at)

def nlargest(n, iterable, key=None):
    return sorted(iterable, key=key, reverse=True)[:n]

def nsmallest(n, iterable, key=None):
    return sorted(iterable, key=key)[:n]

def merge(*iterables, key=None, reverse=False):
    return iter(sorted([x for row in iterables for x in row], key=key, reverse=reverse))
"""

BISECT = """
def bisect_right(a, x, lo=0, hi=None, *, key=None):
    hi = len(a) if hi is None else hi
    while lo < hi:
        mid = (lo + hi) // 2
        if x < (a[mid] if key is None else key(a[mid])):
            hi = mid
        else:
            lo = mid + 1
    return lo

def bisect_left(a, x, lo=0, hi=None, *, key=None):
    hi = len(a) if hi is None else hi
    while lo < hi:
        mid = (lo + hi) // 2
        if (a[mid] if key is None else key(a[mid])) < x:
            lo = mid + 1
        else:
            hi = mid
    return lo

bisect = bisect_right

def insort_right(a, x, lo=0, hi=None, *, key=None):
    a.insert(bisect_right(a, x if key is None else key(x), lo, hi, key=key), x)

def insort_left(a, x, lo=0, hi=None, *, key=None):
    a.insert(bisect_left(a, x if key is None else key(x), lo, hi, key=key), x)

insort = insort_right
"""

WEAKREF = """
class ref:
    def __init__(self, obj, callback=None):
        self._obj = obj
    def __call__(self):
        return self._obj
    def __eq__(self, other):
        return isinstance(other, ref) and self._obj == other._obj
    def __hash__(self):
        return hash(self._obj)

WeakMethod = ReferenceType = ref

class WeakKeyDictionary(dict):
    pass

class WeakValueDictionary(dict):
    pass

class WeakSet(set):
    pass

def proxy(obj, callback=None):
    return obj
"""

AST = """
def iter_fields(node):
    for name in node._fields:
        try:
            yield name, getattr(node, name)
        except AttributeError:
            pass

def iter_child_nodes(node):
    for name, value in iter_fields(node):
        if isinstance(value, AST):
            yield value
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, AST):
                    yield item

def walk(node):
    todo = [node]
    while todo:
        node = todo.pop(0)
        todo.extend(iter_child_nodes(node))
        yield node

def get_docstring(node, clean=True):
    if not (node.body and isinstance(node.body[0], Expr)):
        return None
    value = node.body[0].value
    if isinstance(value, Constant) and isinstance(value.value, str):
        return _cleandoc(value.value) if clean else value.value
    return None

class NodeVisitor:
    def visit(self, node):
        visitor = getattr(self, "visit_" + node.__class__.__name__, self.generic_visit)
        return visitor(node)
    def generic_visit(self, node):
        for name, value in iter_fields(node):
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, AST):
                        self.visit(item)
            elif isinstance(value, AST):
                self.visit(value)

class NodeTransformer(NodeVisitor):
    def generic_visit(self, node):
        for name, old in iter_fields(node):
            if isinstance(old, list):
                made = []
                for value in old:
                    if isinstance(value, AST):
                        value = self.visit(value)
                        if value is None:
                            continue
                        if not isinstance(value, AST):
                            made.extend(value)
                            continue
                    made.append(value)
                old[:] = made
            elif isinstance(old, AST):
                new = self.visit(old)
                if new is None:
                    delattr(node, name)
                else:
                    setattr(node, name, new)
        return node
"""

JSON = """
class JSONEncoder:
    item_separator, key_separator = ", ", ": "
    def __init__(self, *, skipkeys=False, ensure_ascii=True, check_circular=True,
                 allow_nan=True, sort_keys=False, indent=None, separators=None, default=None):
        self.skipkeys, self.ensure_ascii, self.allow_nan = skipkeys, ensure_ascii, allow_nan
        self.check_circular, self.sort_keys, self.indent = check_circular, sort_keys, indent
        if separators is not None:
            self.item_separator, self.key_separator = separators
        elif indent is not None:
            self.item_separator = ","
        if default is not None:
            self.default = default
    def default(self, o):
        raise TypeError(f"Object of type {o.__class__.__name__} is not JSON serializable")
    def encode(self, o):
        return "".join(self.iterencode(o))
    def iterencode(self, o, _one_shot=False):
        yield _json_text(self._plain(o), self)
    def _plain(self, o):
        if o is None or isinstance(o, (str, int, float)):
            return o
        if isinstance(o, (list, tuple)):
            return [self._plain(item) for item in o]
        if isinstance(o, dict):
            made = {}
            for key, value in sorted(o.items()) if self.sort_keys else o.items():
                if not isinstance(key, (str, int, float)) and key is not None:
                    if self.skipkeys:
                        continue
                    raise TypeError(f"keys must be str, int, float, bool or None, "
                                    f"not {key.__class__.__name__}")
                made[key] = self._plain(value)
            return made
        return self._plain(self.default(o))

def dumps(obj, *, skipkeys=False, ensure_ascii=True, check_circular=True, allow_nan=True,
          cls=None, indent=None, separators=None, default=None, sort_keys=False, **kw):
    if cls is None:
        cls = JSONEncoder
    return cls(skipkeys=skipkeys, ensure_ascii=ensure_ascii, check_circular=check_circular,
               allow_nan=allow_nan, indent=indent, separators=separators, default=default,
               sort_keys=sort_keys, **kw).encode(obj)

def dump(obj, fp, **kw):
    fp.write(dumps(obj, **kw))

def loads(s, *, cls=None, object_hook=None, parse_float=None, parse_int=None,
          parse_constant=None, object_pairs_hook=None, **kw):
    if cls is not None:
        return cls(**kw).decode(s)
    value = _json_value(s)
    if object_hook is None and object_pairs_hook is None:
        return value
    def hooked(value):
        if isinstance(value, list):
            return [hooked(item) for item in value]
        if isinstance(value, dict):
            made = {key: hooked(item) for key, item in value.items()}
            if object_pairs_hook is not None:
                return object_pairs_hook(list(made.items()))
            return object_hook(made)
        return value
    return hooked(value)

def load(fp, **kw):
    return loads(fp.read(), **kw)
"""

ASYNCIO = """
_tasks = []

def run(main, *, debug=None, loop_factory=None):
    if _state() == "running":
        raise RuntimeError("asyncio.run() cannot be called from a running event loop")
    if not iscoroutine(main):
        raise ValueError(f"a coroutine was expected, got {main!r}")
    try:
        return _run_in(_Loop(), main)
    finally:
        if loop_factory is None:
            set_event_loop(None)

def _run_in(loop, main):
    _active.append(loop)
    try:
        value = _drive(main)
        _finish()
    finally:
        _active.pop()
    return value

def _finish():
    while _tasks:
        _tasks.pop(0)._run()

async def sleep(delay, result=None):
    _finish()
    return result

class Task:
    def __init__(self, coro, name=None):
        self._coro, self._name, self._state = coro, name, "new"
        self._value = self._error = None
        self._callbacks = []
        _tasks.append(self)
    def _run(self):
        if self._state != "new":
            return
        self._state = "running"
        try:
            self._value = _drive(self._coro)
        except BaseException as error:
            self._error = error
        self._state = "done"
        for callback in self._callbacks:
            callback(self)
    def __await__(self):
        self._run()
        if self in _tasks:
            _tasks.remove(self)
        return self.result()
        yield
    def done(self):
        return self._state in ("done", "cancelled")
    def cancelled(self):
        return self._state == "cancelled"
    def cancel(self, msg=None):
        if self._state != "new":
            return False
        self._state, self._error = "cancelled", CancelledError()
        return True
    def result(self):
        if self._error is not None:
            raise self._error
        if self._state != "done":
            raise InvalidStateError("Result is not set.")
        return self._value
    def exception(self):
        return self._error
    def add_done_callback(self, callback, *, context=None):
        self._callbacks.append(callback)
    def get_name(self):
        return self._name
    def set_name(self, name):
        self._name = name

def create_task(coro, *, name=None, context=None):
    get_running_loop()
    return Task(coro, name)

def ensure_future(coro, *, loop=None):
    if iscoroutine(coro):
        if loop is None:
            get_event_loop()
        return Task(coro)
    return coro

async def _gathered(aws, return_exceptions):
    values = []
    for item in aws:
        if return_exceptions:
            try:
                values.append(await item)
            except Exception as error:
                values.append(error)
        else:
            values.append(await item)
    return values

def gather(*aws, return_exceptions=False):
    return _gathered([ensure_future(item) for item in aws], return_exceptions)

async def wait_for(aw, timeout, **kw):
    return await aw

async def shield(aw):
    return await aw

async def wait(aws, *, timeout=None, return_when=None):
    aws = list(aws)
    for item in aws:
        item._run()
    return set(aws), set()

def as_completed(aws, *, timeout=None):
    return iter(list(aws))

async def to_thread(func, /, *args, **kwargs):
    return _in_thread(func, *args, **kwargs)

class _Manager:
    async def __aenter__(self):
        return await self.acquire()
    async def __aexit__(self, *info):
        self.release()

class Lock(_Manager):
    def __init__(self, **kw):
        self._held = False
    async def acquire(self):
        if self._held:
            _suspend("a held lock")
        self._held = True
        return True
    def release(self):
        if not self._held:
            raise RuntimeError("Lock is not acquired.")
        self._held = False
    def locked(self):
        return self._held

class Semaphore(_Manager):
    def __init__(self, value=1, **kw):
        if value < 0:
            raise ValueError("Semaphore initial value must be >= 0")
        self._value = value
    async def acquire(self):
        if self._value == 0:
            _suspend("a used up semaphore")
        self._value -= 1
        return True
    def release(self):
        self._value += 1
    def locked(self):
        return self._value == 0

BoundedSemaphore = Semaphore

class Event:
    def __init__(self, **kw):
        self._set = False
    def is_set(self):
        return self._set
    def set(self):
        self._set = True
    def clear(self):
        self._set = False
    async def wait(self):
        if not self._set:
            _finish()
        if not self._set:
            _suspend("an event that is not set")
        return True

class Queue:
    def __init__(self, maxsize=0, **kw):
        self.maxsize, self._items = maxsize, []
    def qsize(self):
        return len(self._items)
    def empty(self):
        return not self._items
    def full(self):
        return 0 < self.maxsize <= len(self._items)
    def put_nowait(self, item):
        if self.full():
            raise QueueFull
        self._items.append(item)
    def get_nowait(self):
        if not self._items:
            raise QueueEmpty
        return self._items.pop(0)
    async def put(self, item):
        if self.full():
            _suspend("a full queue")
        self._items.append(item)
    async def get(self):
        if not self._items:
            _finish()
        if not self._items:
            _suspend("an empty queue")
        return self._items.pop(0)
    def task_done(self):
        pass
    async def join(self):
        _finish()

class _Loop:
    _closed = False
    def run_until_complete(self, future):
        if self._closed:
            raise RuntimeError("Event loop is closed")
        if _state() == "running":
            raise RuntimeError("This event loop is already running")
        return _run_in(self, future)
    def create_task(self, coro, *, name=None):
        return Task(coro, name)
    async def run_in_executor(self, executor, func, *args):
        return _in_thread(func, *args)
    def time(self):
        return _undecided("loop.time()", float)
    def close(self):
        if self.is_running():
            raise RuntimeError("Cannot close a running event loop")
        self._closed = True
    def is_running(self):
        return _state() == "running" and self is _active[-1]
    def is_closed(self):
        return self._closed
    def stop(self):
        pass
    def set_debug(self, enabled):
        pass
    async def shutdown_asyncgens(self):
        pass

# The loops that run, and what the thread knows: nothing yet, a loop, or that there is none.
_active = [_Loop()]
_current = ["unknown"]

def new_event_loop():
    return _Loop()

def get_running_loop():
    if _state() != "running":
        raise RuntimeError("no running event loop")
    return _active[-1]

def get_event_loop():
    if _state() == "running":
        return _active[-1]
    if _state() == "thread" or _current[0] is None:
        raise RuntimeError("There is no current event loop")
    if _current[0] == "unknown":
        if _no_loop():
            raise RuntimeError("There is no current event loop")
        _current[0] = _Loop()
    return _current[0]

def set_event_loop(loop):
    _current[0] = loop
"""

THREADING = """
class local:
    pass
"""

TEXTS = {
    "operator": OPERATOR,
    "io": IO,
    "heapq": HEAPQ,
    "bisect": BISECT,
    "weakref": WEAKREF,
    "ast": AST,
    "json": JSON,
    "asyncio": ASYNCIO,
    "threading": THREADING,
}
