# MiniLang: MCS2301 Group Assignment

MCS2301 Principles of Programming Languages: design and implementation of MiniLang, a small expression language with a hand-written recursive-descent parser, a type checker based on an attribute grammar, and an interpreter with static and dynamic scoping.

## Group members

| Name | Index number |
|---|---|
| Kavindu Prabodya | 25440395 |
| Nevanjith De Silva | 25440753 |

- **Repository:** https://github.com/kavindu-specs/25440395_25440753_MCS2301
- **Video (YouTube, unlisted):** https://www.youtube.com/watch?v=6NuO55e5Rc4&feature=youtu.be

## Variant

| | Value | Meaning |
|---|---|---|
| d1 | 5 | Last digit of the smaller index number (25440395) |
| d2 | 3 | Last digit of the larger index number (25440753) |
| Rule 1 | d1 = 5 is odd | `^` is **left-associative**: `2 ^ 3 ^ 2` = 64 |
| Construct A | d1 = 5 | **Unary minus** `-e`: binds tighter than `* /`, looser than `^`, so `-2 ^ 2` = -4; int → int |
| Construct B | d2 = 3 | **Exclusive or** `e1 xor e2`: between `or` and `and`, left-associative; bool × bool → bool |

## Requirements

Python 3.10 or later, standard library only. No build step is needed.

On systems where `python` is Python 2 or is not installed, use `python3` in every command below.

## Command-line interface

```
python minilang.py ast FILE                   # print the AST as one S-expression
python minilang.py check FILE                 # print OK, or the type error
python minilang.py run FILE --scope=static    # evaluate with static scoping
python minilang.py run FILE --scope=dynamic   # evaluate with dynamic scoping
```

Errors are printed as one line starting with `PARSE ERROR at <line>:<col>:`, `TYPE ERROR:` or `RUNTIME ERROR:`.

## Running the tests

Run every test and regenerate `results.txt` (from the repository root):

```
python run_tests.py
```

The runner reads the `# expect` lines at the top of each `.ml` file, runs each command listed there, prints PASS or FAIL, and writes every command and its actual output to `results.txt`.

To run a single test, use the commands listed for it below.

### Public tests (`tests/public/`)

| Test | Commands |
|---|---|
| `01_arithmetic.ml` | `ast`, `check`, `run --scope=static`, `run --scope=dynamic` |
| `02_let_if.ml` | `ast`, `check`, `run --scope=static`, `run --scope=dynamic` |
| `03_scoping.ml` | `ast`, `check`, `run --scope=static`, `run --scope=dynamic` |
| `04_type_error.ml` | `ast`, `check` |
| `05_parse_error.ml` | `ast` |

### Our tests (`tests/`)

| Test | Purpose | Commands |
|---|---|---|
| `06_type_error_xor.ml` | Type error: `xor` with an int operand | `ast`, `check` |
| `07_type_error_bool_arg.ml` | Type error: bool argument to a function | `ast`, `check` |
| `08_scoping_redefined_function.ml` | Static vs dynamic scoping: a called function is redefined (6 vs 50) | `ast`, `check`, `run --scope=static`, `run --scope=dynamic` |
| `09_scoping_dynamic_recursion.ml` | Static vs dynamic scoping: recursion only under dynamic scoping (4 vs 10) | `ast`, `check`, `run --scope=static`, `run --scope=dynamic` |
| `10_runtime_division_by_zero.ml` | Run-time error: division by zero | `ast`, `check`, `run --scope=static`, `run --scope=dynamic` |
| `11_variant_neg_xor.ml` | Both variant constructs: unary minus and `xor` | `ast`, `check`, `run --scope=static`, `run --scope=dynamic` |
| `12_parse_error_comparison_chain.ml` | Parse error: comparisons are non-associative (`1 < 2 < 3`) | `ast` |
| `13_parse_error_xor_missing_operand.ml` | Parse error: `xor` with no right operand | `ast` |
| `14_sentence_power.ml` | Test sentence 1: left-associative `^` | `ast`, `check`, `run --scope=static`, `run --scope=dynamic` |
| `15_sentence_unary_minus.ml` | Test sentence 2: unary minus | `ast`, `check`, `run --scope=static`, `run --scope=dynamic` |
| `16_sentence_xor.ml` | Test sentence 3: `xor` | `ast`, `check`, `run --scope=static`, `run --scope=dynamic` |

Example, for one test:

```
python minilang.py ast tests/08_scoping_redefined_function.ml
python minilang.py check tests/08_scoping_redefined_function.ml
python minilang.py run tests/08_scoping_redefined_function.ml --scope=static
python minilang.py run tests/08_scoping_redefined_function.ml --scope=dynamic
```

## Repository layout

| Path | Contents |
|---|---|
| `minilang.py` | Entry point (`ast`, `check`, `run`) |
| `minilang_kit/lexer.py` | Lexer: tokens with line and column positions |
| `minilang_kit/parser.py` | Recursive-descent parser, one method per grammar level |
| `minilang_kit/ast_nodes.py` | AST node classes and S-expression output |
| `minilang_kit/typechecker.py` | Type checker (attribute grammar) |
| `minilang_kit/interpreter.py` | Interpreter, static and dynamic scoping |
| `minilang_kit/errors.py` | Parse, type and run-time error messages |
| `variant.txt` | d1 and d2 |
| `grammar.ebnf` | Grammar (Task 1) |
| `parse_tree.txt` | Parse trees of the three test sentences (Task 1) |
| `docs/` | Attribute grammar (Appendix A) and operational semantics (Appendix B) drafts |
| `tests/` | Test programs with expected output in `# expect` comments |
| `run_tests.py` | Test runner (from the starter kit) |
| `results.txt` | Actual output of every test, generated by `run_tests.py` |
