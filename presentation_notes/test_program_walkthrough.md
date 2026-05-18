# End-to-end Walkthrough: `test_program.mc`

This document traces `test_program.mc` through the full compiler pipeline implemented in this repository: `compiler.py` → (1) `lexer.py` → (2) `parser.py` → (3) `semantic.py` → (4) `ir_gen.py`. For each source line we show:

- Lexer tokens produced (types and values)
- Parser rule(s) and function calls that handle the line
- AST node(s) created
- Semantic actions (symbol table updates, type checking)
- IR quads emitted (three-address code) and the IR generator functions used

Files referenced (call points):
- `compiler.py` — `compile_source()`, `main()`, `format_ast()`
- `lexer.py` — `tokenize()` (returns `List[Token]`, `errors`)
- `parser.py` — `Parser.__init__`, `parse()`, `parse_stmt()`, `parse_*` helpers
- `semantic.py` — `SemanticAnalyzer.analyze()`, `_visit_*` methods, `SymbolTable` methods
- `ir_gen.py` — `IRGenerator.generate()`, `_visit_*` methods, `emit()`, `new_temp()`, `backpatch()`

---

Source file: `test_program.mc`

1: int a;
2: int b = 10;
3: float pi = 3.14;
4: int scores[5];
5:
6: a = b + 3;
7: scores[0] = 100;
8: scores[1] = 85;
9:
10: if (a > 10) {
11:     int temp;
12:     temp = a * b;
13:     print(temp);
14: } else {
15:     print(a);
16: }
17:
18: int i = 0;
19: while (i < 5) {
20:     scores[i] = i * 10;
21:     i = i + 1;
22: }
23:
24: for (int j = 0; j < 3; j = j + 1) {
25:     print(scores[j]);
26: }
27:
28: print("Compilation Complete");

---

Stage 0 — Entry in `compiler.py`

- Entry point: `compiler.py:main()` reads `test_program.mc` into a `source` string, then calls:

  tokens, ast, symbols, quads, errors = compile_source(source, filename, stage)

- `compile_source()` will run stages (lexer → parser → semantic → ir) unless interrupted by errors or `--stage` option.

---

Stage 1 — Lexical Analysis (`lexer.py`)

Core function called: `tokenize(source)`
Returns: `tokens: List[Token]`, `errors: List[str]`

Token format: `Token(type, value, line)`

Per-line tokenization (primary tokens shown):

1. `int a;`
   - Tokens: `INT('int')`, `IDENT('a')`, `SEMICOLON(';')`
   - Function: `tokenize()` matches `INT` (keyword via `KEYWORDS`), `IDENT`, `;`.

2. `int b = 10;`
   - Tokens: `INT`, `IDENT('b')`, `ASSIGN('=')`, `INT_LIT('10')`, `SEMICOLON`

3. `float pi = 3.14;`
   - Tokens: `FLOAT`, `IDENT('pi')`, `ASSIGN`, `FLOAT_LIT('3.14')`, `SEMICOLON`

4. `int scores[5];`
   - Tokens: `INT`, `IDENT('scores')`, `LBRACKET('[')`, `INT_LIT('5')`, `RBRACKET(']')`, `SEMICOLON`

6. `a = b + 3;`
   - Tokens: `IDENT('a')`, `ASSIGN`, `IDENT('b')`, `PLUS`, `INT_LIT('3')`, `SEMICOLON`

7. `scores[0] = 100;`
   - Tokens: `IDENT('scores')`, `LBRACKET`, `INT_LIT('0')`, `RBRACKET`, `ASSIGN`, `INT_LIT('100')`, `SEMICOLON`

8. `scores[1] = 85;`
   - Similar to line 7 with `1` and `85`.

10-16: `if` / `else` block
- `IF('if')`, `LPAREN`, `IDENT('a')`, `GT('>')`, `INT_LIT('10')`, `RPAREN`, `LBRACE` ... `RBRACE`, `ELSE`, `LBRACE` ... `RBRACE`
- `print(temp);` tokenizes as `PRINT`, `LPAREN`, `IDENT('temp')`, `RPAREN`, `SEMICOLON`

