# Syntax Analysis (Parser) — Presentation Guide
## Mini-C Compiler — Stage 2

---

## 📋 EXECUTIVE SUMMARY
**What the Parser Does:**
- Receives token stream from the lexer
- Constructs an **Abstract Syntax Tree (AST)** based on grammar rules
- Detects syntax errors (structural violations)
- Produces intermediate representation for semantic analysis
- Uses **Recursive Descent Parsing** algorithm

---

## 🏗️ ARCHITECTURE & DESIGN

### Why Parse?
| Benefit | Explanation |
|---------|-------------|
| **Structural Validation** | Ensures code follows language grammar |
| **Error Detection** | Catches malformed programs early |
| **AST Representation** | Abstract away syntax details; focus on meaning |
| **Preparation** | AST is input for semantic analysis & IR generation |

### Grammar Rules (BNF Notation) (Backus-Naur Form) is a formal notation used to define the syntax of programming languages, data formats, and protocols. It acts as a "rulebook" that specifies exactly how valid code or text must be structured
```
program       → stmt*
stmt          → var_decl | array_decl | assign | if_stmt | while_stmt
              | for_stmt | print_stmt | block
var_decl      → ('int'|'float') IDENT ['=' expr] ';'
array_decl    → 'int' IDENT '[' INT_LIT ']' ';'
assign        → IDENT ('[' expr ']')? '=' expr ';'
if_stmt       → 'if' '(' expr ')' block ['else' block]
while_stmt    → 'while' '(' expr ')' block
for_stmt      → 'for' '(' init expr ';' update ')' block
print_stmt    → 'print' '(' arg (',' arg)* ')' ';'
block         → '{' stmt* '}'
expr          → comparison
comparison    → addition (relop addition)?
addition      → term (('+' | '-') term)*
term          → unary (('*' | '/') unary)*
unary         → '-' unary | primary
primary       → INT_LIT | FLOAT_LIT | STRING_LIT | IDENT | '(' expr ')'
```

**This is an LL(1) Context-Free Grammar (CFG).**

**Why LL(1)?**

1. **Context-Free**: Each production has exactly one non-terminal on the left → standard CFG format

2. **LL(1) Specific**:
   - **L**: Left-to-right scanning
   - **L**: Leftmost derivation (top-down)
   - **1**: One token lookahead suffices

3. **Why LL(1) works here**:
   - Each statement alternative has **unique first token**:
     ```
     INT/FLOAT    → var_decl/array_decl
     IDENT        → assign
     IF           → if_stmt
     WHILE        → while_stmt
     FOR          → for_stmt
     PRINT        → print_stmt
     LBRACE       → block
     ```
   - **No conflicts**: Given current token, exactly one production applies
   - **Predictive**: Parser decides which rule to use before parsing

4. **Why recursive descent works perfectly**:
   - Recursive descent is the natural implementation of LL(1) grammars
   - `match()` checks first token → dispatcher `parse_stmt()` chooses correct function
   - No backtracking needed (efficient O(n))

**Why NOT LR or LALR?**
- Those are for bottom-up parsing (shift-reduce)
- This grammar is explicitly top-down
- LL(1) is simpler and sufficient

**Key advantage**: One-token lookahead makes the parser fast, predictable, and easy to debug.

**Key Points:**
- Expressions follow **operator precedence** (multiplication before addition)
- Grammar handles **left-to-right associativity** via loops
- **Blocks** support scoping (nested statements)

### Parser State Machine
```
┌─────────────────────────────────────────────┐
│  INPUT: Token Stream from Lexer             │
└────────────────────┬────────────────────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │ parse() [main entry]  │
         │ - Initialize pos=0    │
         │ - Parse statements    │
         │ - Collect errors      │
         └───────────┬───────────┘
                     │
                     ▼
    ┌────────────────────────────────┐
    │ parse_stmt() [statement level] │
    │ - Dispatch to appropriate rule │
    │ - Handle braces, keywords      │
    └────────────────┬───────────────┘
                     │
         ┌───────────┴───────────┐
         │                       │
         ▼                       ▼
   parse_expr()         parse_*_rule()
   (expressions)        (var_decl, if, etc)
         │                       │
         └───────────┬───────────┘
                     │
                     ▼
         ┌───────────────────────┐
         │ OUTPUT: AST + Errors  │
         │ - Program node root   │
         │ - Parse error list    │
         └───────────────────────┘
```

---

## 🔧 CODE WALKTHROUGH

