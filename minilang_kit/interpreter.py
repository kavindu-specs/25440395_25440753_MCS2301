"""Interpreter for MiniLang (Task 4) - TO BE WRITTEN.

scope is 'static' or 'dynamic'. Raise RuntimeErrorML(message) for run-time
errors such as division by zero.

Integer division rounds toward zero, so (0 - 7) / 2 is -3. Python's // rounds
down (-7 // 2 is -4), so do not use it directly for negative operands.
A negative exponent in ^ is a run-time error.
"""
from dataclasses import dataclass

from .ast_nodes import (
    BinOp,
    Bool,
    Call,
    FunDef,
    If,
    Let,
    Max,
    Neg,
    Node,
    Not,
    Num,
    Var,
)
from .errors import RuntimeErrorML  # noqa: F401  (you will need it)


@dataclass
class FunctionValue:
    param: str
    body: Node
    defining_env: dict | None


def evaluate(node: Node, env: dict, scope: str):
    """Evaluate an AST node."""

    if scope not in ("static", "dynamic"):
      raise RuntimeErrorML("invalid scoping mode")

    if env is None:
        env = {}

    # 1. Integer literal
    if isinstance(node, Num):
        return node.value

    # 2. Boolean literal
    if isinstance(node, Bool):
        return node.value

    # 3. Variable lookup
    if isinstance(node, Var):
        if node.name not in env:
            raise RuntimeErrorML(
                f"undefined variable '{node.name}'"
            )

        value = env[node.name]

        if isinstance(value, FunctionValue):
            raise RuntimeErrorML(
                f"function '{node.name}' used as a value"
            )

        return value

    # 4. Unary minus
    if isinstance(node, Neg):
        value = evaluate(node.expr, env, scope)

        if type(value) is not int:
            raise RuntimeErrorML(
                "unary minus requires an integer"
            )

        return -value

    # Variant: max(a, b)
    if isinstance(node, Max):
        left = evaluate(node.left, env, scope)
        right = evaluate(node.right, env, scope)

        if type(left) is not int or type(right) is not int:
            raise RuntimeErrorML(
                "max requires integer operands"
            )

        return max(left, right)

    # 5. Boolean NOT
    if isinstance(node, Not):
        value = evaluate(node.expr, env, scope)

        if type(value) is not bool:
            raise RuntimeErrorML(
                "not requires a boolean"
            )

        return not value

    # 6. Let expression
    if isinstance(node, Let):
        value = evaluate(node.value, env, scope)

        new_env = dict(env)
        new_env[node.name] = value

        return evaluate(node.body, new_env, scope)

    # 7. Conditional
    if isinstance(node, If):
        condition = evaluate(node.cond, env, scope)

        if type(condition) is not bool:
            raise RuntimeErrorML(
                "if condition must be boolean"
            )

        if condition:
            return evaluate(node.then_branch, env, scope)

        return evaluate(node.else_branch, env, scope)

    # 8. Binary operations
    if isinstance(node, BinOp):
        op = node.op

        left = evaluate(node.left, env, scope)

        # Short-circuit AND
        if op == "and":
            if type(left) is not bool:
                raise RuntimeErrorML(
                    "and requires boolean operands"
                )

            if not left:
                return False

            right = evaluate(node.right, env, scope)

            if type(right) is not bool:
                raise RuntimeErrorML(
                    "and requires boolean operands"
                )

            return right

        # Short-circuit OR
        if op == "or":
            if type(left) is not bool:
                raise RuntimeErrorML(
                    "or requires boolean operands"
                )

            if left:
                return True

            right = evaluate(node.right, env, scope)

            if type(right) is not bool:
                raise RuntimeErrorML(
                    "or requires boolean operands"
                )

            return right

        # Boolean XOR
        if op == "xor":
            right = evaluate(node.right, env, scope)

            if type(left) is not bool or type(right) is not bool:
                raise RuntimeErrorML(
                    "xor requires boolean operands"
                )

            return left != right

        right = evaluate(node.right, env, scope)

        # Integer arithmetic
        if op in ("+", "-", "*", "/", "%", "^", "<", "<=", "!="):
            if type(left) is not int or type(right) is not int:
                raise RuntimeErrorML(
                    f"operator '{op}' requires integer operands"
                )

            if op == "+":
                return left + right

            if op == "-":
                return left - right

            if op == "*":
                return left * right

            if op == "/":
                if right == 0:
                    raise RuntimeErrorML("division by zero")

                result = abs(left) // abs(right)

                if (left < 0) != (right < 0):
                    result = -result

                return result

            if op == "%":
                if right == 0:
                    raise RuntimeErrorML("division by zero")

                quotient = abs(left) // abs(right)
                if (left < 0) != (right < 0):
                    quotient = -quotient

                return left - quotient * right

            if op == "^":
                if right < 0:
                    raise RuntimeErrorML("negative exponent")

                return left ** right

            if op == "<":
                return left < right

            if op == "<=":
                return left <= right

            if op == "!=":
                return left != right

        # Equality
        if op == "==":
            if type(left) is not type(right):
                raise RuntimeErrorML(
                    "equality requires operands of the same type"
                )

            return left == right

        raise RuntimeErrorML(f"unknown operator '{op}'")

    # 9. Function definition
    if isinstance(node, FunDef):
        # Capture the defining environment for static scoping.
        if scope == "static":
            defining_env = dict(env)
        else:
            defining_env = None

        function = FunctionValue(
            node.param,
            node.body,
            defining_env
        )

        new_env = dict(env)
        new_env[node.name] = function

        return evaluate(node.rest, new_env, scope)

    # 10. Function application
    if isinstance(node, Call):
        if node.name not in env:
            raise RuntimeErrorML(
                f"undefined function '{node.name}'"
            )

        function = env[node.name]

        if not isinstance(function, FunctionValue):
            raise RuntimeErrorML(
                f"'{node.name}' is not a function"
            )

        argument = evaluate(node.arg, env, scope)

        if type(argument) is not int:
            raise RuntimeErrorML(
                "function argument must be an integer"
            )

        if scope == "static":
          call_env = dict(function.defining_env or {})
        else:
          call_env = dict(env)

        call_env[function.param] = argument

        return evaluate(function.body, call_env, scope)

    raise RuntimeErrorML(
        f"unsupported expression: {type(node).__name__}"
    )



def format_value(value) -> str:
    """Print values as required: 7, true or false."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)
