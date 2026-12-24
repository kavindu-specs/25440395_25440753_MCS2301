"""Recursive-descent parser for MiniLang (Task 2) - TO BE WRITTEN.

The helper methods below handle the token stream and produce parse errors
in the required format. Write one parse_... method per nonterminal of your
grammar (grammar.ebnf), and rewrite left-recursive rules as loops
(left-associative) or right recursion (right-associative).
"""

from .ast_nodes import  (BinOp, Bool, Call, FunDef, If, Let, Neg, Node, Not,
                        Num, Var)
from .errors import ParseError
from .lexer import Token, tokenize

class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    # ---- helpers ----

    def peek(self) -> Token:
        return self.tokens[self.pos]

    def advance(self) -> Token:
        tok = self.tokens[self.pos]
        if tok.kind != "EOF":
            self.pos += 1
        return tok

    def check(self, kind: str, value: str | None = None) -> bool:
        tok = self.peek()
        return tok.kind == kind and (value is None or tok.value == value)

    def match(self, kind: str, value: str | None = None) -> bool:
        """Consume the next token if it matches; return whether it did."""
        if self.check(kind, value):
            self.advance()
            return True
        return False

    def expect(self, kind: str, value: str | None = None) -> Token:
        """Consume the next token, or raise a parse error at its position."""
        if self.check(kind, value):
            return self.advance()
        tok = self.peek()
        wanted = value if value is not None else kind.lower()
        raise ParseError(tok.line, tok.col, wanted)

    # ---- grammar ----

    def parse_program(self) -> Node:
        node = self.parse_expr()
        self.expect("EOF")          # the whole input must be one expression
        return node

    def parse_expr(self) -> Node:
        if self.match("KEYWORD", "let"):
            if self.match("KEYWORD", "fun"):
                name = self.expect("IDENT").value
                self.expect("OP", "(")
                param = self.expect("IDENT").value
                self.expect("OP", ")")
                self.expect("OP", "=")
                body = self.parse_expr()
                self.expect("KEYWORD", "in")
                rest = self.parse_expr()
                return FunDef(name, param, body, rest)
            name = self.expect("IDENT").value
            self.expect("OP", "=")
            value = self.parse_expr()
            self.expect("KEYWORD", "in")
            body = self.parse_expr()
            return Let(name, value, body)

        if self.match("KEYWORD", "if"):
            cond = self.parse_expr()
            self.expect("KEYWORD", "then")
            then_branch = self.parse_expr()
            self.expect("KEYWORD", "else")
            else_branch = self.parse_expr()
            return If(cond, then_branch, else_branch)

        return self.parse_or()

    def parse_or(self) -> Node:
        node = self.parse_xor()

        while self.match("KEYWORD", "or"):
            right = self.parse_xor()
            node = BinOp("or", node, right)

        return node

    def parse_xor(self) -> Node:
        node = self.parse_and()

        while self.match("KEYWORD", "xor"):
            right = self.parse_and()
            node = BinOp("xor", node, right)

        return node

    def parse_and(self) -> Node:
        node = self.parse_not()

        while self.match("KEYWORD", "and"):
            right = self.parse_not()
            node = BinOp("and", node, right)

        return node

    def parse_not(self) -> Node:
        if self.match("KEYWORD", "not"):
            return Not(self.parse_not())

        return self.parse_comparison()

    # Comparisons: non-associative

    def parse_comparison(self) -> Node:
        node = self.parse_additive()

        if self.match("OP", "<"):
            right = self.parse_additive()
            node = BinOp("<", node, right)

        elif self.match("OP", "=="):
            right = self.parse_additive()
            node = BinOp("==", node, right)

        return node

    # Addition and subtraction: left-associative

    def parse_additive(self) -> Node:
        node = self.parse_multiplicative()

        while self.check("OP", "+") or self.check("OP", "-"):
            op = self.advance().value
            right = self.parse_multiplicative()
            node = BinOp(op, node, right)

        return node

    # Multiplication and division: left-associative

    def parse_multiplicative(self) -> Node:
        node = self.parse_unary()

        while self.check("OP", "*") or self.check("OP", "/"):
            op = self.advance().value
            right = self.parse_unary()
            node = BinOp(op, node, right)

        return node

    # Unary minus: weaker than ^, stronger than * and /

    def parse_unary(self) -> Node:
        if self.match("OP", "-"):
            return Neg(self.parse_unary())

        return self.parse_power()

    # Exponentiation: left-associative because d1 = 5

    def parse_power(self) -> Node:
        node = self.parse_primary()

        while self.match("OP", "^"):
            right = self.parse_signed_primary()
            node = BinOp("^", node, right)

        return node

    # Supports negative exponent operands

    def parse_signed_primary(self) -> Node:
        if self.match("OP", "-"):
            return Neg(self.parse_primary())

        return self.parse_primary()

    # Literals, variables, function calls and grouping

    def parse_primary(self) -> Node:
        if self.check("INT"):
            return Num(int(self.advance().value))

        if self.match("KEYWORD", "true"):
            return Bool(True)

        if self.match("KEYWORD", "false"):
            return Bool(False)

        if self.check("IDENT"):
            name = self.advance().value

            if self.match("OP", "("):
                arg = self.parse_expr()
                self.expect("OP", ")")
                return Call(name, arg)

            return Var(name)

        if self.match("OP", "("):
            node = self.parse_expr()
            self.expect("OP", ")")
            return node

        tok = self.peek()
        raise ParseError(tok.line, tok.col, "an expression")



def parse(source: str) -> Node:
    return Parser(tokenize(source)).parse_program()