### 1. Parser Initialization & Basic Methods
```python
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens      # Token stream from lexer
        self.pos = 0              # Current position
        self.errors = []          # Error collection (non-fatal)

    def current(self):
        """Return token at current position"""
        return self.tokens[self.pos]

    def peek(self, offset=1):
        """Look ahead N tokens without consuming"""
        idx = self.pos + offset
        return self.tokens[idx] if idx < len(self.tokens) else self.tokens[-1]

    def consume(self, type_=None):
        """Consume and return current token; validate type if provided"""
        tok = self.tokens[self.pos]
        if type_ and tok.type != type_:
            raise ParseError(f"Expected '{type_}', got '{tok.type}'")
        self.pos += 1
        return tok

    def match(self, *types):
        """Check if current token matches any type (no consumption)"""
        return self.current().type in types
```

**Key Design:**
- **Recursive Descent**: Each rule becomes a function
- **No Lookahead Parsing**: Only one token look-ahead needed
- **Error Recovery**: Panic mode (skip to safe point)

### 2. Main Parse Loop
```python
def parse(self):
    stmts = []
    while not self.match('EOF'):
        try:
            stmts.append(self.parse_stmt())
        except ParseError as e:
            self.errors.append(str(e))
            # Panic mode: skip to next statement boundary
            while not self.match('SEMICOLON', 'RBRACE', 'EOF'):
                self.pos += 1
            if self.match('SEMICOLON'):
                self.pos += 1
    return Program(stmts)  # Root AST node
```

**Error Handling Strategy:**
- Errors are **non-fatal**: Continue parsing after error
- **Panic mode**: Skip tokens until safe recovery point
- **Safe boundaries**: `;` and `}` (statement endings)

### 3. Statement Parsing (Dispatcher)
```python
def parse_stmt(self):
    tok = self.current()
    
    if self.match('INT', 'FLOAT'):
        # Variable or array declaration
        type_tok = self.consume()
        name_tok = self.consume('IDENT')
        if self.match('LBRACKET'):
            return self.parse_array_decl_rest(type_tok, name_tok)
        else:
            return self.parse_var_decl_rest(type_tok, name_tok)
    
    elif self.match('IF'):
        return self.parse_if()
    elif self.match('WHILE'):
        return self.parse_while()
    elif self.match('FOR'):
        return self.parse_for()
    elif self.match('PRINT'):
        return self.parse_print()
    elif self.match('LBRACE'):
        return self.parse_block()
    elif self.match('IDENT'):
        return self.parse_assign_stmt()
    
    else:
        raise ParseError(f"Unexpected token '{tok.value}' (line {tok.line})")
```

**Pattern:** Match first token to determine statement type

### 4. Expression Parsing (Operator Precedence)
```python
def parse_expr(self):
    return self.parse_comparison()

def parse_comparison(self):
    left = self.parse_addition()
    # Lowest precedence: comparisons
    if self.match('LT', 'GT', 'LEQ', 'GEQ', 'EQ', 'NEQ'):
        op_tok = self.consume()
        right = self.parse_addition()
        return BinOp(op_tok.value, left, right)
    return left

def parse_addition(self):
    node = self.parse_term()
    # Medium precedence: +, -
    while self.match('PLUS', 'MINUS'):
        op_tok = self.consume()
        node = BinOp(op_tok.value, node, self.parse_term())
    return node

def parse_term(self):
    node = self.parse_unary()
    # High precedence: *, /
    while self.match('STAR', 'SLASH'):
        op_tok = self.consume()
        node = BinOp(op_tok.value, node, self.parse_unary())
    return node

def parse_unary(self):
    if self.match('MINUS'):
        op_tok = self.consume()
        return UnaryOp('-', self.parse_unary())
    return self.parse_primary()

def parse_primary(self):
    # Highest precedence: literals, identifiers, parentheses
    if self.match('INT_LIT'):
        return IntLit(int(self.consume().value))
    elif self.match('FLOAT_LIT'):
        return FloatLit(float(self.consume().value))
    elif self.match('STRING_LIT'):
        return StringLit(self.consume().value[1:-1])  # Strip quotes
    elif self.match('IDENT'):
        # Handle both regular vars and array access
        tok = self.consume()
        if self.match('LBRACKET'):
            self.consume('LBRACKET')
            idx = self.parse_expr()
            self.consume('RBRACKET')
            return Var(tok.value, index=idx)
        return Var(tok.value)
    elif self.match('LPAREN'):
        self.consume('LPAREN')
        node = self.parse_expr()
        self.consume('RPAREN')
        return node
    else:
        raise ParseError(...)
```