18. `int i = 0;` → `INT`, `IDENT('i')`, `ASSIGN`, `INT_LIT('0')`, `SEMICOLON`

19-22: `while (i < 5) { ... }` tokens include `WHILE`, `LPAREN`, `IDENT('i')`, `LT`, `INT_LIT('5')`, `RPAREN`, `LBRACE` ... `RBRACE`

24-26: `for (int j = 0; j < 3; j = j + 1) { print(scores[j]); }` tokenized accordingly (`FOR`, parens, declarations, semicolons, etc.)

28: `print("Compilation Complete");` → `PRINT`, `LPAREN`, `STRING_LIT('"Compilation Complete"')`, `RPAREN`, `SEMICOLON`

Notes:
- `tokenize()` increments `line` on `SKIP` tokens and ignores `COMMENT` tokens.
- If any `MISMATCH` tokens appear they are collected as lexical errors and compilation halts unless `--stage lexer` is used.

---

Stage 2 — Syntax Analysis / Parsing (`parser.py`)

Core entry: `parser = Parser(tokens)` then `ast = parser.parse()`
Key Parser methods invoked (top-level flow):
- `Parser.parse()` — loop until `EOF`, repeatedly calls `parse_stmt()`
- `parse_stmt()` — dispatches by the current token type and calls specific `parse_*` methods:
  - `parse_var_decl_rest()` — handles `int b = 10;` and `int a;`
  - `parse_array_decl_rest()` — handles `int scores[5];`
  - `parse_assign_stmt()` — handles `a = b + 3;` and `scores[0] = 100;`
  - `parse_if()`, `parse_while()`, `parse_for()` — structured control flow
  - `parse_print()` — `print(...)`
  - `parse_block()` — `'{ ... }'`
- Expression parsing call chain: `parse_expr()` → `parse_comparison()` → `parse_addition()` → `parse_term()` → `parse_unary()` → `parse_primary()`

AST nodes created (high-level):
- Line 1: `VarDecl('int', 'a', init=None)`
- Line 2: `VarDecl('int', 'b', init=IntLit(10))`
- Line 3: `VarDecl('float', 'pi', init=FloatLit(3.14))`
- Line 4: `ArrayDecl('int', 'scores', size=5)`
- Line 6: `Assign(name='a', expr=BinOp('+', Var('b'), IntLit(3)), index=None)`
- Line 7: `Assign(name='scores', index=IntLit(0), expr=IntLit(100))`
- Line 8: `Assign(name='scores', index=IntLit(1), expr=IntLit(85))`
- Lines 10-16: `If(cond=BinOp('>', Var('a'), IntLit(10)), then_body=Block(...), else_body=Block(...))`
  - then_body contains `VarDecl('int','temp',None)`, `Assign('temp', BinOp('*', Var('a'), Var('b')) )`, `Print([Var('temp')])`
  - else_body contains `Print([Var('a')])`
- Line 18: `VarDecl('int', 'i', init=IntLit(0))`
- Lines 19-22: `While(cond=BinOp('<', Var('i'), IntLit(5)), body=Block(...))` with body containing `Assign(scores, index=Var('i'), expr=BinOp('*', Var('i'), IntLit(10)))` and `Assign('i', BinOp('+', Var('i'), IntLit(1)))`
- Lines 24-26: `For(init=VarDecl('int','j', IntLit(0)), cond=BinOp('<', Var('j'), IntLit(3)), update=Assign('j', BinOp('+', Var('j'), IntLit(1))), body=Block([Print([Var('scores', index=Var('j'))])]))`
- Line 28: `Print([StringLit('Compilation Complete')])`

Parser error handling:
- `parse()` catches `ParseError` exceptions, records messages in `parser.errors`, and performs panic-mode recovery (skip to next `;` or `}`), then continues parsing.

---

Stage 3 — Semantic Analysis (`semantic.py`)

