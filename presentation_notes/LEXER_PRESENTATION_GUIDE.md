# Lexical Analysis (Lexer) — Presentation Guide
## Mini-C Compiler — Stage 1

---

## 📋 EXECUTIVE SUMMARY
**What the Lexer Does:**
- Reads raw source code character-by-character
- Groups characters into meaningful units called **tokens**
- Removes whitespace and comments
- Generates token stream for the parser
- Detects and reports lexical errors

---

## 🏗️ ARCHITECTURE & DESIGN

### Why Lexical Analysis?
| Benefit | Explanation |
|---------|-------------|
| **Simplification** | Parser works with tokens, not raw characters |
| **Error Detection** | Catches invalid symbols early |
| **Efficiency** | Regex-based tokenization is fast |
| **Modularity** | Clean separation of concerns |

### Token Structure
```python
class Token:
    type      # e.g., 'INT', 'IDENT', 'PLUS', 'ASSIGN'
    value     # e.g., 'int', 'x', '+', '='
    line      # Line number for error reporting
```

### Token Categories in Mini-C

| Category | Examples | Count |
|----------|----------|-------|
| **Keywords** | `int`, `float`, `if`, `else`, `while`, `for`, `print` | 7 |
| **Operators** | `+`, `-`, `*`, `/`, `==`, `!=`, `<`, `>`, `<=`, `>=` | 10 |
| **Delimiters** | `(`, `)`, `{`, `}`, `[`, `]`, `;`, `,` | 8 |
| **Literals** | `42`, `3.14`, `"hello"` | 3 types |
| **Identifiers** | `x`, `sum`, `_var`, `result123` | user-defined |
| **Special** | EOF (end of file) | 1 |

---

## 🔧 CODE WALKTHROUGH

### 1. Token Patterns (Regex-Based Recognition)
```python
TOKEN_PATTERNS = [
    ('FLOAT_LIT',   r'\d+\.\d+'),      # 3.14 (float before int!)
    ('INT_LIT',     r'\d+'),            # 42
    ('STRING_LIT',  r'"[^"]*"'),        # "hello"
    ('LEQ',         r'<='),             # Multi-char before single-char
    ('GEQ',         r'>='),
    ('EQ',          r'=='),
    ('NEQ',         r'!='),
    ('ASSIGN',      r'='),              # Single-char operators
    ('LT',          r'<'),
    ('GT',          r'>'),
    ('PLUS',        r'\+'),
    ('MINUS',       r'-'),
    ('STAR',        r'\*'),
    ('SLASH',       r'/'),
    # ... delimiters ...
    ('IDENT',       r'[a-zA-Z_]\w*'),   # Must match AFTER keywords check
    ('SKIP',        r'[ \t\r\n]+'),     # Whitespace
    ('COMMENT',     r'//[^\n]*'),       # Line comments
    ('MISMATCH',    r'.'),              # Catch-all for errors
]
```

**Key Design Decisions:**
- **Float BEFORE int**: `\d+\.\d+` checked before `\d+` (prevents "3" matching int in "3.14")
- **Multi-char operators first**: `<=`, `==` before `<`, `=`
- **Keyword matching happens AFTER**: Not in patterns; checked at runtime
- **Skip whitespace**: Regex matches but not tokenized

### 2. Tokenization Loop
```python
def tokenize(source: str):
    tokens = []
    errors = []
    line = 1
    
    for mo in master_pattern.finditer(source):  # Find all matches
        kind = mo.lastgroup  # Pattern name
        value = mo.group()   # Matched text
        
        # Handle different token types
        if kind == 'SKIP':
            line += value.count('\n')  # Track line numbers
            continue
        elif kind == 'COMMENT':
            continue  # Discard comments
        elif kind == 'MISMATCH':
            errors.append(f"Lexical Error (line {line}): Invalid symbol '{value}'")
            continue
        elif kind == 'IDENT':
            kind = KEYWORDS.get(value, 'IDENT')  # Check if keyword
        
        tokens.append(Token(kind, value, line))
    
    tokens.append(Token('EOF', '', line))
    return tokens, errors
```

**Key Features:**
- Single-pass tokenization (efficient O(n))
- Line tracking for error reporting
- Keyword recognition via lookup table
- Error collection (non-fatal; continues scanning)

---

## 💬 PRESENTATION TALKING POINTS

### When Explaining the Lexer:

1. **Opening Statement:**
   - "The lexer is the first stage of compilation. It reads raw source code and converts it into a token stream that the parser can understand."

