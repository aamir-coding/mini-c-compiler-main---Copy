# Intermediate Representation (IR) — Presentation Guide
## Mini-C Compiler — Stage 4 (TAC / Quadruples)

---

## 📋 EXECUTIVE SUMMARY
**What the IR Generator Does:**
- Traverses the typed AST and emits Three-Address Code (TAC) as quadruples
- Produces a linear list of quads representing computations and control flow
- Uses temporary variables (`t0`, `t1`, ...) for intermediate values
- Emits control-flow via conditional and unconditional jumps using instruction indices and backpatching

---

## 🏗️ DESIGN & REPRESENTATION

### Quadruple Format
Each quadruple is `(op, arg1, arg2, result)` where fields have meaning depending on `op`.
Examples in this compiler:
- `('=', src, None, dest)`        — `dest = src`
- `('alloc_array', type, size, name)` — allocate array
- `('[]=', value, idx, name)`     — `name[idx] = value`
- `('[]', name, idx, temp)`       — `temp = name[idx]`
- `('if_false', cond, None, target)` — if cond == 0 goto target
- `('goto', None, None, target)`  — unconditional jump
- `('param', value, None, None)`  — push parameter
- `('call', 'printf', argc, None)` — call printf with argc args
- `('neg', operand, None, temp)`  — unary negation
- `( '+', l, r, temp)`            — binary op (op string used directly)

### Temps and Places
- Literals are represented as stringified values (`'42'`, `'3.14'`, or `"hello"`)
- Variable references use their name directly
- Intermediate results stored in temps `t0`, `t1`, ... produced by `new_temp()`

### Control Flow & Backpatching
- Emit a conditional quad with `result=None` and remember its index
- After generating the branch bodies, `backpatch(index, target)` fills the jump target with an instruction index
- This enables single-pass code generation for structured control flow

---

## 🔧 CODE WALKTHROUGH (`ir_gen.py` highlights)

1. `new_temp()` — returns `t{n}` and increments `temp_count`.
2. `emit(op, arg1, arg2, result)` — appends a `Quad` and returns its index.
3. `backpatch(idx, target)` — writes `target` into `quads[idx].result`.
4. Statement visitors
   - `VarDecl`: emit `=('init', ..., name)` effectively `name = init`
   - `ArrayDecl`: emit `('alloc_array', type, size, name)`
   - `Assign`: either `('=', val, None, name)` or `('[]=', val, idx, name)`
   - `If/While/For`: emit conditional `if_false` + backpatching + `goto` as needed
5. Expression lowering
   - `_expr_BinOp`: evaluate operands, create temp, emit `(op, l, r, t)`
   - `_expr_Var`: load array elements into temp using `('[]', name, idx, t)`
   - `_expr_StringLit`: returns quoted string literal

---

## 💬 TALKING POINTS FOR PRESENTATION

- "We lower the AST to a simple, target-independent IR (TAC) which makes optimizations and codegen easier."
- "Quadruples are easy to inspect and reason about during the viva — they show exact operations."
- "Backpatching simplifies control-flow generation for structured constructs (if/while/for)."
- "Temps isolate expression evaluation order and make register allocation straightforward later."
- "IR is intentionally simple: no SSA form, no complex optimizations — suitable for teaching and extension."

---

## 🧪 TESTS & EXAMPLES

Example source:
```c
int x = 5;
int y = 2;
int z;
z = x + y * 3;
if (z > 10) { print("big"); } else { print("small"); }
```
Possible quads (illustrative):
```
(=, 5, None, x)
(=, 2, None, y)
(t0 = y * 3) -> ('*', 'y', '3', t0)
(t1 = x + t0) -> ('+', 'x', t0, t1)
(=, t1, None, z)
(if_false, z > 10, None, else_index)
... then body quads ...
(goto, None, None, end_index)
... else body quads ...
```

---

## ⚠️ EDGE CASES & LIMITATIONS

- No labels: jump targets are instruction indices; moving instructions requires reindexing.
- No short-circuit boolean operators (`&&`, `||`) are implemented — comparisons evaluate fully.
- No type-tagging in the IR; relies on semantic phase for correctness.
- Print is a simple external call to `printf`; no varargs encoding beyond `param`/`call` sequence.
- Arrays are treated as base memory with `alloc_array`, `[]` and `[]=` operations but no bounds checking.
- No function definitions or returns — IR currently supports only top-level code and `printf`.

---

## 🎯 VIVA Q&A - ANTICIPATED QUESTIONS

Q: How are conditional jumps represented? — "`if_false` with `cond` and a target index; `backpatch` fills targets after body emission."

Q: Why use instruction indices over labels? — "Indices simplify backpatching and are easy to serialize; labels could be introduced later as a layer on top."

Q: How to extend for optimizations? — "Introduce dead code elimination, constant folding on quads, and then apply register allocation or SSA conversion."

Q: How would you add short-circuit evaluation? — "Generate conditional jumps inside logical operator lowering, using temps and backpatching to skip evaluation when possible."

Q: How do you map quads to assembly? — "A backend would map temps to registers or stack slots; `goto` and `if_false` translate to branches/labels and conditional tests."

---

## 📝 DEMONSTRATION SNIPPET

Run the `test_ir_suite.py` script to see quads for sample programs:

```bash
# Windows PowerShell
$env:PYTHONIOENCODING='utf-8'
python test_ir_suite.py
```

---

- From compiler.py → ir_gen.py  
  - Input: the AST root (`ast`, a `Program` node) produced by `Parser` (and typically annotated by `SemanticAnalyzer`).  
  - How it's invoked: `ir = IRGenerator(); ir.generate(ast)`

- From ir_gen.py → compiler.py  
  - Outputs:  
    - `ir.quads` — list of `Quad` objects (three-address code / TAC quadruples)  
    - `ir.errors` — list of semantic/IR-generation error messages (if any)  
  - compiler.py consumes `ir.quads` for printing/writing and passes them to `build_html_report(...)`.  

Notes: the IR generator assumes semantic analysis has run (types on AST); compiler.py stops before IR if lexical/parser/semantic errors exist.