Core entry: `analyzer = SemanticAnalyzer(); analyzer.analyze(ast)`
Key methods invoked and effects:
- `SemanticAnalyzer._visit_Program` visits nodes in program order.
- `VarDecl` handling: `_visit_VarDecl(node)`
  - Evaluates initializer if present (`_visit_IntLit`, `_visit_FloatLit`), determines `init_type`.
  - Checks compatibility (allows `int -> float` promotion; disallows `float -> int`).
  - Creates `Symbol(name, type_, kind='variable', scope, line)` and calls `SymbolTable.declare()`.
- `ArrayDecl` handling: `_visit_ArrayDecl` declares symbol of `kind='array'` with `type_='int'` and `size`.
- `Assign` handling: `_visit_Assign`
  - Resolves `symbol = sym_table.lookup(name)`; reports undeclared identifier if not found.
  - If assignment targets an array element (`index != None`), ensure `sym.kind == 'array'` and index type is `int`.
  - Verify RHS expression type compatibility (allow `int` to `float` where appropriate).
- Scopes:
  - `_visit_If`, `_visit_While`, `_visit_For` call `sym_table.enter_scope()` before visiting body and `exit_scope()` after, so `VarDecl` inside blocks are local.
- Expression visitors (`_visit_BinOp`, `_visit_UnaryOp`, `_visit_Var`, `_visit_*Lit`) annotate AST nodes with `_type` and return type string.

Symbol table state after semantic analysis (flat `sym_table.get_all()`):
- `a` — variable, type `int`, scope `global`
- `b` — variable, type `int`, scope `global`
- `pi` — variable, type `float`, scope `global`
- `scores` — array, type `int`, size `5`, scope `global`
- `temp` — variable, type `int`, scope `local` (inside `if` then-body)
- `i` — variable, type `int`, scope `global` (declared at top-level)
- `j` — variable, type `int`, scope `local` inside for-loop (declared in `for` init)

Semantic errors expected: none for this program (assuming no other hidden issues).

Functions used (examples):
- `SemanticAnalyzer.analyze()` calls `_visit_Program()` → visitor dispatch `_visit_*` methods
- `SymbolTable.declare()` used during `_visit_VarDecl` and `_visit_ArrayDecl`
- `SymbolTable.lookup()` used in `_visit_Assign` and `_visit_Var`

---

Stage 4 — IR Generation (`ir_gen.py`)

Core entry: `ir = IRGenerator(); ir.generate(ast)`
Key utilities used:
- `IRGenerator.emit(op, arg1=None, arg2=None, result=None)` — append a `Quad` and return its index
- `IRGenerator.new_temp()` — produce `t0`, `t1`, ... for intermediate values
- `IRGenerator.backpatch(idx, target)` — write a target into a previously emitted jump quad
- `_visit_*` methods for statements and `_expr_*` methods for expressions

Quads emitted (three-address code). The numbering below is sequential as the IR generator visits statements.

0: ('=', '10', None, 'b')
- Reason: `int b = 10;` handled in `_visit_VarDecl` → evaluate `IntLit(10)` and `emit('=', '10', None, 'b')`.

1: ('=', '3.14', None, 'pi')
- Reason: `float pi = 3.14;`

2: ('alloc_array', 'int', 5, 'scores')
- Reason: `int scores[5];` emitted by `_visit_ArrayDecl`.

3: ('+', 'b', '3', 't0')
4: ('=', 't0', None, 'a')
- Reason: `a = b + 3;` — `_expr_BinOp` creates `t0` for `b+3` then assignment stores `t0` into `a`.

5: ('[]=', '100', '0', 'scores')
- Reason: `scores[0] = 100;`

6: ('[]=', '85', '1', 'scores')
- Reason: `scores[1] = 85;`

// If-Else block (cond + then + else + backpatching)
7: ('>', 'a', '10', 't1')
8: ('if_false', 't1', None, None)   <-- `jf_idx` (to be backpatched)

