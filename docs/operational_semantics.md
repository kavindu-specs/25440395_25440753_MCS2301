# Appendix B: Big-step operational semantics

## Notation

- `ρ` is an **environment**: a finite map from names to values. `ρ(x)` looks up `x`; `ρ[x ↦ v]` is `ρ` with `x` bound to `v`, hiding any earlier binding of `x`. A program is evaluated in the empty environment `∅`.
- `ρ ⊢ e ⇓ v` means: in environment `ρ`, expression `e` evaluates to value `v`.
- Values are integers `n`, booleans `true` / `false`, and function values (only ever stored in an environment, never the result of an expression):
  - static scoping: a **closure** `⟨x, e, ρ_def⟩` (parameter, body, and the environment where the function was defined);
  - dynamic scoping: `⟨x, e⟩` (parameter and body only).
- Each rule is written with its premises above the line and its conclusion below. Where a premise cannot be satisfied (for example a division by zero), no rule applies and the interpreter reports a `RUNTIME ERROR`.

## let

```
   ρ ⊢ e1 ⇓ v1        ρ[x ↦ v1] ⊢ e2 ⇓ v
  ─────────────────────────────────────── (E-Let)
        ρ ⊢ let x = e1 in e2 ⇓ v
```

The same rule holds under both scoping modes.

## if

```
   ρ ⊢ e1 ⇓ true        ρ ⊢ e2 ⇓ v
  ───────────────────────────────── (E-IfTrue)
    ρ ⊢ if e1 then e2 else e3 ⇓ v


   ρ ⊢ e1 ⇓ false       ρ ⊢ e3 ⇓ v
  ───────────────────────────────── (E-IfFalse)
    ρ ⊢ if e1 then e2 else e3 ⇓ v
```

Only the chosen branch is evaluated. The same rules hold under both scoping modes.

## Function definition

Static scoping stores the defining environment `ρ` in the closure; dynamic scoping does not.

```
        ρ[f ↦ ⟨x, e1, ρ⟩] ⊢ e2 ⇓ v
  ───────────────────────────────────── (E-Fun-Static)
    ρ ⊢ let fun f(x) = e1 in e2 ⇓ v


         ρ[f ↦ ⟨x, e1⟩] ⊢ e2 ⇓ v
  ───────────────────────────────────── (E-Fun-Dynamic)
    ρ ⊢ let fun f(x) = e1 in e2 ⇓ v
```

The closure holds `ρ`, not `ρ[f ↦ …]`, so under static scoping `f` is not visible in its own body: functions are not recursive.

## Function application

The argument is always evaluated in the caller's environment `ρ`. The two modes differ only in the environment used for the body.

```
   ρ(f) = ⟨x, e, ρ_def⟩     ρ ⊢ e_arg ⇓ n     ρ_def[x ↦ n] ⊢ e ⇓ v
  ───────────────────────────────────────────────────────────────── (E-App-Static)
                          ρ ⊢ f(e_arg) ⇓ v


   ρ(f) = ⟨x, e⟩     ρ ⊢ e_arg ⇓ n     ρ[x ↦ n] ⊢ e ⇓ v
  ───────────────────────────────────────────────────────── (E-App-Dynamic)
                     ρ ⊢ f(e_arg) ⇓ v
```

- **Static:** the body runs in `ρ_def`, the environment *where `f` was defined*, extended with the parameter.
- **Dynamic:** the body runs in `ρ`, the environment *at the call*, extended with the parameter. Because `ρ` can contain a later function with the same name as one the body calls, dynamic scoping can create recursion (see `tests/09_scoping_dynamic_recursion.ml`).

## Supporting rules (literals, variables, operators)

```
  ─────────── (E-Num)       ──────────────── (E-Bool)       ρ(x) = v   (v not a function)
   ρ ⊢ n ⇓ n                 ρ ⊢ true ⇓ true                ────────────────────────── (E-Var)
                             ρ ⊢ false ⇓ false                      ρ ⊢ x ⇓ v


   ρ ⊢ e1 ⇓ n1     ρ ⊢ e2 ⇓ n2     n2 ≠ 0
  ───────────────────────────────────────── (E-Div)    n = n1 / n2, rounded toward zero
             ρ ⊢ e1 / e2 ⇓ n


   ρ ⊢ e ⇓ n                       ρ ⊢ e1 ⇓ b1     ρ ⊢ e2 ⇓ b2
  ─────────────── (E-Neg)         ─────────────────────────────── (E-Xor)
   ρ ⊢ - e ⇓ −n                    ρ ⊢ e1 xor e2 ⇓ (b1 ≠ b2)
```

`+ - * ^ <` and `==` follow the same pattern as `E-Div` (`^` requires the exponent `n2 ≥ 0`). `and` and `or` short-circuit: `and` evaluates `e2` only when `e1 ⇓ true`, and `or` only when `e1 ⇓ false`.

## How the interpreter follows these rules

In `minilang_kit/interpreter.py`, `evaluate(node, env, scope)` computes `env ⊢ node ⇓ v`:

- `FunctionValue(param, body, defining_env)` is the function value; `defining_env` is `ρ_def` under static scoping and `None` under dynamic scoping (E-Fun-Static / E-Fun-Dynamic).
- For a `Call`, the body's environment is `function.defining_env` (static) or the current `env` (dynamic), extended with the parameter (E-App-Static / E-App-Dynamic).
- Every new binding copies the environment (`dict(env)`) before adding to it, so a binding never leaks out of its scope.