2. **Why It Matters:**
   - "Without the lexer, the parser would have to handle individual characters—complex and inefficient."
   - "The lexer also enforces basic rules: no invalid symbols allowed."

3. **Key Technical Insights:**
   - "We use regex patterns ordered by specificity. Float literals MUST be checked before integers."
   - "Multi-character operators like `<=` must come before single-character operators like `<`."
   - "We use a master regex that combines all patterns into one efficient pass."

4. **Error Handling:**
   - "Errors are collected non-fatally. We don't stop at the first error—we report all lexical errors."
   - "Line numbers are tracked and included in error messages for debugging."

5. **Optimization Note:**
   - "Single-pass lexing: O(n) time complexity. No backtracking needed."
   - "Regex engine handles pattern matching efficiently."

---

## 🧪 TESTING & VALIDATION

### Test Case 1: Simple Program
```c
int x = 5;
```
**Expected Tokens:**
- `INT` (`int`), `IDENT` (`x`), `ASSIGN` (`=`), `INT_LIT` (`5`), `SEMICOLON` (`;`), `EOF`

### Test Case 2: Operators & Comparisons
```c
if (x >= 10) { y = x + 5; }
```
**Expected Tokens:**
- `IF`, `LPAREN`, `IDENT` (`x`), `GEQ` (`>=`), `INT_LIT` (`10`), `RPAREN`, `LBRACE`, `IDENT` (`y`), `ASSIGN`, `IDENT` (`x`), `PLUS`, `INT_LIT` (`5`), `SEMICOLON`, `RBRACE`, `EOF`

### Test Case 3: Arrays & Float
```c
float arr[10] = 3.14;
```
**Expected Tokens:**
- `FLOAT`, `IDENT` (`arr`), `LBRACKET`, `INT_LIT` (`10`), `RBRACKET`, `ASSIGN`, `FLOAT_LIT` (`3.14`), `SEMICOLON`, `EOF`

### Test Case 4: Strings & Comments
```c
print("Hello");  // Comment here
```
**Expected Tokens:**
- `PRINT`, `LPAREN`, `STRING_LIT` (`"Hello"`), `RPAREN`, `SEMICOLON`, `EOF`
- Comment is skipped

### Test Case 5: Error Detection
```c
x @ y;  // @ is invalid
```
**Expected Error:**
- `Lexical Error (line 1): Invalid symbol '@'`

---

## ⚠️ EDGE CASES & POTENTIAL ISSUES

### 1. **Float vs. Integer Ambiguity**
**Issue:** Pattern order matters critically
```
Input: 3.14
Problem: If INT checked first, it would match "3", leaving ".14" unmatched
Solution: FLOAT_LIT comes before INT_LIT in TOKEN_PATTERNS
```

### 2. **Multi-Character Operators**
**Issue:** `<=` vs `<` and `=` separately
```
Input: x<=5
Problem: If `<=` not recognized, lexer produces: x, <, =, 5 (WRONG)
Solution: `LEQ` pattern checked before `LT` and `ASSIGN`
```

### 3. **String Literals**
**Current Pattern:** `r'"[^"]*"'`
```
Issue: What if string contains escaped quotes?
Example: print("He said \"Hello\"");
Current: Would fail—regex stops at first closing quote
Fix Needed: Use r'"(?:\\"|[^"])*"' or r'"(?:[^"\\]|\\.)*"'
```

### 4. **String Escape Sequences**
```c
print("Line1\nLine2");  // \n should be recognized
```
**Current Status:** Lexer treats `\n` as literal characters, not escape sequence
**Note:** This is typically handled in the semantic/IR stage, not lexer

### 5. **Floating-Point Edge Cases**
```
.5    → NOT recognized (requires leading digit)
5.    → NOT recognized (requires trailing digit)
5.0e10 → NOT recognized (no scientific notation support)
```
**Current Limitation:** Pattern is `\d+\.\d+` (strict)

### 6. **Comments**
**Current:** `r'//[^\n]*'` (line comments only)
```
Limitation: No block comments /* ... */
If input has: /* multi
                line */
Result: MISMATCH errors on each line
```

### 7. **Identifier Rules**
**Current:** `r'[a-zA-Z_]\w*'`
```
Allows:  x, _var, var123, _123ABC ✓
Rejects: 123var, -, x.y ✓
Note: Case-sensitive (x ≠ X)
```

### 8. **Newline Handling in Errors**
**Current:** Line tracking done via `value.count('\n')`
```
Issue: Multi-line strings would skip line tracking
Example: 
    x = "hello
         world";
Result: Line number reported could be wrong (if such strings were supported)
```

