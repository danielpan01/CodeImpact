# V8 source-only label review

Drafted by Codex before recommendations. Independent review has not occurred. Review the pinned diff and the setup and arguments at each definition. Counts refer to definitions, not individual parameter rows.

## ini_path_protocol

IniConfig converts paths with os.fspath and normalizes paths passed into parsing and errors.

pytest-dev/iniconfig, production-only, MIT. [Complete source](cases/ini_path_protocol.json) · [Tree, license and hash receipts](provenance/ini_path_protocol.json)

```diff
--- base/setup.py
+++ head/setup.py
@@ -1,7 +1,7 @@
-from setuptools import setup
+from setuptools import setup  # type: ignore[import]

 # Ensures that setuptools_scm is installed, so wheels get proper versions
-import setuptools_scm  # noqa
+import setuptools_scm  # type: ignore[import]


 def local_scheme(version: object) -> str:
--- base/src/iniconfig/__init__.py
+++ head/src/iniconfig/__init__.py
@@ -17,6 +17,7 @@
     cast,
 )

+import os

 if TYPE_CHECKING:
     from typing_extensions import Final
@@ -35,7 +36,7 @@
     config: Final[IniConfig]
     name: Final[str]

-    def __init__(self, config: IniConfig, name: str):
+    def __init__(self, config: IniConfig, name: str) -> None:
         self.config = config
         self.name = name

@@ -57,7 +58,7 @@
         section: Mapping[str, str] = self.config.sections.get(self.name, {})

         def lineof(key: str) -> int:
-            return self.config.lineof(self.name, key)  # type: ignore
+            return self.config.lineof(self.name, key)  # type: ignore[return-value]

         yield from sorted(section, key=lineof)

@@ -71,14 +72,17 @@
     sections: Final[Mapping[str, Mapping[str, str]]]

     def __init__(
-        self, path: str, data: str | None = None, encoding: str = "utf-8"
+        self,
+        path: str | os.PathLike[str],
+        data: str | None = None,
+        encoding: str = "utf-8",
     ) -> None:
-        self.path = str(path)  # convenience
+        self.path = os.fspath(path)
         if data is None:
             with open(self.path, encoding=encoding) as fp:
                 data = fp.read()

-        tokens = _parse.parse_lines(path, data.splitlines(True))
+        tokens = _parse.parse_lines(self.path, data.splitlines(True))

         self._sources = {}
         sections_data: dict[str, dict[str, str]]
@@ -86,15 +90,17 @@

         for lineno, section, name, value in tokens:
             if section is None:
-                raise ParseError(path, lineno, "no section header defined")
+                raise ParseError(self.path, lineno, "no section header defined")
             self._sources[section, name] = lineno
             if name is None:
                 if section in self.sections:
-                    raise ParseError(path, lineno, f"duplicate section {section!r}")
+                    raise ParseError(
+                        self.path, lineno, f"duplicate section {section!r}"
+                    )
                 sections_data[section] = {}
             else:
                 if name in self.sections[section]:
-                    raise ParseError(path, lineno, f"duplicate name {name!r}")
+                    raise ParseError(self.path, lineno, f"duplicate name {name!r}")
                 assert value is not None
                 sections_data[section][name] = value

--- base/src/iniconfig/exceptions.py
+++ head/src/iniconfig/exceptions.py
@@ -10,8 +10,8 @@
     lineno: Final[int]
     msg: Final[str]

-    def __init__(self, path: str, lineno: int, msg: str):
-        Exception.__init__(self, path, lineno, msg)
+    def __init__(self, path: str, lineno: int, msg: str) -> None:
+        super().__init__(path, lineno, msg)
         self.path = path
         self.lineno = lineno
         self.msg = msg
```

### Affected (21)