**Precedence Order (lowest to highest):**
1. `parse_comparison()` — `<`, `>`, `<=`, `>=`, `==`, `!=`
2. `parse_addition()` — `+`, `-`
3. `parse_term()` — `*`, `/`
4. `parse_unary()` — unary `-`
5. `parse_primary()` — literals, identifiers, parentheses

---

## AST Node Structure

### Key AST Node Classes (from ast_nodes.py)
```python
Program(stmts)              # Root node
  ├─ VarDecl(type, name, init)
  ├─ ArrayDecl(type, name, size)
  ├─ Assign(name, value, index)
  ├─ If(cond, then_body, else_body)
  ├─ While(cond, body)
  ├─ For(init, cond, update, body)
  ├─ Print(args)
  ├─ Block(stmts)
  ├─ BinOp(op, left, right)
  ├─ UnaryOp(op, operand)
  ├─ Var(name, index)
  ├─ IntLit(value)
  ├─ FloatLit(value)
  └─ StringLit(value)
```

---

## 💬 PRESENTATION TALKING POINTS

### When Explaining the Parser:

1. **Opening Statement:**
   - "The parser is Stage 2. It takes the token stream from the lexer and builds an Abstract Syntax Tree (AST)."
   - "The AST represents the program's structure, ignoring superficial syntax details."

2. **Why Recursive Descent?**
   - "Recursive descent parsing is simple and intuitive: each grammar rule becomes a function."
   - "For each statement, we look at the first token and decide which rule to apply (LL(1) parsing)."
   - "No complex parser generators needed—clean Python code."

3. **Grammar and Precedence:**
   - "Our grammar specifies operator precedence and associativity."
   - "Expressions are parsed from lowest to highest precedence: comparisons → addition → multiplication → unary → primary."
   - "This ensures `2 + 3 * 4` is parsed as `2 + (3 * 4)`, not `(2 + 3) * 4`."

4. **Error Handling Strategy:**
   - "We collect errors non-fatally using panic mode recovery."
   - "When we encounter an error, we skip tokens until we find a safe boundary (`;` or `}`)."
   - "This allows us to report multiple syntax errors in one pass."

5. **AST as Intermediate Form:**
   - "The AST removes noise—no parentheses, no extra tokens."
   - "Semantic analysis and IR generation work on the AST, not raw tokens."
   - "The AST is the 'canonical form' of the program."

6. **Left-to-Right Associativity:**
   - "Expression parsing uses loops, not recursion, for left-associative operators."
   - "`a - b - c` is parsed as `(a - b) - c`, not `a - (b - c)`."
   - "This matches standard mathematical convention."

7. **One-Token Lookahead:**
   - "Parser only needs to look at the current token to make parsing decisions."
   - "No need for backtracking or complex lookahead strategies."
   - "This makes the parser fast and predictable."

---

## 🧪 TESTING & VALIDATION

### Test Case 1: Simple Variable Declaration
```c
int x = 5;
```
**Expected AST:**
```
Program
  VarDecl(int, x, IntLit(5))
```

### Test Case 2: If Statement
```c
if (x > 5) {
    y = 10;
} else {
    y = 20;
}
```
**Expected AST:**
```
Program
  If(
    BinOp(>, Var(x), IntLit(5)),
    Block([Assign(y, IntLit(10), None)]),
    Block([Assign(y, IntLit(20), None)])
  )
```

### Test Case 3: Expression with Precedence
```c
z = 2 + 3 * 4;
```
**Expected AST:**
```
Assign(z, BinOp(+, IntLit(2), BinOp(*, IntLit(3), IntLit(4))))
```
*Note: `*` is nested deeper, ensuring it's evaluated first*

### Test Case 4: Array Access
```c
arr[i] = x + 5;
```
**Expected AST:**
```
Assign(arr, BinOp(+, Var(x), IntLit(5)), Var(i))
```

### Test Case 5: Nested Blocks
```c
{
    int x = 1;
    {
        x = 2;
    }
}
```
**Expected AST:**
```
Block([
  VarDecl(int, x, IntLit(1)),
  Block([Assign(x, IntLit(2))])
])
```

### Test Case 6: For Loop
```c
for (int i = 0; i < 10; i = i + 1) {
    print(i);
}
```
**Expected AST:**
```
For(
  VarDecl(int, i, IntLit(0)),
  BinOp(<, Var(i), IntLit(10)),
  Assign(i, BinOp(+, Var(i), IntLit(1))),
  Block([Print([Var(i)])])
)
```

