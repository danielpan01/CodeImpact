"""Finite value-boundary facts for a small object/array scanner.

We need only the first possible dispatch to a numeric guard. In particular
we don't evaluate numbers, materialize objects or implement recovery.
"""

from dataclasses import dataclass, field

from scripts.argument_syntax import DECLINE, guard


@dataclass
class Cursor:
    text: str
    pos: int = 0
    spans: list = field(default_factory=list)
    values: list = field(default_factory=list)
    numeric: int | None = None

    def peek(self):
        return self.text[self.pos : self.pos + 1]

    def record(self, kind, start):
        guard(len(self.spans) < 128 and self.pos > start)
        self.spans.append([kind, start, self.pos])

    def trivia(self):
        while self.peek():
            if self.peek() in " \t\n\r\v\f":
                self.pos += 1
            elif self.text.startswith("//", self.pos):
                start = self.pos
                while self.peek() and self.peek() != "\n":
                    self.pos += 1
                self.record("comment", start)
            else:
                break

    def quoted(self, kind):
        start = self.pos
        quote = self.peek()
        guard(quote in ('"', "'"))
        self.pos += 1
        while self.peek() != quote:
            guard(self.peek() and ord(self.peek()) >= 32)
            if self.peek() == "\\":
                self.pos += 1
                guard(self.peek() in ("\\", "n", "t", "'", '"'))
            self.pos += 1
        self.pos += 1
        self.record(kind, start)

    def key(self):
        start = self.pos
        if self.peek().isalpha() or self.peek() == "_":
            while self.peek().isalnum() or self.peek() == "_":
                self.pos += 1
            self.record("identifier", start)
        else:
            self.quoted("quoted key")
        self.trivia()
        guard(self.peek() == ":")
        self.pos += 1
        self.trivia()

    def value(self, depth=0):
        start = self.pos
        guard(depth <= 8 and self.peek() and len(self.spans) < 128)
        if self.peek() in ("[", "{"):
            close = "]" if self.peek() == "[" else "}"
            self.pos += 1
            self.trivia()
            while self.peek() != close:
                if close == "}":
                    self.key()
                self.value(depth + 1)
                if self.numeric is not None:
                    return
                self.trivia()
                if self.peek() == close:
                    break
                guard(self.peek() == ",")
                self.pos += 1
                self.trivia()
            self.pos += 1
            self.record("array" if close == "]" else "object", start)
        elif self.peek() in ("'", '"'):
            self.quoted("string")
            self.values.append("string")
        elif self.peek().isdigit() or self.peek() in ("+", "-"):
            if not self.peek().isdigit():
                guard(self.text[self.pos + 1 : self.pos + 2].isdigit())
            self.numeric = start
        else:
            word = next(w for w in ("null", "true", "false") if self.text.startswith(w, self.pos))
            self.pos += len(word)
            self.record(word, start)
            self.values.append(word)


def scan(text):
    try:
        guard(type(text) is str and len(text) <= 2048 and text.isascii())
        c = Cursor(text)
        c.trivia()
        c.value()
        if c.numeric is not None:
            return dict(result="number", offset=c.numeric, token=text[c.numeric])
        c.trivia()
        guard(c.pos == len(text))
        return dict(result="bypass", values=c.values, spans=c.spans)
    except DECLINE:
        return dict(result="unknown")


def first_key(mapping):
    """Only the first insertion. Two literal bracket separators, no target regex."""
    guard(type(mapping) is dict and 1 <= len(mapping) <= 16)
    first = next(iter(mapping))
    guard(type(first) is str and first.isascii() and len(first) <= 256)
    stripped = first.replace(" ", "")
    parts = [x for x in stripped.replace("]", "[").split("[") if x]
    total = -2 + sum(len(p) + 2 for p in parts)
    return dict(
        first=first, parts=parts, check=total, length=len(stripped), fails=total != len(stripped)
    )
