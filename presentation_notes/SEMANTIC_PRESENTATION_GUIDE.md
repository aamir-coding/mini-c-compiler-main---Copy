# Semantic Analysis — Presentation Guide
## Mini-C Compiler — Stage 3

---

## 📋 EXECUTIVE SUMMARY
**What the Semantic Analyzer Does:**
- Traverses the AST produced by the parser
- Builds and manages a scoped symbol table
- Performs type checking and basic type inference/promotion
- Detects semantic errors (undeclared variables, redeclarations, type mismatches, array misuse)
- Annotates AST nodes with type information for IR generation

---

## 🏗️ ARCHITECTURE & DESIGN

### Responsibilities
- Symbol table with scope stack (enter/exit scope)
- Declarations: record name, type, kind (variable/array), size, scope, line
- Lookups: resolve identifiers to symbols following lexical scoping
- Type checking: expressions, assignments, array indexes
- Error collection: non-fatal reporting, continue analysis

### Symbol Table Overview
- Implemented as list-of-dicts (stack of scopes)
- `declare(symbol)` inserts into current scope; returns False on duplicate
- `lookup(name)` searches from innermost scope outward
- `get_all()` returns flat list for reporting

### Type Rules (current implementation)
- Base types: `int`, `float`, `string`
- Assignment:
  - `int = int` ✓
  - `float = int` ✓ (implicit promotion)
  - `int = float` ✗ (narrowing not allowed)
  - `string` treated specially (print args allowed)
- Array elements are `int` only (arrays declared as `int` in grammar)
- Array index must be `int`

---

## 🔧 CODE WALKTHROUGH (key methods in `semantic.py`)

1. `_visit_Program(self, node)`
   - Visit each statement in top-level program

2. `_visit_VarDecl(self, node)`
   - Visit initializer (if any) to get its type
   - Check type compatibility with declared type
   - Create `Symbol` and attempt `declare()`
   - Report redeclaration errors in same scope

3. `_visit_ArrayDecl(self, node)`
   - Create an `array`-kind `Symbol` (type `int`) and declare

4. `_visit_Assign(self, node)`
   - Lookup symbol; error if undeclared
   - If indexed assignment, ensure symbol is an array and index is `int`
   - Check RHS expression type against symbol's type (allow int→float)

5. `_visit_If/While/For(self, node)`
   - Visit condition expression
   - `enter_scope()` before visiting body and `exit_scope()` after
   - For `For`, analyze loop init/update inside new scope

6. Expression visitors (`_visit_BinOp`, `_visit_UnaryOp`, `_visit_Var`, `_visit_*Lit`)
   - Return type strings and annotate nodes with `_type`
   - Binary op: if either operand is `float`, result is `float`

---

## 💬 PRESENTATION TALKING POINTS

- "Semantic analysis enforces language rules beyond syntax: scoping, types, and declarations."
- "We use a stack-based symbol table to model nested scopes: entering `{` pushes a scope, exiting pops it."
- "Type checking is conservative: int→float promotion allowed; float→int disallowed to avoid data loss."
- "Errors are collected and reported without aborting analysis—this provides better feedback during development."
- "AST nodes are annotated with `_type` to guide IR generation and optimizations."

---

## 🧪 TESTING & VALIDATION

Create tests that run through the full front-end pipeline: `lexer -> parser -> semantic` and assert expected errors and symbol table state.

Key test scenarios:
1. Correct declarations and assignments
2. Redeclaration in same scope
3. Undeclared variable usage
4. Type mismatch (assign float to int)
5. int→float allowed promotion
6. Array declared and indexed correctly
7. Array index type error (non-int)
8. Using array as non-array and vice versa
9. Scoping: inner scope declarations shadow outer ones

---

## ⚠️ EDGE CASES & POTENTIAL ISSUES

- Arrays are always `int`-typed; no float arrays currently supported.
- String type handling is minimal (only used for `print`); no concatenation or string ops.
- No implicit conversions except `int -> float` in assignments.
- No compile-time checks for out-of-bounds array indices (runtime or static analysis could be added).
- No support for function declarations/parameters (future extension).
- Some errors in parser may lead to malformed ASTs; semantic analyzer assumes reasonably well-formed AST.

---

## 🎯 VIVA Q&A - ANTICIPATED QUESTIONS

Q: How does scoping work? — "We push a new dict on `enter_scope()` and pop it on `exit_scope()`. Lookups search from inner to outer scopes."

Q: Why allow `int -> float` but not `float -> int`? — "Promotion avoids precision loss; narrowing would silently truncate values, so we disallow it by design."

Q: How are redeclarations handled? — "`declare()` checks current scope and returns False if the name exists; analyzer reports an error."

Q: How are array indexes validated? — "We visit the index expression and ensure its type is `int`."

Q: Can semantic analysis be incremental? — "Yes; with careful tracking of changed scopes and symbols, but current implementation is whole-program single pass."

---

## 📝 DEMONSTRATION SNIPPET

```python
from lexer import tokenize
from parser import Parser
from semantic import SemanticAnalyzer

source = """
int x = 5;
float y = 2;
x = y;  # type mismatch
"""

tokens, _ = tokenize(source)
parser = Parser(tokens)
ast = parser.parse()

analyzer = SemanticAnalyzer()
analyzer.analyze(ast)
print('Errors:', analyzer.errors)
print('Symbols:', analyzer.sym_table.get_all())
```

---

- Input to semantic.py (from compiler.py):
  - The AST root (a `Program` node produced by `Parser`).
  - (Implicit) the analyzer constructs its own `SymbolTable` internally.

- What semantic.py does with that input:
  - Traverses/visits the AST, enforcing scoping and type rules.
  - Declares symbols into a scoped `SymbolTable`.
  - Annotates AST nodes (e.g., sets `node._type` on expressions).

- Output from semantic.py (back to compiler.py):
  - `analyzer.errors` — list[str] of semantic error messages.
  - `analyzer.sym_table` — the `SymbolTable` instance; callers typically use `analyzer.sym_table.get_all()` to get the flattened list of `Symbol` objects for reporting.
  - (In-place) the AST now carries type annotations on nodes.

- Example call in compiler.py:
  - `analyzer = SemanticAnalyzer(); analyzer.analyze(ast)`
  - Afterwards compiler.py reads `analyzer.errors` and `analyzer.sym_table.get_all()` and uses the annotated `ast` for IR generation.