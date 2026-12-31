# What a proof through a project metaclass claims

This text extends the [operation contract](../operation-reach-v1/CONTRACT.md), which holds unchanged for everything
else. It was written before any implementation and any measurement of this study. The producer and both checkers
share only these two texts. Neither side may read the other's code. Before the first measurement, a review by the
authors of both checkers corrected five sentences about the order of the namespace, subscripted bases, protocols and
conflicts.

A *project metaclass* is a captured class whose method order ends in `type`, with `abc.ABCMeta` as the only outside
class allowed before it. The analyzed text stays inert.

## 1. The class statement

Python runs a `class` statement in this order, and so does a proof:

1. The decorators, the bases and the keyword values evaluate from left to right. `metaclass=` is taken out.
2. The metaclass is the most derived one among the given metaclass and the metaclasses of all bases. A captured
   class without one has `type`, or `abc.ABCMeta` when an outside base brings it. The candidates are compared one
   after the other. The statement raises `TypeError` at the first one that is neither above nor below the best one
   so far. Where a later candidate derives from both, a side may also refuse.
3. The body runs in a new namespace. It holds `__module__`, `__qualname__`, `__annotations__` if the body annotates a
   name, `__doc__` if the body starts with a text, and then the names that the body binds, in the order of their
   first binding. Private names are mangled. If a method uses `super` or `__class__`, `__classcell__` comes last.
4. The metaclass is called with the name, the tuple of bases, this namespace and the remaining keywords. Without
   any base the tuple is empty.
5. The result is decorated, from the inside out, and bound.

The names that only newer releases add to a namespace (`__firstlineno__`, `__static_attributes__`,
`__type_params__`, `__annotate__`) are not modeled. Code that would treat them differently from `__module__` or
`__qualname__` can mislead both sides. This is a known limit, not an assumption of a record.

## 2. Calling a metaclass

`Meta(name, bases, namespace, **keywords)` finds `__new__` in the method order of `Meta` and calls it with `Meta` in
front. If the result is an instance of `Meta`, `__init__` of the result's metaclass runs with the new class and the
same arguments. Otherwise the result is bound as it is, without `__init__`.

* `type.__new__(Meta, name, bases, namespace, **keywords)` creates the class. `abc.ABCMeta.__new__` does the same and
  then determines the abstract members. Both are also reached as `super().__new__(...)` and
  `super(Meta, first).__new__(...)`.
  * The class gets a *copy* of the namespace. A later change of the namespace does not change the class.
  * The class attributes are the ones that the namespace holds at this moment, including added and replaced ones and
    without deleted ones. A function named `__new__` becomes a static method, and `__init_subclass__` and
    `__class_getitem__` become class methods.
  * Next `__set_name__` runs for each value of the namespace whose class defines it, in order. Then
    `__init_subclass__` of the next class in the method order runs with the keywords. `object.__init_subclass__`
    raises `TypeError` for any keyword.
* `type.__init__(cls, name, bases, namespace, **keywords)` and `abc.ABCMeta.__init__` do nothing with a class name,
  a tuple and a dictionary, whatever the keywords are.
* `type.__call__(cls, *args, **keywords)` creates an ordinary instance: `__new__` of the class, then `__init__`.

## 3. The class as an object

* `type(cls)` and `cls.__class__` are the metaclass. `isinstance(cls, Meta)`, `isinstance(cls, type)` and
  `issubclass(Meta, type)` hold.
* Reading `cls.name` asks three places in this order: a property (or another object with `__get__` and one of
  `__set__` and `__delete__`) in the method order of the metaclass, then the method order of the class, then any
  other attribute in the method order of the metaclass. A function of the metaclass is bound to the class. An
  instance of the class does not see attributes of the metaclass.
* Assigning `cls.name = value` calls the setter of a metaclass property with that name, or raises `AttributeError`
  if it has none. An object with `__set__` gets the value too, also when it has no `__get__`. One that
  has only `__delete__` makes the assignment raise `AttributeError`. Otherwise the assignment changes the class.
* Calling `cls(...)` uses `__call__` of the metaclass if a captured class defines it, and `type.__call__` otherwise.
  A `__call__` in the class itself plays no part.
* `super()` in a method of the metaclass continues in the method order of the *type* of the first argument. For
  `__new__` this argument is the metaclass itself.
