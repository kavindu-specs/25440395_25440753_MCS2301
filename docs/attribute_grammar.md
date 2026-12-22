# Appendix A: Attribute grammar for type checking

Attributes:

- `env`: **inherited**. A mapping from names to types, passed from a node down to its children. It starts empty at the root: `Program.env = {}`.
- `type`: **synthesised**. The type of an expression (`int`, `bool`, or `int → int` for functions), computed from the children and passed up.

Notation: `env[x ↦ t]` is `env` extended with `x` bound to `t`; a new binding hides any earlier binding of `x`. A rule marked **check** is a condition; if it fails, the checker reports a `TYPE ERROR`.

The productions are written over the abstract syntax, so `E1 op E2` stands for every precedence level of the grammar.

| Production | Semantic rules |
|---|---|
| Program → E | E.env = {} <br> Program.type = E.type |
| E → num | E.type = int |
| E → true \| false | E.type = bool |
| E → id | **check** id ∈ E.env and E.env(id) ≠ int → int <br> E.type = E.env(id) |
| E → E1 op E2 <br> op ∈ { + - * / ^ } | E1.env = E.env ; E2.env = E.env <br> **check** E1.type = int and E2.type = int <br> E.type = int |
| E → E1 op E2 <br> op ∈ { < == } | E1.env = E.env ; E2.env = E.env <br> **check** E1.type = int and E2.type = int <br> E.type = bool |
| E → E1 op E2 <br> op ∈ { and or **xor** } | E1.env = E.env ; E2.env = E.env <br> **check** E1.type = bool and E2.type = bool <br> E.type = bool |
| E → not E1 | E1.env = E.env <br> **check** E1.type = bool <br> E.type = bool |
| E → **- E1** (unary minus) | E1.env = E.env <br> **check** E1.type = int <br> E.type = int |
| E → if E1 then E2 else E3 | E1.env = E.env ; E2.env = E.env ; E3.env = E.env <br> **check** E1.type = bool <br> **check** E2.type = E3.type <br> E.type = E2.type |
| E → let id = E1 in E2 | E1.env = E.env <br> **check** E1.type ∈ { int, bool } <br> E2.env = E.env[id ↦ E1.type] <br> E.type = E2.type |
| E → let fun f ( x ) = E1 in E2 | E1.env = E.env[x ↦ int] (f is not added: no recursion) <br> **check** E1.type = int <br> E2.env = E.env[f ↦ int → int] <br> E.type = E2.type |
| E → f ( E1 ) | E1.env = E.env <br> **check** E.env(f) = int → int <br> **check** E1.type = int <br> E.type = int |
| E → ( E1 ) | E1.env = E.env <br> E.type = E1.type |

Every rule above is one `case` in `type_of` in `minilang_kit/typechecker.py`: the `env` argument is the inherited attribute, and the returned string is the synthesised attribute.
