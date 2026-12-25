"""Error types for MiniLang.

The assignment requires every error to be printed as exactly one line that
starts with one of these prefixes:

    PARSE ERROR at <line>:<col>: expected <token>
    TYPE ERROR: <message>
    RUNTIME ERROR: <message>

Each class below builds that line in its constructor, so str(error) is always
the text to print. The class methods give the standard messages used by the
parser, type checker and interpreter, so the same mistake is always reported
with the same wording.
"""


def _one_line(text: str) -> str:
    """Collapse any whitespace (including newlines) into single spaces."""
    return " ".join(str(text).split())


def _describe(tok_kind: str, tok_value: str) -> str:
    """How a token is named in a message, e.g. 'x', '+', or end of input."""
    if tok_kind == "EOF":
        return "end of input"
    return f"'{tok_value}'"


class MiniLangError(Exception):
    """Base class for all MiniLang errors.

    `prefix` is the required start of the printed line; `message` is the
    part after it.
    """

    prefix = "ERROR"

    def __init__(self, message: str):
        self.message = _one_line(message)
        super().__init__(self.format())

    def format(self) -> str:
        return f"{self.prefix}: {self.message}"

    def __str__(self) -> str:
        return self.format()


# ---------------------------------------------------------------------------
# Syntax errors (lexer and parser, Task 2)
# ---------------------------------------------------------------------------

class ParseError(MiniLangError):
    """PARSE ERROR at <line>:<col>: expected <token>

    `line` and `col` are 1-based and point at the token where parsing failed
    (comment lines are counted). `expected` names what the parser wanted
    there, for example 'in', ')' or 'an expression'.
    """

    prefix = "PARSE ERROR"

    def __init__(self, line: int, col: int, expected: str):
        self.line, self.col = line, col
        self.expected = _one_line(expected)
        super().__init__(f"expected {self.expected}")

    def format(self) -> str:
        return f"{self.prefix} at {self.line}:{self.col}: {self.message}"

    @classmethod
    def unexpected(cls, tok, expected: str) -> "ParseError":
        """Wanted `expected` but found the token `tok`."""
        return cls(tok.line, tok.col,
                   f"{expected}, found {_describe(tok.kind, tok.value)}")

    @classmethod
    def bad_character(cls, line: int, col: int, ch: str) -> "ParseError":
        """A character that cannot start any token."""
        return cls(line, col, f"a valid token, found '{ch}'")


# ---------------------------------------------------------------------------
# Static semantic errors (type checker, Task 3)
# ---------------------------------------------------------------------------

class TypeCheckError(MiniLangError):
    """TYPE ERROR: <message>"""

    prefix = "TYPE ERROR"

    @classmethod
    def undeclared(cls, name: str) -> "TypeCheckError":
        return cls(f"undeclared variable '{name}'")

    @classmethod
    def operand(cls, op: str, expected: str, actual: str,
                side: str = "") -> "TypeCheckError":
        """An operand of `op` has the wrong type.

        `side` is 'left', 'right' or '' (for unary operators such as
        'not' and unary minus).
        """
        where = f"{side} operand" if side else "operand"
        return cls(f"{where} of '{op}' must be {expected}, got {actual}")

    @classmethod
    def condition(cls, actual: str) -> "TypeCheckError":
        return cls(f"condition of 'if' must be bool, got {actual}")

    @classmethod
    def branches(cls, then_type: str, else_type: str) -> "TypeCheckError":
        return cls(f"branches of 'if' have different types: "
                   f"then is {then_type}, else is {else_type}")

    @classmethod
    def not_a_function(cls, name: str, actual: str) -> "TypeCheckError":
        return cls(f"'{name}' is not a function, it has type {actual}")

    @classmethod
    def function_as_value(cls, name: str) -> "TypeCheckError":
        return cls(f"function '{name}' can only be called, "
                   f"not used as a value")

    @classmethod
    def argument(cls, name: str, actual: str) -> "TypeCheckError":
        return cls(f"argument of '{name}' must be int, got {actual}")

    @classmethod
    def function_body(cls, name: str, actual: str) -> "TypeCheckError":
        return cls(f"body of function '{name}' must be int, got {actual}")

    @classmethod
    def let_value(cls, name: str, actual: str) -> "TypeCheckError":
        """A let binding whose value is not an int or bool."""
        return cls(f"value bound to '{name}' must be int or bool, "
                   f"got {actual}")


# ---------------------------------------------------------------------------
# Dynamic semantic errors (interpreter, Task 4)
# ---------------------------------------------------------------------------

class RuntimeErrorML(MiniLangError):
    """RUNTIME ERROR: <message>"""

    prefix = "RUNTIME ERROR"

    @classmethod
    def division_by_zero(cls) -> "RuntimeErrorML":
        return cls("division by zero")

    @classmethod
    def negative_exponent(cls, exponent: int) -> "RuntimeErrorML":
        return cls(f"negative exponent {exponent} in '^'")

    @classmethod
    def too_deep(cls) -> "RuntimeErrorML":
        """Function calls nested deeper than Python's recursion limit.

        Functions cannot call themselves under static scoping, but under
        --scope=dynamic a body calls whatever function the name means at the
        call, so two functions can end up calling each other.
        """
        return cls("function calls nested too deeply "
                   "(possible infinite recursion)")

    @classmethod
    def unbound(cls, name: str) -> "RuntimeErrorML":
        return cls(f"unbound variable '{name}'")

    @classmethod
    def not_a_function(cls, name: str) -> "RuntimeErrorML":
        return cls(f"'{name}' is not a function")

    @classmethod
    def wrong_type(cls, op: str, expected: str, actual: str) -> "RuntimeErrorML":
        """A value of the wrong type reached an operator at run time.

        The type checker uses static scoping, so under --scope=dynamic a free
        variable in a function body can be bound to a value of a different
        type at the call (e.g. an int at the definition, a bool at the call).
        """
        return cls(f"'{op}' expected {expected}, got {actual}")