* The implicit use of any other special method on the class object asks the metaclass only.

## 4. What is refused

No claim is made, and the parent decision stands, when one of these is met:

* a captured metaclass, or a class before `type` in its order, that defines `__prepare__`, `__getattribute__`,
  `__getattr__`, `__setattr__`, `__delattr__`, `__instancecheck__`, `__subclasscheck__`, `__eq__`, `__ne__`,
  `__hash__`, `__bool__`, `__len__`, `__iter__`, `__next__`, `__contains__`, `__getitem__`, `__dir__`, `mro` or
  `__subclasses__`
* a metaclass of a metaclass that is captured, and a metaclass that derives from an outside class other than
  `abc.ABCMeta`, such as `enum.EnumMeta`
* `type.__new__` with a name, bases or keys of the namespace that are not fully known, with other bases or another
  name than the statement gave, or called more than once or never for one statement while a class is returned
* a namespace that lost `__classcell__` although a method needs it, or a returned class that is not the one for which
  the statement created this cell
* a class with a project metaclass that also has an outside base other than `object`, `abc.ABC` or `typing.Generic`,
  or that is an enumeration, a named tuple or a typed dictionary. A protocol has a metaclass of its own, which
  conflicts with every supported one
* a class with a project metaclass and a subscripted base, such as `Generic[T]`, which adds `__orig_bases__` to the
  namespace. A checker may follow it
* an exception that leaves `__set_name__`. Python 3.12 stopped wrapping it in a `RuntimeError`
* reading, replacing or removing `__annotations__` of the namespace. Python 3.14 no longer stores it there
* an explicit call of a project metaclass or of `type` with three arguments, wherever the parent contract did not
  already cover it
* reading or changing `__abstractmethods__` of such a class at any time, and its `__bases__` or `__mro__` while its
  metaclass still builds it
* an outside function that makes a class from such a class or counts its abstract members again, such as
  `types.new_class`, `dataclasses.make_dataclass` or `abc.update_abstractmethods`

## 5. Changed operations inside class creation

* Code of a metaclass that runs during an import is startup code. An operation in it is reached when the import runs
  it, like every other startup statement.
* A namespace with a changed, added or missing name hands that difference to the metaclass. For a complete path
  without the change, every changed name of the class body counts as read once a project metaclass receives the
  namespace. For an arrival it counts only where the code reads that very name. Passing the name in a loop over the
  namespace is no arrival.
* Everything stored on the class by the metaclass, such as a registry or a table of handlers, is ordinary project
  state. A later loop over it reads what the metaclass stored.
* Neither side adds an assumption for the steps in sections 1 to 3. A record names the same assumptions as before.

## 6. What stays the same

Two proofs for one test cancel each other. Only the intersection of the producer and the checker is used. A test
that the parent method proved keeps its proof in every order. The extended method is asked only about changes in
which a class derives from `type` or `abc.ABCMeta`, or a class statement names a metaclass. `metaclass=ABCMeta` alone
is enough for that. Labels, project names and case names are never an input.

## 7. Errors of the parent that are not repeated

The parent method is sealed, so its own errors stay in it. The extension follows Python in these places, with or
without a project metaclass. Each side may compute the answer or make no claim.

* A descriptor without `__get__` does not hide a value that the instance stores under the same name. With `__set__`
  it still takes every write. One that has only `__delete__` makes a write raise `AttributeError`.
* A class attribute that outside code made can be a descriptor. When the instance also stores that name, the result
  is undecided. The same holds for a mock that a patch puts on the class.
* A patch writes like an assignment. It raises `AttributeError` for a name without a slot, a member of an enumeration,
  a frozen data class or a property without a setter. A `__setattr__` or `__delattr__` of the class runs for it.
  `mock.patch.object` also raises for a name that does not exist.
* The type of an enumeration or of a class that derives from `abc.ABC` is not `type`.
* `abc.ABCMeta` counts abstract members once, when the class is made: the ones in its namespace, and the ones that a
  base still counts as open. An `abc.abstractmethod` in a plain mixin does not count.
* `object.__new__` raises `TypeError` for a class with open abstract members, also through `super()`.
* `__dict__` of a class cannot be written.
* `__module__` in a class body replaces the name of the file's module, and `__qualname__` of a class made in a
  function contains `<locals>`.