- `testing/test_iniconfig.py::test_ParseError` — Constructs ParseError directly; its initializer changes the call to the Exception base. [base 88–90](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L88-L90) · [head 88–90](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L88-L90)
- `testing/test_iniconfig.py::test_config_contains` — IniConfig('x.ini', data=dedent('\n          [section1]\n          value=1\n          [section2]\n    enters the changed path coercion before parsing or lookup. [base 225–239](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L225-L239) · [head 225–239](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L225-L239)
- `testing/test_iniconfig.py::test_config_iter` — IniConfig('x.ini', data=dedent('\n          [section1]\n          value=1\n          [section2]\n    enters the changed path coercion before parsing or lookup. [base 205–222](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L205-L222) · [head 205–222](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L205-L222)
- `testing/test_iniconfig.py::test_continuation_cant_be_after_section` — Invalid input in parse_a_error raises ParseError, whose initializer now forwards via super(). [base 98–100](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L98-L100) · [head 98–100](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L98-L100)
- `testing/test_iniconfig.py::test_continuation_needs_perceeding_token` — Invalid input in parse_a_error raises ParseError, whose initializer now forwards via super(). [base 93–95](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L93-L95) · [head 93–95](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L93-L95)
- `testing/test_iniconfig.py::test_error_on_weird_lines` — Invalid input in parse_a_error raises ParseError, whose initializer now forwards via super(). [base 108–115](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L108-L115) · [head 108–115](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L108-L115)
- `testing/test_iniconfig.py::test_example_pypirc` — IniConfig('pypirc', data=dedent('\n        [distutils]\n        index-servers =\n            pypi\n  enters the changed path coercion before parsing or lookup. [base 261–288](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L261-L288) · [head 261–288](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L261-L288)
- `testing/test_iniconfig.py::test_iniconfig_duplicate_key_fails` — IniConfig('x', data='[section]\nname = Alice\nname = bob') enters the changed path coercion before parsing or lookup. [base 142–146](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L142-L146) · [head 142–146](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L142-L146)
- `testing/test_iniconfig.py::test_iniconfig_from_file` — IniConfig(path=str(path)) enters the changed path coercion before parsing or lookup. [base 118–127](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L118-L127) · [head 118–127](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L118-L127)
- `testing/test_iniconfig.py::test_iniconfig_get_convert` — IniConfig('x', data='[section]\nint = 1\nfloat = 1.1') enters the changed path coercion before parsing or lookup. [base 165–168](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L165-L168) · [head 165–168](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L165-L168)
- `testing/test_iniconfig.py::test_iniconfig_get_missing` — IniConfig('x', data='[section]\nint = 1\nfloat = 1.1') enters the changed path coercion before parsing or lookup. [base 171–174](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L171-L174) · [head 171–174](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L171-L174)
- `testing/test_iniconfig.py::test_iniconfig_lineof` — IniConfig('x.ini', data='[section]\nvalue = 1\n[section2]\n# comment\nvalue =2') enters the changed path coercion before parsing or lookup. [base 149–162](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L149-L162) · [head 149–162](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L149-L162)
- `testing/test_iniconfig.py::test_iniconfig_section_first` — IniConfig('x', data='name=1') enters the changed path coercion before parsing or lookup. [base 130–133](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L130-L133) · [head 130–133](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L130-L133)
- `testing/test_iniconfig.py::test_iniconig_section_duplicate_fails` — IniConfig('x', data='[section]\n[section]') enters the changed path coercion before parsing or lookup. [base 136–139](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L136-L139) · [head 136–139](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L136-L139)
- `testing/test_iniconfig.py::test_iter_file_order` — IniConfig('x.ini', data='\n[section2] #cpython dict ordered before section\nvalue = 1\nvalue2 = 2 #  enters the changed path coercion before parsing or lookup. [base 242–258](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L242-L258) · [head 242–258](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L242-L258)
- `testing/test_iniconfig.py::test_missing_section` — IniConfig('x', data='[section]\nvalue=1') enters the changed path coercion before parsing or lookup. [base 185–188](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L185-L188) · [head 185–188](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L185-L188)
- `testing/test_iniconfig.py::test_parse_empty` — IniConfig('sample', '') enters the changed path coercion before parsing or lookup. [base 81–85](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L81-L85) · [head 81–85](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L81-L85)
- `testing/test_iniconfig.py::test_section_cant_be_empty` — Invalid input in parse_a_error raises ParseError, whose initializer now forwards via super(). [base 103–105](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L103-L105) · [head 103–105](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L103-L105)
- `testing/test_iniconfig.py::test_section_get` — IniConfig('x', data='[section]\nvalue=1') enters the changed path coercion before parsing or lookup. [base 177–182](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L177-L182) · [head 177–182](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L177-L182)
- `testing/test_iniconfig.py::test_section_getitem` — IniConfig('x', data='[section]\nvalue=1') enters the changed path coercion before parsing or lookup. [base 191–194](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L191-L194) · [head 191–194](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L191-L194)
- `testing/test_iniconfig.py::test_section_iter` — IniConfig('x', data='[section]\nvalue=1') enters the changed path coercion before parsing or lookup. [base 197–202](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L197-L202) · [head 197–202](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L197-L202)

### Unaffected (3)

- `testing/test_iniconfig.py::test_api_import` — Only compares the unchanged __all__ export list. [base 291–292](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L291-L292) · [head 291–292](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L291-L292)
- `testing/test_iniconfig.py::test_iscommentline_true` — Each input goes directly to the unchanged comment predicate. [base 295–305](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L295-L305) · [head 295–305](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L295-L305)
- `testing/test_iniconfig.py::test_tokenize` — Fixture rows call parse_lines directly and compare successful tokens; none constructs IniConfig or a ParseError. [base 76–78](https://github.com/pytest-dev/iniconfig/blob/10583b86c3de36764f27e24f453eb9fe91c2ab3f/testing/test_iniconfig.py#L76-L78) · [head 76–78](https://github.com/pytest-dev/iniconfig/blob/0253ff11d9e2ca1967df615185d0f52c983ee642/testing/test_iniconfig.py#L76-L78)

### Uncertain (0)


## ini_parser_extraction

The line parser becomes a public-module dependency, with a new export list and parsing tests.

pytest-dev/iniconfig, paired, MIT. [Complete source](cases/ini_parser_extraction.json) · [Tree, license and hash receipts](provenance/ini_parser_extraction.json)

```diff
--- base/src/iniconfig/__init__.py
+++ head/src/iniconfig/__init__.py
@@ -21,24 +21,14 @@
 if TYPE_CHECKING:
     from typing_extensions import Final

-__all__ = ["IniConfig", "ParseError"]
+__all__ = ["IniConfig", "ParseError", "COMMENTCHARS", "iscommentline"]

 from .exceptions import ParseError
-
-COMMENTCHARS = "#;"
+from . import _parse
+from ._parse import COMMENTCHARS, iscommentline

 _D = TypeVar("_D")
 _T = TypeVar("_T")
-
-
-_str_default = cast(Callable[[str], str], str)
-
-
-class _ParsedLine(NamedTuple):
-    lineno: int
-    section: str | None
-    name: str | None
-    value: str | None


 class SectionWrapper:
@@ -88,7 +78,7 @@
             with open(self.path, encoding=encoding) as fp:
                 data = fp.read()

-        tokens = self._parse(data.splitlines(True))
+        tokens = _parse.parse_lines(path, data.splitlines(True))

         self._sources = {}
         sections_data: dict[str, dict[str, str]]
@@ -96,81 +86,17 @@

         for lineno, section, name, value in tokens:
             if section is None:
-                self._raise(lineno, "no section header defined")
+                raise ParseError(path, lineno, "no section header defined")
             self._sources[section, name] = lineno
             if name is None:
                 if section in self.sections:
-                    self._raise(lineno, f"duplicate section {section!r}")
+                    raise ParseError(path, lineno, f"duplicate section {section!r}")
                 sections_data[section] = {}
             else:
                 if name in self.sections[section]:
-                    self._raise(lineno, f"duplicate name {name!r}")
+                    raise ParseError(path, lineno, f"duplicate name {name!r}")
                 assert value is not None
                 sections_data[section][name] = value
-
-    def _raise(self, lineno: int, msg: str) -> NoReturn:
-        raise ParseError(self.path, lineno, msg)
-
-    def _parse(self, line_iter: list[str]) -> list[_ParsedLine]:
-        result: list[_ParsedLine] = []
-        section = None
-        for lineno, line in enumerate(line_iter):
-            name, data = self._parseline(line, lineno)
-            # new value
-            if name is not None and data is not None:
-                result.append(_ParsedLine(lineno, section, name, data))
-            # new section
-            elif name is not None and data is None:
-                if not name:
-                    self._raise(lineno, "empty section name")
-                section = name
-                result.append(_ParsedLine(lineno, section, None, None))
-            # continuation
-            elif name is None and data is not None:
-                if not result:
-                    self._raise(lineno, "unexpected value continuation")
-                last = result.pop()
-                if last.name is None:
-                    self._raise(lineno, "unexpected value continuation")
-
-                if last.value:
-                    last = last._replace(value=f"{last.value}\n{data}")
-                else:
-                    last = last._replace(value=data)
-                result.append(last)
-        return result
-
-    def _parseline(self, line: str, lineno: int) -> tuple[str | None, str | None]:
-        # blank lines
-        if iscommentline(line):
-            line = ""
-        else:
-            line = line.rstrip()
-        if not line:
-            return None, None
-        # section
-        if line[0] == "[":
-            realline = line
-            for c in COMMENTCHARS:
-                line = line.split(c)[0].rstrip()
-            if line[-1] == "]":
-                return line[1:-1], None
-            return None, realline.strip()
-        # value
-        elif not line[0].isspace():
-            try:
-                name, value = line.split("=", 1)
-                if ":" in name:
-                    raise ValueError()
-            except ValueError:
-                try:
-                    name, value = line.split(":", 1)
-                except ValueError:
-                    self._raise(lineno, "unexpected line: %r" % line)
-            return name.strip(), value.strip()
-        # continuation
-        else:
-            return None, line.strip()

     def lineof(self, section: str, name: str | None = None) -> int | None:
         lineno = self._sources.get((section, name))
@@ -247,8 +173,3 @@

     def __contains__(self, arg: str) -> bool:
         return arg in self.sections
-
-
-def iscommentline(line: str) -> bool:
-    c = line.lstrip()[:1]
-    return c in COMMENTCHARS
--- base/src/iniconfig/_parse.py
+++ head/src/iniconfig/_parse.py
@@ -0,0 +1,82 @@
+from __future__ import annotations
+from .exceptions import ParseError
+
+from typing import NamedTuple
+
+
+COMMENTCHARS = "#;"
+
+
+class _ParsedLine(NamedTuple):
+    lineno: int
+    section: str | None
+    name: str | None
+    value: str | None
+
+
+def parse_lines(path: str, line_iter: list[str]) -> list[_ParsedLine]:
+    result: list[_ParsedLine] = []
+    section = None
+    for lineno, line in enumerate(line_iter):
+        name, data = _parseline(path, line, lineno)
+        # new value
+        if name is not None and data is not None:
+            result.append(_ParsedLine(lineno, section, name, data))
+        # new section
+        elif name is not None and data is None:
+            if not name:
+                raise ParseError(path, lineno, "empty section name")
+            section = name
+            result.append(_ParsedLine(lineno, section, None, None))
+        # continuation
+        elif name is None and data is not None:
+            if not result:
+                raise ParseError(path, lineno, "unexpected value continuation")
+            last = result.pop()
+            if last.name is None:
+                raise ParseError(path, lineno, "unexpected value continuation")
+
+            if last.value:
+                last = last._replace(value=f"{last.value}\n{data}")
+            else:
+                last = last._replace(value=data)
+            result.append(last)
+    return result
+
+
+def _parseline(path: str, line: str, lineno: int) -> tuple[str | None, str | None]:
+    # blank lines
+    if iscommentline(line):
+        line = ""
+    else:
+        line = line.rstrip()
+    if not line:
+        return None, None
+    # section
+    if line[0] == "[":
+        realline = line
+        for c in COMMENTCHARS:
+            line = line.split(c)[0].rstrip()
+        if line[-1] == "]":
+            return line[1:-1], None
+        return None, realline.strip()
+    # value
+    elif not line[0].isspace():
+        try:
+            name, value = line.split("=", 1)
+            if ":" in name:
+                raise ValueError()
+        except ValueError:
+            try:
+                name, value = line.split(":", 1)
+            except ValueError:
+                raise ParseError(path, lineno, "unexpected line: %r" % line)
+        return name.strip(), value.strip()
+    # continuation
+    else:
+        return None, line.strip()
+
+
+def iscommentline(line: str) -> bool:
+    c = line.lstrip()[:1]
+    return c in COMMENTCHARS
--- base/src/iniconfig/exceptions.py
+++ head/src/iniconfig/exceptions.py
@@ -1,9 +1,9 @@
-
 from __future__ import annotations
 from typing import TYPE_CHECKING

 if TYPE_CHECKING:
     from typing_extensions import Final
+

 class ParseError(Exception):
     path: Final[str]
@@ -17,4 +17,4 @@
         self.msg = msg

     def __str__(self) -> str:
-        return f"{self.path}:{self.lineno + 1}: {self.msg}"
+        return f"{self.path}:{self.lineno + 1}: {self.msg}"
--- base/testing/test_iniconfig.py
+++ head/testing/test_iniconfig.py
@@ -1,6 +1,7 @@
 from __future__ import annotations
 import pytest
-from iniconfig import IniConfig, ParseError, __all__ as ALL, _ParsedLine as PL
+from iniconfig import IniConfig, ParseError, __all__ as ALL
+from iniconfig._parse import _ParsedLine as PL
 from iniconfig import iscommentline
 from textwrap import dedent
 from pathlib import Path
@@ -58,12 +59,18 @@


 def parse(input: str) -> list[PL]:
-    ini = IniConfig("sample", data="")
-    return ini._parse(input.splitlines(True))
-
-
-def parse_a_error(input: str) -> pytest.ExceptionInfo[ParseError]:
-    return pytest.raises(ParseError, parse, input)
+    from iniconfig._parse import parse_lines
+
+    return parse_lines("sample", input.splitlines(True))
+
+
+def parse_a_error(input: str) -> ParseError:
+    try:
+        parse(input)
+    except ParseError as e:
+        return e
+    else:
+        raise ValueError(input)


 def test_tokenize(input: str, expected: list[PL]) -> None:
@@ -84,18 +91,18 @@


 def test_continuation_needs_perceeding_token() -> None:
-    excinfo = parse_a_error(" Foo")
-    assert excinfo.value.lineno == 0
+    err = parse_a_error(" Foo")
+    assert err.lineno == 0


 def test_continuation_cant_be_after_section() -> None:
-    excinfo = parse_a_error("[section]\n Foo")
-    assert excinfo.value.lineno == 1
+    err = parse_a_error("[section]\n Foo")
+    assert err.lineno == 1


 def test_section_cant_be_empty() -> None:
-    excinfo = parse_a_error("[]")
-    assert excinfo.value.lineno == 0
+    err = parse_a_error("[]")
+    assert err.lineno == 0


 @pytest.mark.parametrize(
@@ -282,7 +289,7 @@


 def test_api_import() -> None:
-    assert ALL == ["IniConfig", "ParseError"]
+    assert ALL == ["IniConfig", "ParseError", "COMMENTCHARS", "iscommentline"]


 @pytest.mark.parametrize(
```

### Affected (23)

- `testing/test_iniconfig.py::test_api_import` — The edited assertion checks the two new names exported in __all__. [base 284–285](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L284-L285) · [head 291–292](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L291-L292)
- `testing/test_iniconfig.py::test_config_contains` — The IniConfig construction in this test now delegates its supplied data to the extracted parse_lines function. [base 218–232](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L218-L232) · [head 225–239](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L225-L239)
- `testing/test_iniconfig.py::test_config_iter` — The IniConfig construction in this test now delegates its supplied data to the extracted parse_lines function. [base 198–215](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L198-L215) · [head 205–222](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L205-L222)
- `testing/test_iniconfig.py::test_continuation_cant_be_after_section` — The exception helper now invokes the extracted line parser; the error assertions exercise that path. [base 91–93](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L91-L93) · [head 98–100](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L98-L100)
- `testing/test_iniconfig.py::test_continuation_needs_perceeding_token` — The exception helper now invokes the extracted line parser; the error assertions exercise that path. [base 86–88](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L86-L88) · [head 93–95](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L93-L95)
- `testing/test_iniconfig.py::test_error_on_weird_lines` — The exception helper now invokes the extracted line parser; the error assertions exercise that path. [base 101–108](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L101-L108) · [head 108–115](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L108-L115)
- `testing/test_iniconfig.py::test_example_pypirc` — The IniConfig construction in this test now delegates its supplied data to the extracted parse_lines function. [base 254–281](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L254-L281) · [head 261–288](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L261-L288)
- `testing/test_iniconfig.py::test_iniconfig_duplicate_key_fails` — The IniConfig construction in this test now delegates its supplied data to the extracted parse_lines function. [base 135–139](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L135-L139) · [head 142–146](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L142-L146)
- `testing/test_iniconfig.py::test_iniconfig_from_file` — The IniConfig construction in this test now delegates its supplied data to the extracted parse_lines function. [base 111–120](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L111-L120) · [head 118–127](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L118-L127)
- `testing/test_iniconfig.py::test_iniconfig_get_convert` — The IniConfig construction in this test now delegates its supplied data to the extracted parse_lines function. [base 158–161](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L158-L161) · [head 165–168](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L165-L168)
- `testing/test_iniconfig.py::test_iniconfig_get_missing` — The IniConfig construction in this test now delegates its supplied data to the extracted parse_lines function. [base 164–167](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L164-L167) · [head 171–174](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L171-L174)
- `testing/test_iniconfig.py::test_iniconfig_lineof` — The IniConfig construction in this test now delegates its supplied data to the extracted parse_lines function. [base 142–155](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L142-L155) · [head 149–162](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L149-L162)
- `testing/test_iniconfig.py::test_iniconfig_section_first` — The IniConfig construction in this test now delegates its supplied data to the extracted parse_lines function. [base 123–126](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L123-L126) · [head 130–133](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L130-L133)
- `testing/test_iniconfig.py::test_iniconig_section_duplicate_fails` — The IniConfig construction in this test now delegates its supplied data to the extracted parse_lines function. [base 129–132](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L129-L132) · [head 136–139](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L136-L139)
- `testing/test_iniconfig.py::test_iscommentline_true` — iscommentline now resolves through the package re-export to the relocated _parse function. [base 288–298](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L288-L298) · [head 295–305](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L295-L305)
- `testing/test_iniconfig.py::test_iter_file_order` — The IniConfig construction in this test now delegates its supplied data to the extracted parse_lines function. [base 235–251](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L235-L251) · [head 242–258](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L242-L258)
- `testing/test_iniconfig.py::test_missing_section` — The IniConfig construction in this test now delegates its supplied data to the extracted parse_lines function. [base 178–181](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L178-L181) · [head 185–188](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L185-L188)
- `testing/test_iniconfig.py::test_parse_empty` — The IniConfig construction in this test now delegates its supplied data to the extracted parse_lines function. [base 74–78](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L74-L78) · [head 81–85](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L81-L85)
- `testing/test_iniconfig.py::test_section_cant_be_empty` — The exception helper now invokes the extracted line parser; the error assertions exercise that path. [base 96–98](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L96-L98) · [head 103–105](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L103-L105)
- `testing/test_iniconfig.py::test_section_get` — The IniConfig construction in this test now delegates its supplied data to the extracted parse_lines function. [base 170–175](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L170-L175) · [head 177–182](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L177-L182)
- `testing/test_iniconfig.py::test_section_getitem` — The IniConfig construction in this test now delegates its supplied data to the extracted parse_lines function. [base 184–187](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L184-L187) · [head 191–194](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L191-L194)
- `testing/test_iniconfig.py::test_section_iter` — The IniConfig construction in this test now delegates its supplied data to the extracted parse_lines function. [base 190–195](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L190-L195) · [head 197–202](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L197-L202)
- `testing/test_iniconfig.py::test_tokenize` — Each fixture row now goes through the test helper into _parse.parse_lines instead of IniConfig._parse. [base 69–71](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L69-L71) · [head 76–78](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L76-L78)

### Unaffected (1)

- `testing/test_iniconfig.py::test_ParseError` — Direct construction and stringification use unchanged exception behavior; this test never enters the extracted parser. [base 81–83](https://github.com/pytest-dev/iniconfig/blob/95fc7f9c3c776ed8bd7e775f6a42d0b4b64a5e40/testing/test_iniconfig.py#L81-L83) · [head 88–90](https://github.com/pytest-dev/iniconfig/blob/03b726258a7bd4b679c8b57ba065e3c7f0d9a64c/testing/test_iniconfig.py#L88-L90)

### Uncertain (0)


## classify_cached_key

Both import records replace their local key descriptor with functools.cached_property.

asottile/classify-imports, production-only, MIT. [Complete source](cases/classify_cached_key.json) · [Tree, license and hash receipts](provenance/classify_cached_key.json)

```diff
--- base/classify_imports.py
+++ head/classify_imports.py
@@ -7,24 +7,10 @@
 import os.path
 import stat
 import sys
-from typing import Any
 from typing import Callable
 from typing import Generator
-from typing import Generic
 from typing import Iterable
 from typing import NamedTuple
-from typing import TypeVar
-
-T = TypeVar('T')
-
-
-class cached_property(Generic[T]):
-    def __init__(self, func: Callable[[Any], T]) -> None:
-        self._func = func
-
-    def __get__(self, instance: object, owner: type[Any]) -> T:
-        ret = instance.__dict__[self._func.__name__] = self._func(instance)
-        return ret


 class Classified:
@@ -214,7 +200,7 @@
     def module_base(self) -> str:
         return self.module.partition('.')[0]

-    @cached_property
+    @functools.cached_property
     def key(self) -> ImportKey:
         alias = self.node.names[0]
         return ImportKey(alias.name, alias.asname or '')
@@ -266,7 +252,7 @@
     def module_base(self) -> str:
         return self.module.partition('.')[0]

-    @cached_property
+    @functools.cached_property
     def key(self) -> ImportFromKey:
         alias = self.node.names[0]
         return ImportFromKey(self.module, alias.name, alias.asname or '')
```

### Affected (15)

- `tests/classify_imports_test.py::test_from_import_hashable` — Set insertion calls the record hash, which reads the edited cached key. [base 457–461](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L457-L461) · [head 457–461](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L457-L461)
- `tests/classify_imports_test.py::test_from_import_key` — The assertion accesses key directly or through sort_key, which unpacks the cached descriptor. [base 381–383](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L381-L383) · [head 381–383](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L381-L383)
- `tests/classify_imports_test.py::test_from_import_key_from_python_ast` — The assertion accesses key directly or through sort_key, which unpacks the cached descriptor. [base 265–277](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L265-L277) · [head 265–277](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L265-L277)
- `tests/classify_imports_test.py::test_from_import_sort_key` — The assertion accesses key directly or through sort_key, which unpacks the cached descriptor. [base 386–388](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L386-L388) · [head 386–388](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L386-L388)
- `tests/classify_imports_test.py::test_from_import_split` — The multi-alias row compares fresh split objects with separately parsed objects in a list, invoking equality and the changed key descriptor. [base 402–423](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L402-L423) · [head 402–423](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L402-L423)
- `tests/classify_imports_test.py::test_future_from_always_first` — sort uses attrgetter("sort_key") on each populated group; evaluating sort_key reads the replaced key descriptor. [base 524–534](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L524-L534) · [head 524–534](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L524-L534)
- `tests/classify_imports_test.py::test_import_import_equality_casing` — Direct object comparison enters the record equality method and reads key on the operands. [base 308–312](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L308-L312) · [head 308–312](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L308-L312)
- `tests/classify_imports_test.py::test_import_import_hashable` — Set insertion calls the record hash, which reads the edited cached key. [base 464–468](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L464-L468) · [head 464–468](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L464-L468)
- `tests/classify_imports_test.py::test_import_import_key` — The assertion accesses key directly or through sort_key, which unpacks the cached descriptor. [base 300–301](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L300-L301) · [head 300–301](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L300-L301)
- `tests/classify_imports_test.py::test_import_import_sort_key` — The assertion accesses key directly or through sort_key, which unpacks the cached descriptor. [base 304–305](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L304-L305) · [head 304–305](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L304-L305)
- `tests/classify_imports_test.py::test_import_import_sort_key_from_python_ast` — The assertion accesses key directly or through sort_key, which unpacks the cached descriptor. [base 280–288](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L280-L288) · [head 280–288](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L280-L288)
- `tests/classify_imports_test.py::test_import_import_split` — The multi-alias row compares fresh split objects with separately parsed objects in a list, invoking equality and the changed key descriptor. [base 326–340](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L326-L340) · [head 326–340](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L326-L340)
- `tests/classify_imports_test.py::test_import_obj_from_str` — Direct object comparison enters the record equality method and reads key on the operands. [base 484–497](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L484-L497) · [head 484–497](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L484-L497)
- `tests/classify_imports_test.py::test_passes_through_kwargs_to_classify` — sort uses attrgetter("sort_key") on each populated group; evaluating sort_key reads the replaced key descriptor. [base 537–555](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L537-L555) · [head 537–555](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L537-L555)
- `tests/classify_imports_test.py::test_separate_import_before_from` — sort uses attrgetter("sort_key") on each populated group; evaluating sort_key reads the replaced key descriptor. [base 508–521](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L508-L521) · [head 508–521](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L508-L521)

### Unaffected (29)

- `tests/classify_imports_test.py::test_application_directories` — The calls classify a module name and settings, without reading either import-record key. Autouse cache clearing also bypasses both descriptors. [base 215–226](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L215-L226) · [head 215–226](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L215-L226)
- `tests/classify_imports_test.py::test_application_directory_case` — The calls classify a module name and settings, without reading either import-record key. Autouse cache clearing also bypasses both descriptors. [base 229–237](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L229-L237) · [head 229–237](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L229-L237)
- `tests/classify_imports_test.py::test_classify_base` — The calls classify a module name and settings, without reading either import-record key. Autouse cache clearing also bypasses both descriptors. [base 72–93](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L72-L93) · [head 72–93](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L72-L93)
- `tests/classify_imports_test.py::test_classify_embedded_builtin` — The calls classify a module name and settings, without reading either import-record key. Autouse cache clearing also bypasses both descriptors. [base 188–194](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L188-L194) · [head 188–194](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L188-L194)
- `tests/classify_imports_test.py::test_classify_pythonpath_dot_app` — The calls classify a module name and settings, without reading either import-record key. Autouse cache clearing also bypasses both descriptors. [base 168–171](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L168-L171) · [head 168–171](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L168-L171)
- `tests/classify_imports_test.py::test_classify_pythonpath_multiple` — The calls classify a module name and settings, without reading either import-record key. Autouse cache clearing also bypasses both descriptors. [base 174–177](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L174-L177) · [head 174–177](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L174-L177)
- `tests/classify_imports_test.py::test_classify_pythonpath_third_party` — The calls classify a module name and settings, without reading either import-record key. Autouse cache clearing also bypasses both descriptors. [base 162–165](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L162-L165) · [head 162–165](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L162-L165)
- `tests/classify_imports_test.py::test_classify_pythonpath_zipimport` — The calls classify a module name and settings, without reading either import-record key. Autouse cache clearing also bypasses both descriptors. [base 180–185](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L180-L185) · [head 180–185](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L180-L185)
- `tests/classify_imports_test.py::test_empty_directory_is_not_package` — The calls classify a module name and settings, without reading either import-record key. Autouse cache clearing also bypasses both descriptors. [base 209–212](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L209-L212) · [head 209–212](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L209-L212)
- `tests/classify_imports_test.py::test_file_existing_is_application_level` — The calls classify a module name and settings, without reading either import-record key. Autouse cache clearing also bypasses both descriptors. [base 197–200](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L197-L200) · [head 197–200](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L197-L200)
- `tests/classify_imports_test.py::test_from_import_is_multiple` — Reads the bool installed at construction from the alias count; neither key is read. [base 391–399](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L391-L399) · [head 391–399](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L391-L399)
- `tests/classify_imports_test.py::test_from_import_node` — The fixture constructs a record and the assertion reads the AST node directly. [base 377–378](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L377-L378) · [head 377–378](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L377-L378)
- `tests/classify_imports_test.py::test_from_import_repr` — String/repr formatting reads node.names and the module text directly, bypassing key. [base 452–454](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L452-L454) · [head 452–454](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L452-L454)
- `tests/classify_imports_test.py::test_from_import_str` — String/repr formatting reads node.names and the module text directly, bypassing key. [base 426–435](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L426-L435) · [head 426–435](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L426-L435)
- `tests/classify_imports_test.py::test_from_import_str_normalizes_whitespace` — String/repr formatting reads node.names and the module text directly, bypassing key. [base 438–449](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L438-L449) · [head 438–449](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L438-L449)
- `tests/classify_imports_test.py::test_get_app_removes_duplicate_app_dirs` — Path deduplication/filtering operates on directory arguments without constructing an Import or ImportFrom key. [base 59–62](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L59-L62) · [head 59–62](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L59-L62)
- `tests/classify_imports_test.py::test_get_app_removes_non_existent_app_dirs` — Path deduplication/filtering operates on directory arguments without constructing an Import or ImportFrom key. [base 65–69](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L65-L69) · [head 65–69](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L65-L69)
- `tests/classify_imports_test.py::test_import_import_is_multiple` — Reads the bool installed at construction from the alias count; neither key is read. [base 315–323](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L315-L323) · [head 315–323](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L315-L323)
- `tests/classify_imports_test.py::test_import_import_node` — The fixture constructs a record and the assertion reads the AST node directly. [base 296–297](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L296-L297) · [head 296–297](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L296-L297)
- `tests/classify_imports_test.py::test_import_import_repr` — String/repr formatting reads node.names and the module text directly, bypassing key. [base 355–357](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L355-L357) · [head 355–357](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L355-L357)
- `tests/classify_imports_test.py::test_import_import_str` — String/repr formatting reads node.names and the module text directly, bypassing key. [base 343–352](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L343-L352) · [head 343–352](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L343-L352)
- `tests/classify_imports_test.py::test_import_import_str_normalizes_whitespace` — String/repr formatting reads node.names and the module text directly, bypassing key. [base 360–369](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L360-L369) · [head 360–369](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L360-L369)
- `tests/classify_imports_test.py::test_local_imports` — String/repr formatting reads node.names and the module text directly, bypassing key. [base 471–481](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L471-L481) · [head 471–481](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L471-L481)
- `tests/classify_imports_test.py::test_package_existing_is_application_level` — The calls classify a module name and settings, without reading either import-record key. Autouse cache clearing also bypasses both descriptors. [base 203–206](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L203-L206) · [head 203–206](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L203-L206)
- `tests/classify_imports_test.py::test_symlink_path_different` — The calls classify a module name and settings, without reading either import-record key. Autouse cache clearing also bypasses both descriptors. [base 125–131](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L125-L131) · [head 125–131](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L125-L131)
- `tests/classify_imports_test.py::test_symlink_path_directory` — The calls classify a module name and settings, without reading either import-record key. Autouse cache clearing also bypasses both descriptors. [base 134–141](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L134-L141) · [head 134–141](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L134-L141)
- `tests/classify_imports_test.py::test_true_namespace_package` — The calls classify a module name and settings, without reading either import-record key. Autouse cache clearing also bypasses both descriptors. [base 112–119](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L112-L119) · [head 112–119](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L112-L119)
- `tests/classify_imports_test.py::test_unclassifiable_application_modules` — The calls classify a module name and settings, without reading either import-record key. Autouse cache clearing also bypasses both descriptors. [base 240–251](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L240-L251) · [head 240–251](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L240-L251)
- `tests/classify_imports_test.py::test_unclassifiable_application_modules_ignores_future` — The calls classify a module name and settings, without reading either import-record key. Autouse cache clearing also bypasses both descriptors. [base 254–262](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L254-L262) · [head 254–262](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L254-L262)

### Uncertain (1)

- `tests/classify_imports_test.py::test_spec_is_none` — The in-process classification bypasses key lookup, but the subprocess imports from its own search path; its initialization cannot be fixed from the two trees. [base 96–109](https://github.com/asottile/classify-imports/blob/a3bf54cdcfa302c928ae7b9f3e4efda45dc53e46/tests/classify_imports_test.py#L96-L109) · [head 96–109](https://github.com/asottile/classify-imports/blob/681ddd5cc4bf8320ddf396a19632b7fdde3118d1/tests/classify_imports_test.py#L96-L109)

## identify_env_shebang

Prefix slicing removes env and optional -S safely and routes nix-shell; the table gains two env-only forms.

pre-commit/identify, paired, MIT. [Complete source](cases/identify_env_shebang.json) · [Tree, license and hash receipts](provenance/identify_env_shebang.json)

```diff
--- base/identify/identify.py
+++ head/identify/identify.py
@@ -191,14 +191,14 @@
             return ()

     cmd = tuple(_shebang_split(first_line.strip()))
-    if cmd and cmd[0] == '/usr/bin/env':
-        if cmd[1] == '-S':
-            cmd = cmd[2:]
-        else:
-            cmd = cmd[1:]
-
-        if cmd == ('nix-shell',):
-            return _parse_nix_shebang(bytesio, cmd)
+    if cmd[:2] == ('/usr/bin/env', '-S'):
+        cmd = cmd[2:]
+    elif cmd[:1] == ('/usr/bin/env',):
+        cmd = cmd[1:]
+
+    if cmd == ('nix-shell',):
+        return _parse_nix_shebang(bytesio, cmd)
+
     return cmd


--- base/tests/identify_test.py
+++ head/tests/identify_test.py
@@ -325,6 +325,8 @@
         (b'#!\x00\x00\x00\x00', ()),
         # shebang lines with multiple arguments
         (b'#!/usr/bin/env -S python -u', ('python', '-u')),
+        (b'#!/usr/bin/env', ()),
+        (b'#!/usr/bin/env -S', ()),
     ),
 )
 def test_parse_shebang(s, expected):
```

### Affected (4)

- `tests/identify_test.py::test_parse_shebang` — The changed parameter table calls parse_shebang on two new literal env forms; prefix slicing handles the one-item command. [base 249–331](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L249-L331) · [head 249–333](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L249-L333)
- `tests/identify_test.py::test_parse_shebang_from_file_simple` — The test creates an executable extensionless file containing /usr/bin/env python; file parsing enters the changed env-prefix branch. [base 345–349](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L345-L349) · [head 347–351](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L347-L351)
- `tests/identify_test.py::test_tags_from_path_file_with_incomplete_shebang` — The executable starts with #! and whitespace. Splitting yields an empty tuple and reaches the edited prefix tests. [base 87–93](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L87-L93) · [head 87–93](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L87-L93)
- `tests/identify_test.py::test_tags_from_path_file_with_shebang_executable` — The test creates an executable extensionless file containing /usr/bin/env python; file parsing enters the changed env-prefix branch. [base 104–110](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L104-L110) · [head 104–110](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L104-L110)

### Unaffected (30)

- `tests/cli_test.py::test_identify_cli` — The CLI uses filename-only mode or a .py name with known tags; neither reads shebang text. [base 6–10](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/cli_test.py#L6-L10) · [head 6–10](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/cli_test.py#L6-L10)
- `tests/cli_test.py::test_identify_cli_filename_only` — The CLI uses filename-only mode or a .py name with known tags; neither reads shebang text. [base 13–17](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/cli_test.py#L13-L17) · [head 13–17](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/cli_test.py#L13-L17)
- `tests/cli_test.py::test_identify_cli_filename_only_unidentified` — The CLI uses filename-only mode or a .py name with known tags; neither reads shebang text. [base 20–24](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/cli_test.py#L20-L24) · [head 20–24](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/cli_test.py#L20-L24)
- `tests/extensions_test.py::test_extensions_have_binary_or_text` — Only checks constant tag/extension/name sets built from data; no file or command is parsed. [base 8–11](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/extensions_test.py#L8-L11) · [head 8–11](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/extensions_test.py#L8-L11)
- `tests/extensions_test.py::test_mutually_exclusive_check_types` — Only checks constant tag/extension/name sets built from data; no file or command is parsed. [base 26–30](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/extensions_test.py#L26-L30) · [head 26–30](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/extensions_test.py#L26-L30)
- `tests/extensions_test.py::test_names_have_binary_or_text` — Only checks constant tag/extension/name sets built from data; no file or command is parsed. [base 14–17](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/extensions_test.py#L14-L17) · [head 14–17](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/extensions_test.py#L14-L17)
- `tests/extensions_test.py::test_need_binary_check_do_not_specify_text_binary` — Only checks constant tag/extension/name sets built from data; no file or command is parsed. [base 20–23](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/extensions_test.py#L20-L23) · [head 20–23](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/extensions_test.py#L20-L23)
- `tests/identify_test.py::test_all_tags_contains_all_groups` — Only checks constant tag/extension/name sets built from data; no file or command is parsed. [base 25–34](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L25-L34) · [head 25–34](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L25-L34)
- `tests/identify_test.py::test_all_tags_contains_each_type` — Only checks constant tag/extension/name sets built from data; no file or command is parsed. [base 37–42](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L37-L42) · [head 37–42](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L37-L42)
- `tests/identify_test.py::test_all_tags_includes_basic_ones` — Only checks constant tag/extension/name sets built from data; no file or command is parsed. [base 17–22](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L17-L22) · [head 17–22](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L17-L22)
- `tests/identify_test.py::test_file_is_text_does_not_exist` — Text detection inspects bytes or opens the missing file and raises; it does not invoke parse_shebang. [base 243–246](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L243-L246) · [head 243–246](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L243-L246)
- `tests/identify_test.py::test_file_is_text_simple` — Text detection inspects bytes or opens the missing file and raises; it does not invoke parse_shebang. [base 237–240](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L237-L240) · [head 237–240](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L237-L240)
- `tests/identify_test.py::test_is_text` — Text detection inspects bytes or opens the missing file and raises; it does not invoke parse_shebang. [base 216–234](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L216-L234) · [head 216–234](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L216-L234)
- `tests/identify_test.py::test_license_exact_identification` — license_id normalizes license text and compares it with license data. Its optional distance call receives license strings, with no source route into shebang parsing. [base 373–391](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L373-L391) · [head 375–393](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L375-L393)
- `tests/identify_test.py::test_license_identification` — license_id normalizes license text and compares it with license data. Its optional distance call receives license strings, with no source route into shebang parsing. [base 369–370](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L369-L370) · [head 371–372](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L371-L372)
- `tests/identify_test.py::test_license_not_identified` — license_id normalizes license text and compares it with license data. Its optional distance call receives license strings, with no source route into shebang parsing. [base 394–395](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L394-L395) · [head 396–397](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L396-L397)
- `tests/identify_test.py::test_parse_shebang_from_file_nonexecutable` — The non-executable fixture skips shebang parsing even though its contents contain env. [base 339–342](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L339-L342) · [head 341–344](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L341-L344)
- `tests/identify_test.py::test_parse_shebang_open_raises_einval` — The test patches open to raise EINVAL, handled before any command is read. [base 352–358](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L352-L358) · [head 354–360](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L354-L360)
- `tests/identify_test.py::test_tags_from_filename` — Looks up supplied names in tag tables; this lookup never parses an executable. [base 151–197](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L151-L197) · [head 151–197](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L151-L197)
- `tests/identify_test.py::test_tags_from_interpreter` — Looks up supplied names in tag tables; this lookup never parses an executable. [base 200–213](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L200-L213) · [head 200–213](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L200-L213)
- `tests/identify_test.py::test_tags_from_path_binary` — The executable begins with ELF bytes. parse_shebang returns at the two-byte prefix check, before any changed command slicing. [base 113–119](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L113-L119) · [head 113–119](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L113-L119)
- `tests/identify_test.py::test_tags_from_path_broken_symlink` — In tags_from_path, lstat identifies a link; no command-prefix handling is reached. [base 74–77](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L74-L77) · [head 74–77](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L74-L77)
- `tests/identify_test.py::test_tags_from_path_directory` — In tags_from_path, directory mode returns early; no command-prefix handling is reached. [base 51–54](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L51-L54) · [head 51–54](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L51-L54)
- `tests/identify_test.py::test_tags_from_path_does_not_exist` — In tags_from_path, lstat fails; no command-prefix handling is reached. [base 45–48](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L45-L48) · [head 45–48](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L45-L48)
- `tests/identify_test.py::test_tags_from_path_file_with_shebang_non_executable` — The non-executable fixture skips shebang parsing even though its contents contain env. [base 96–101](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L96-L101) · [head 96–101](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L96-L101)
- `tests/identify_test.py::test_tags_from_path_plist_binary` — In tags_from_path, the plist extension supplies tags before the binary probe; no command-prefix handling is reached. [base 122–131](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L122-L131) · [head 122–131](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L122-L131)
- `tests/identify_test.py::test_tags_from_path_plist_text` — In tags_from_path, the plist extension supplies tags before the text probe; no command-prefix handling is reached. [base 134–148](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L134-L148) · [head 134–148](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L134-L148)
- `tests/identify_test.py::test_tags_from_path_simple_file` — In tags_from_path, the .py extension supplies file tags; no command-prefix handling is reached. [base 80–84](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L80-L84) · [head 80–84](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L80-L84)
- `tests/identify_test.py::test_tags_from_path_socket` — In tags_from_path, socket mode returns early; no command-prefix handling is reached. [base 63–71](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L63-L71) · [head 63–71](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L63-L71)
- `tests/identify_test.py::test_tags_from_path_symlink` — In tags_from_path, link mode returns early; no command-prefix handling is reached. [base 57–60](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L57-L60) · [head 57–60](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L57-L60)

### Uncertain (2)

- `tests/cli_test.py::test_file_not_found` — The test relies on absence of a relative filename in the process cwd without creating an isolated directory. A different existing executable could enter shebang parsing. [base 27–31](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/cli_test.py#L27-L31) · [head 27–31](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/cli_test.py#L27-L31)
- `tests/identify_test.py::test_parse_shebang_from_file_does_not_exist` — The test relies on absence of a relative filename in the process cwd without creating an isolated directory. A different existing executable could enter shebang parsing. [base 334–336](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/tests/identify_test.py#L334-L336) · [head 336–338](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/identify_test.py#L336-L338)

## Scope and review status

All four base/head pairs have the same discovered IDs within each case. The
static inventory records no outside-policy test-shaped definitions or
unparseable supported files in either revision. Parameter rows, doctests and
non-Python files are outside the definition count. In identify, the symlink
and two vendored Python paths are outside the reader's supported scope.
The Git tree inventory retains their identities. INIConfig's conftest refers
to README doctests. No runtime collection or independent human review took
place. [Exact discovery inventories](discovery.json)
