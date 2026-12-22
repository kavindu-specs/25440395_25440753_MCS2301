"""Type checker for MiniLang (Task 3).

This follows the attribute grammar in the report (Appendix A):

  * env  - INHERITED attribute: a dict from names to types, passed DOWN the
           tree. Each let / let fun builds a new, extended dict for its body,
           so a binding is visible only inside its scope.
  * type - SYNTHESISED attribute: the type of each expression, computed from
           the types of its children and returned UP the tree.

type_of(node, env) computes node.type given node.env: one case per
production. A type error is raised as soon as a semantic rule's condition
fails.

Types:
    int, bool       values
    int -> int      a function (only ever bound by `let fun`, and can only
                    be called, never used as a value)
"""
from .ast_nodes import (BinOp, Bool, Call, FunDef, If, Let, Neg, Node, Not,
                        Num, Var)
from .errors import TypeCheckError

INT, BOOL, FUN = "int", "bool", "int -> int"

# Binary operators: op -> (left operand type, right operand type, result type)
ARITHMETIC = {op: (INT, INT, INT) for op in ("+", "-", "*", "/", "^")}
COMPARISON = {op: (INT, INT, BOOL) for op in ("<", "==")}
LOGICAL = {op: (BOOL, BOOL, BOOL) for op in ("and", "or", "xor")}
BINARY_TYPES = {**ARITHMETIC, **COMPARISON, **LOGICAL}


def type_of(node: Node, env: dict[str, str]) -> str:
    match node:

        # Expr -> INT          Expr.type = int
        case Num():
            return INT

        # Expr -> true|false   Expr.type = bool
        case Bool():
            return BOOL

        # Expr -> id           Expr.type = lookup(Expr.env, id)
        #                      error if id is not in env, or is a function
        case Var(name=name):
            if name not in env:
                raise TypeCheckError.undeclared(name)
            if env[name] == FUN:
                raise TypeCheckError.function_as_value(name)
            return env[name]

        # Expr -> Expr1 op Expr2
        #   Expr1.env = Expr.env ; Expr2.env = Expr.env
        #   Expr1.type and Expr2.type must match the operand types of op
        #   Expr.type = result type of op
        case BinOp(op=op, left=left, right=right):
            if op not in BINARY_TYPES:
                raise TypeCheckError(f"unknown operator '{op}'")
            want_left, want_right, result = BINARY_TYPES[op]
            left_type = type_of(left, env)
            if left_type != want_left:
                raise TypeCheckError.operand(op, want_left, left_type, "left")
            right_type = type_of(right, env)
            if right_type != want_right:
                raise TypeCheckError.operand(op, want_right, right_type,
                                             "right")
            return result

        # Expr -> not Expr1    Expr1.env = Expr.env
        #                      Expr1.type must be bool ; Expr.type = bool
        case Not(expr=expr):
            t = type_of(expr, env)
            if t != BOOL:
                raise TypeCheckError.operand("not", BOOL, t)
            return BOOL

        # Expr -> - Expr1      (variant construct A, unary minus)
        #                      Expr1.env = Expr.env
        #                      Expr1.type must be int ; Expr.type = int
        case Neg(expr=expr):
            t = type_of(expr, env)
            if t != INT:
                raise TypeCheckError.operand("-", INT, t)
            return INT

        # Expr -> if Expr1 then Expr2 else Expr3
        #   Expr1.env = Expr2.env = Expr3.env = Expr.env
        #   Expr1.type must be bool
        #   Expr2.type must equal Expr3.type
        #   Expr.type = Expr2.type
        case If(cond=cond, then_branch=then_branch, else_branch=else_branch):
            cond_type = type_of(cond, env)
            if cond_type != BOOL:
                raise TypeCheckError.condition(cond_type)
            then_type = type_of(then_branch, env)
            else_type = type_of(else_branch, env)
            if then_type != else_type:
                raise TypeCheckError.branches(then_type, else_type)
            return then_type

        # Expr -> let id = Expr1 in Expr2
        #   Expr1.env = Expr.env
        #   Expr2.env = Expr.env[id -> Expr1.type]
        #   Expr.type = Expr2.type
        case Let(name=name, value=value, body=body):
            value_type = type_of(value, env)
            if value_type not in (INT, BOOL):
                raise TypeCheckError.let_value(name, value_type)
            return type_of(body, {**env, name: value_type})

        # Expr -> let fun f ( x ) = Expr1 in Expr2
        #   Expr1.env = Expr.env[x -> int]      (f is NOT visible: no recursion)
        #   Expr1.type must be int
        #   Expr2.env = Expr.env[f -> int -> int]
        #   Expr.type = Expr2.type
        case FunDef(name=name, param=param, body=body, rest=rest):
            body_type = type_of(body, {**env, param: INT})
            if body_type != INT:
                raise TypeCheckError.function_body(name, body_type)
            return type_of(rest, {**env, name: FUN})

        # Expr -> f ( Expr1 )
        #   Expr1.env = Expr.env
        #   lookup(Expr.env, f) must be int -> int
        #   Expr1.type must be int
        #   Expr.type = int
        case Call(name=name, arg=arg):
            if name not in env:
                raise TypeCheckError.undeclared(name)
            if env[name] != FUN:
                raise TypeCheckError.not_a_function(name, env[name])
            arg_type = type_of(arg, env)
            if arg_type != INT:
                raise TypeCheckError.argument(name, arg_type)
            return INT

    raise TypeCheckError(f"unsupported expression {type(node).__name__}")


def check(node: Node) -> str:
    """Type-check a whole program, starting from the empty environment."""
    return type_of(node, {})