// then-body
9: ('*', 'a', 'b', 't2')
10: ('=', 't2', None, 'temp')
11: ('param', 'temp', None, None)
12: ('call', 'printf', 1, None)
13: ('goto', None, None, None)      <-- `jmp_idx` (to be backpatched)

// backpatch `if_false` (idx 8) to point to else start (index 14)

// else-body
14: ('param', 'a', None, None)
15: ('call', 'printf', 1, None)

// backpatch `goto` (idx 13) to point to end (index 16)

16: ('=', '0', None, 'i')
- Reason: `int i = 0;`

// while loop
17: ('<', 'i', '5', 't3')
18: ('if_false', 't3', None, None)  <-- backpatch to loop end
19: ('*', 'i', '10', 't4')
20: ('[]=', 't4', 'i', 'scores')    # scores[i] = i*10;
21: ('+', 'i', '1', 't5')
22: ('=', 't5', None, 'i')
23: ('goto', None, None, 17)
// backpatch if_false at idx 18 to point to 24

// for loop
24: ('=', '0', None, 'j')           # init: int j = 0;
25: ('<', 'j', '3', 't6')
26: ('if_false', 't6', None, None)  # backpatch to after loop body
27: ('[]', 'scores', 'j', 't7')     # load scores[j] into temp t7 for print
28: ('param', 't7', None, None)
29: ('call', 'printf', 1, None)
30: ('+', 'j', '1', 't8')
31: ('=', 't8', None, 'j')
32: ('goto', None, None, 25)
// backpatch if_false at idx 26 to point to 33

33: ('param', '"Compilation Complete"', None, None)
34: ('call', 'printf', 1, None)

Notes on IR generation:
- Conditional structures follow pattern: evaluate condition → emit `if_false` with empty target → emit then-body → possibly emit `goto` to skip else → backpatch `if_false` to else start → emit else-body → backpatch `goto` to end.
- Loops use `loop_start = current_index` and unconditional `goto` back to `loop_start`.
- Array element access uses `('[]', arrayName, index, temp)` for loads and `('[]=', value, index, arrayName)` for stores.

---

Outputs produced by `compiler.py` after successful run:

- `test_program_output.txt` — textual output including tokens, AST (via `format_ast()`), symbol table (via `format_symbol_table()`), and TAC listing (via `format_quads()`).
- `test_program_report.html` — interactive HTML report from `build_html_report(source, tokens, symbols, quads, errors, filename)`.

Where these are produced in code:
- `compiler.py` writes them after `compile_source()` returns: the variables `txt_out` and `html_out` are created from input filename base.

---

Viva-style Q&A (select highlights)

Q: Which exact functions transform source into tokens and tokens into AST?
A: `lexer.tokenize(source)` → `Parser(tokens).parse()`

Q: Where are types computed and where are they stored?
A: `SemanticAnalyzer._visit_*` methods compute and return type strings; AST nodes get an annotation `node._type` when visited (e.g., in `_visit_BinOp`, `_visit_Var`).

Q: How does IR handle control flow targets?
A: `IRGenerator.emit()` appends `Quad` entries; `emit` returns an index. `backpatch(index, target)` writes the `target` (instruction index) into earlier emitted `if_false` or `goto` quads.

Q: How are temps named and created?
A: `IRGenerator.new_temp()` returns `t{n}` and increments `temp_count`.

Q: How are arrays represented in IR?
A: Allocation emits `('alloc_array', type, size, name)`. Loads emit `('[]', name, index, temp)`. Stores emit `('[]=', value, index, name)`.

---

Implementation notes and potential improvements you could discuss in viva:

- Currently there is no bounds checking for arrays; that could be added either as static checks or runtime checks emitting additional conditional jumps.
- The IR uses instruction indices rather than named labels; a label abstraction or a linear pass to map indices → labels would make reading the IR easier when lowering to assembly.
- Short-circuit boolean operators (`&&`, `||`) and logical operators are not present; they require control-flow aware lowering.
- Support for float array types, function definitions, and return values are natural next steps.

---

File created: `test_program_walkthrough.md` (this document). You can open it in the workspace to inspect or include it in your presentation.