### Test Case 7: Unary Operator
```c
y = -x;
```
**Expected AST:**
```
Assign(y, UnaryOp(-, Var(x)))
```

### Test Case 8: Print with Multiple Arguments
```c
print("Result:", x, y);
```
**Expected AST:**
```
Print([StringLit("Result:"), Var(x), Var(y)])
```

### Test Case 9: Complex Expression (Precedence)
```c
result = a * b + c / d - e;
```
**Expected AST:**
```
Assign(result, BinOp(-, BinOp(+, BinOp(*, Var(a), Var(b)), BinOp(/, Var(c), Var(d))), Var(e)))
```

### Test Case 10: Syntax Error - Missing Semicolon
```c
int x = 5
if (x > 0) { }
```
**Expected Error:**
```
Syntax Error (line 2): Expected 'SEMICOLON', got 'IF'
```
*Parser recovers and continues with if statement*

---

## ⚠️ EDGE CASES & POTENTIAL ISSUES

### 1. **Operator Associativity**
**Issue:** `a - b - c` should be `(a - b) - c`, not `a - (b - c)`
```
Current Implementation: ✓ Correct (uses while loop in parse_addition)
```

### 2. **Operator Precedence**
**Issue:** `2 + 3 * 4` should be `2 + (3 * 4)`, not `(2 + 3) * 4`
```
Current Implementation: ✓ Correct (parse_addition calls parse_term)
```

### 3. **Unary Minus with Precedence**
**Problem:** `-2 * 3` should be `(-2) * 3` or `-(2 * 3)`?
```c
y = -2 * 3;
```
**Current:** Parses as `-(2 * 3) = -6` ✓ (correct, unary has highest precedence after primary)
**Actual Analysis:** Unary is right-associative, primary is highest

### 4. **Missing Operand in Expression**
```c
y = + 5;  // unary plus not supported
z = * x;  // invalid
```
**Result:** ParseError with panic recovery
**Note:** Only unary minus `-` is supported

### 5. **Missing Closing Delimiter**
```c
if (x > 5 {  // missing )
    print(x);
}
```
**Error:** `Expected 'RPAREN', got 'LBRACE'`
**Recovery:** Skips to `;` or `}`—may cascade errors

### 6. **Invalid Array Index**
```c
arr[;] = 5;  // empty index
```
**Error:** `Unexpected token ';' in expression`
**Recovery:** Panic mode

### 7. **Comparison Operators Not Chainable**
```c
if (x > 5 > 3) { }  // NOT: 5 < x < 3
```
**Parses as:** `if ((x > 5) > 3)` 
**Semantic Error:** Comparing bool to int (caught later)

### 8. **Array Syntax Limitations**
```c
arr[0][1] = 5;  // multi-dimensional arrays not supported
```
**Result:** `arr[0]` is parsed, then `[1]` becomes a new statement (syntax error)

### 9. **Statement vs Expression**
```c
x = (y = 5);  // assignment as expression not supported
```
**Result:** ParseError—assignments must be statements

### 10. **Empty Statements**
```c
int x;;  // double semicolon
```
**Result:** Error when trying to parse second `;` as statement

### 11. **For Loop Variations**
```c
for (;;) { }  // infinite loop (init/cond/update optional in some langs)
```
**Current:** ParseError—our grammar requires init, cond, and update

### 12. **Block Scoping**
```c
{ int x = 1; }
{ int x = 2; }  // Two different x's (scope issue)
```
**Parser:** No issue (both blocks are valid)
**Semantic Analyzer:** Must handle scope

### 13. **String Literal Edge Cases**
```c
print("unterminated string;  // What happens?
```
**Lexer catches this:** STRING_LIT pattern requires closing quote
**Parser:** Never sees this malformed token

### 14. **Float Literals**
```c
z = 3.14e10;  // scientific notation not supported by lexer
```
**Lexer:** `3` matches INT_LIT, `.` causes MISMATCH error
**Parser:** Never receives complete token

### 15. **Recovery After Error**
```c
int x = ;  // missing expr
int y = 5;
```
**Parser Output:**
```
Error: Expected primary token in expression
Program contains: [VarDecl(int, y, IntLit(5))]
```
**Note:** `x` declaration is lost during recovery

---

## 🎯 VIVA Q&A - ANTICIPATED QUESTIONS

### Q1: Why use recursive descent instead of an LR parser?
**A:** "Recursive descent is simple, readable, and sufficient for our grammar. LR parsers are more powerful but overkill for Mini-C. Recursive descent gives us fine-grained error control."