### 9. **No Lookahead Issues**
```c
x=5;  // No space between x, =, 5
```
**Result:** Correctly tokenized as IDENT, ASSIGN, INT_LIT ✓

### 10. **Unicode & Non-ASCII**
```c
int π = 3.14;  // Greek letter pi
```
**Result:** MISMATCH error (lexer only supports ASCII identifiers)
**Note:** This is a deliberate design choice for simplicity

---

## 🎯 VIVA Q&A - ANTICIPATED QUESTIONS

### Q1: Why is the FLOAT pattern before INT?
**A:** "If we checked INT first, the string '3.14' would partially match as INT('3'), leaving '.14' unmatched. By putting FLOAT first, we greedily match the complete number."

### Q2: How do you handle keywords vs identifiers?
**A:** "Keywords aren't separate regex patterns. We match all identifiers with `[a-zA-Z_]\w*`, then check if the matched value is in the KEYWORDS dictionary. This is called 'keyword lookup'."

### Q3: What happens with a malformed string like `"hello` (no closing quote)?
**A:** "Our regex `\"[^\"]*\"` requires both opening and closing quotes. A string without a closing quote won't match STRING_LIT and will cause MISMATCH errors for each character."

### Q4: Can the lexer handle multiple errors in one line?
**A:** "Yes! We use `finditer()` to find all matches and collect all errors into a list. We don't stop at the first error."

### Q5: What's the time complexity?
**A:** "O(n) where n is the number of characters. Single-pass regex matching is linear time."

### Q6: Why use regex instead of manual character-by-character parsing?
**A:** "Regex provides:
1. Conciseness—patterns clearly express token syntax
2. Efficiency—regex engines are highly optimized
3. Maintainability—easy to add/modify tokens
4. Correctness—fewer bugs than manual parsing"

### Q7: How do you track line numbers accurately?
**A:** "We maintain a `line` counter. When we match SKIP tokens (whitespace), we count the newlines in them: `line += value.count('\n')`."

### Q8: What happens if someone writes `1_000_000` (underscores in numbers)?
**A:** "The INT pattern `\d+` matches only '1', then '_' causes a MISMATCH error, then '000000' matches as INT. Result: three tokens. We don't support numeric separators."

### Q9: Can the lexer detect semantic errors?
**A:** "No. The lexer only catches lexical (syntactic form) errors. Semantic errors like 'undefined variable' or 'type mismatch' are caught in Stage 3 (Semantic Analysis)."

### Q10: What if the source is empty?
**A:** "The lexer would simply return [Token(EOF, '', 1)] with no errors. Empty programs are syntactically valid."

---

## 🚀 KEY TAKEAWAYS FOR PRESENTATION

1. **Lexer = Character → Tokens**: Simple but critical first stage
2. **Regex-Based**: Efficient, maintainable, single-pass
3. **Pattern Order Matters**: FLOAT before INT, multi-char before single-char
4. **Error Collection**: Non-fatal; reports all lexical errors
5. **Line Tracking**: Essential for meaningful error messages
6. **Limitations**: No escape sequences, no scientific notation, ASCII only
7. **Clean Design**: Token class is simple; KEYWORDS dict enables extensibility

---

## 📊 DEMONSTRATION CODE

```python
# Quick test of lexer behavior
from lexer import tokenize

# Example program
source = """
int x = 5;
if (x >= 10) {
    print("x is large");
}
"""

tokens, errors = tokenize(source)
print("TOKENS:", tokens)
print("ERRORS:", errors)
```

---

**Input to Lexer:**
```python
source: str  # Raw Mini-C source code
```
Example: `"int x = 5; if (x > 0) { print(x); }"`

**Output from Lexer:**
```python
tokens: List[Token]     # List of Token objects
lex_errors: List[str]   # List of error messages
```

Example tokens:
```
[Token(INT, 'int', line=1), 
 Token(IDENT, 'x', line=1), 
 Token(ASSIGN, '=', line=1), 
 Token(INT_LIT, '5', line=1),
 Token(SEMICOLON, ';', line=1),
 ...
 Token(EOF, '', line=1)]
```

Example errors:
```
["Lexical Error (line 1): Invalid symbol '@'"]
```

**In compiler.py:**
```python
tokens, lex_errors = tokenize(source)  # Call to lexer
all_errors.extend(lex_errors)          # Collect errors
# tokens are passed to Parser in Stage 2
parser = Parser(tokens)
```

So: **Source Code → Lexer → Token Stream + Errors → Parser**