### Q2: How does operator precedence work?
**A:** "Each operator precedence level is a separate function. Lower-precedence operators are parsed at higher levels of recursion. For example, `+` is parsed higher than `*`, so multiplication binds tighter."

### Q3: What's the time complexity of the parser?
**A:** "O(n) where n is the number of tokens. We make a single pass through the token stream, visiting each token at most once (no backtracking)."

### Q4: How do you handle errors without stopping?
**A:** "We use panic mode recovery. When an error occurs, we skip tokens until we reach a safe boundary (semicolon or closing brace), then continue parsing."

### Q5: Can the parser handle ambiguous grammars?
**A:** "No. Our grammar is unambiguous and designed for LL(1) parsing. Each input uniquely determines the parse tree. Ambiguous grammars would cause shift-reduce conflicts."

### Q6: Why look for first token to determine statement type?
**A:** "Our grammar is predictive. Given the current token, we know exactly which statement type to expect. This is called FIRST-set prediction."

### Q7: What's left vs right associativity, and why does it matter?
**A:** "Left-associative means `a - b - c = (a - b) - c`. Right-associative means `a - b - c = a - (b - c)`. We use left-associativity via loops. It matters because `5 - 3 - 2` gives 0 (left) vs 4 (right)."

### Q8: Why is unary minus right-associative?
**A:** "Unary minus is recursive: `--x` = `-(-(x))`. We recursively call `parse_unary()` within `parse_unary()`, enabling right-associativity."

### Q9: How do you distinguish between `-` as binary and unary?
**A:** "At the `parse_unary()` level, if we see `-` followed by a unary expression, it's unary. If we're in `parse_addition()` and see `-` between two terms, it's binary."

### Q10: What happens if there's a semicolon after a closing brace?
**A:** "The parser continues to the next statement. The semicolon is consumed as part of var_decl or other rules, or triggers an error if unexpected."

### Q11: Can you parse `if (cond) stmt else if (cond2) stmt2`?
**A:** "Yes. The first `else` block is a `Block` containing a second `If` statement. This naturally handles else-if chains."

### Q12: What's the difference between `parse_stmt()` and `parse_expr()`?
**A:** "Statements are top-level constructs (declarations, assignments, control flow). Expressions are values (literals, variables, operations). Expressions are composed into statements."

### Q13: Why do we need `parse_assign_no_semi()` for for-loops?
**A:** "For-loop updates don't have trailing semicolons: `for (...; ...; update)`. We need a variant that doesn't expect `;` after the update expression."

### Q14: How does the parser know when to stop parsing expressions?
**A:** "Expression parsing stops when it encounters a token that can't be part of the current expression (`;`, `)`, `}`, etc.). The `match()` function checks for these boundaries."

### Q15: What if the program is empty?
**A:** "The parser returns `Program([])` with no errors. An empty program is syntactically valid."

---

## 🚀 KEY TAKEAWAYS FOR PRESENTATION

1. **Parser = Tokens → AST**: Structural validation stage
2. **Recursive Descent**: Simple, effective, predictable parsing
3. **Operator Precedence**: Enforced via function hierarchy
4. **Error Recovery**: Non-fatal, collects all errors
5. **One-Token Lookahead**: LL(1) parsing—efficient
6. **AST Abstraction**: Removes syntax noise, prepares for semantic analysis
7. **Grammar-Driven**: Each rule is explicitly coded

---

## 📊 GRAMMAR VISUALIZATION

```
        Expression Hierarchy (Precedence)
        ─────────────────────────────────

        ┌─────────────────────────────┐
        │ parse_comparison()          │  Lowest Precedence
        │ (< > <= >= == !=)           │
        └──────────────┬──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │ parse_addition()            │
        │ (+ -)                       │
        └──────────────┬──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │ parse_term()                │
        │ (* /)                       │
        └──────────────┬──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │ parse_unary()               │
        │ (- prefix)                  │
        └──────────────┬──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │ parse_primary()             │
        │ (literals, vars, parens)    │  Highest Precedence
        └─────────────────────────────┘
```

---

## 📝 DEMONSTRATION CODE

```python
# Quick test of parser behavior
from lexer import tokenize
from parser import Parser

# Example program
source = """
int x = 5;
if (x > 0) {
    y = x * 2 + 3;
}
"""

tokens, _ = tokenize(source)
parser = Parser(tokens)
ast = parser.parse()

print("AST:", ast)
print("Errors:", parser.errors)
```

---
