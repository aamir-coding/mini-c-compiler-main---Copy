#!/usr/bin/env python3
"""
Lexical Analysis Testing Suite
Tests various scenarios for the Mini-C Lexer
"""

import sys
sys.path.insert(0, '.')

from lexer import tokenize

def print_test_result(test_name, source, tokens, errors):
    """Pretty print test results"""
    print(f"\n{'='*70}")
    print(f"TEST: {test_name}")
    print(f"{'='*70}")
    print(f"Source Code:\n{source}")
    print(f"\n{'─'*70}")
    print(f"Tokens ({len([t for t in tokens if t.type != 'EOF'])} + EOF):")
    for i, token in enumerate(tokens):
        print(f"  [{i:2d}] {token.type:12s} = {token.value!r:20s} (line {token.line})")
    
    if errors:
        print(f"\n{'─'*70}")
        print(f"ERRORS ({len(errors)}):")
        for err in errors:
            print(f"  ⚠  {err}")
    else:
        print(f"\nNo errors ✓")


# ─────────────────────────────────────────────────────────────────────────────
# TEST 1: Simple Variable Declaration
# ─────────────────────────────────────────────────────────────────────────────
test1_source = "int x = 5;"
tokens1, errors1 = tokenize(test1_source)
print_test_result("Simple Variable Declaration", test1_source, tokens1, errors1)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 2: Floats and Multiple Variables
# ─────────────────────────────────────────────────────────────────────────────
test2_source = "float a = 3.14; int b = 42;"
tokens2, errors2 = tokenize(test2_source)
print_test_result("Floats and Multiple Variables", test2_source, tokens2, errors2)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 3: Comparison Operators
# ─────────────────────────────────────────────────────────────────────────────
test3_source = "if (x >= 10 && y <= 20) { z = x + y; }"
tokens3, errors3 = tokenize(test3_source)
print_test_result("Comparison Operators", test3_source, tokens3, errors3)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 4: Arrays
# ─────────────────────────────────────────────────────────────────────────────
test4_source = "int arr[100]; arr[0] = 42;"
tokens4, errors4 = tokenize(test4_source)
print_test_result("Arrays", test4_source, tokens4, errors4)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 5: String Literals
# ─────────────────────────────────────────────────────────────────────────────
test5_source = 'print("Hello, World!"); print("line1\\nline2");'
tokens5, errors5 = tokenize(test5_source)
print_test_result("String Literals", test5_source, tokens5, errors5)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 6: Comments
# ─────────────────────────────────────────────────────────────────────────────
test6_source = """int x = 5;  // This is a comment
// Another comment line
int y = 10;"""
tokens6, errors6 = tokenize(test6_source)
print_test_result("Comments", test6_source, tokens6, errors6)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 7: Arithmetic Operations
# ─────────────────────────────────────────────────────────────────────────────
test7_source = "result = (a + b) * (c - d) / e;"
tokens7, errors7 = tokenize(test7_source)
print_test_result("Arithmetic Operations", test7_source, tokens7, errors7)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 8: Equality and Inequality
# ─────────────────────────────────────────────────────────────────────────────
test8_source = "if (x == 5 && y != 10) { print(x); }"
tokens8, errors8 = tokenize(test8_source)
print_test_result("Equality and Inequality", test8_source, tokens8, errors8)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 9: Invalid Characters (Error Detection)
# ─────────────────────────────────────────────────────────────────────────────
test9_source = "int x @ y;"
tokens9, errors9 = tokenize(test9_source)
print_test_result("Invalid Character (@)", test9_source, tokens9, errors9)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 10: Multiple Invalid Characters
# ─────────────────────────────────────────────────────────────────────────────
test10_source = "x & y | z # comment;"
tokens10, errors10 = tokenize(test10_source)
print_test_result("Multiple Invalid Characters", test10_source, tokens10, errors10)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 11: Edge Case - Float Before Integer (Pattern Order)
# ─────────────────────────────────────────────────────────────────────────────
test11_source = "x = 3.14; y = 5;"
tokens11, errors11 = tokenize(test11_source)
print_test_result("Float vs Integer Pattern Order", test11_source, tokens11, errors11)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 12: Edge Case - Multi-char Operators
# ─────────────────────────────────────────────────────────────────────────────
test12_source = "if (x<=5 && x>=0 && x==2 && x!=1)"
tokens12, errors12 = tokenize(test12_source)
print_test_result("Multi-char Operators (<=, >=, ==, !=)", test12_source, tokens12, errors12)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 13: For Loop
# ─────────────────────────────────────────────────────────────────────────────
test13_source = "for (int i = 0; i < 10; i = i + 1) { print(i); }"
tokens13, errors13 = tokenize(test13_source)
print_test_result("For Loop", test13_source, tokens13, errors13)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 14: While Loop
# ─────────────────────────────────────────────────────────────────────────────
test14_source = "while (x < 100) { x = x * 2; }"
tokens14, errors14 = tokenize(test14_source)
print_test_result("While Loop", test14_source, tokens14, errors14)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 15: Keywords vs Identifiers
# ─────────────────────────────────────────────────────────────────────────────
test15_source = "int integer; float floating; if ifvar;"
tokens15, errors15 = tokenize(test15_source)
print_test_result("Keywords vs Identifiers", test15_source, tokens15, errors15)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 16: Underscore in Identifiers
# ─────────────────────────────────────────────────────────────────────────────
test16_source = "int _private; int var_name123; int _;"
tokens16, errors16 = tokenize(test16_source)
print_test_result("Underscore in Identifiers", test16_source, tokens16, errors16)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 17: Empty Program
# ─────────────────────────────────────────────────────────────────────────────
test17_source = ""
tokens17, errors17 = tokenize(test17_source)
print_test_result("Empty Program", test17_source, tokens17, errors17)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 18: Only Comments
# ─────────────────────────────────────────────────────────────────────────────
test18_source = "// Comment 1\n// Comment 2\n// Comment 3"
tokens18, errors18 = tokenize(test18_source)
print_test_result("Only Comments", test18_source, tokens18, errors18)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 19: String with Empty Content
# ─────────────────────────────────────────────────────────────────────────────
test19_source = 'print("");"'
tokens19, errors19 = tokenize(test19_source)
print_test_result("Empty String Literal", test19_source, tokens19, errors19)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 20: Complex Expression
# ─────────────────────────────────────────────────────────────────────────────
test20_source = "result = ((a + b) * (c / d)) - (e * f);"
tokens20, errors20 = tokenize(test20_source)
print_test_result("Complex Nested Expression", test20_source, tokens20, errors20)

# ─────────────────────────────────────────────────────────────────────────────
# SUMMARY STATISTICS
# ─────────────────────────────────────────────────────────────────────────────
print(f"\n\n{'='*70}")
print("SUMMARY STATISTICS")
print(f"{'='*70}")

tests = [
    ("Test 1", tokens1, errors1),
    ("Test 2", tokens2, errors2),
    ("Test 3", tokens3, errors3),
    ("Test 4", tokens4, errors4),
    ("Test 5", tokens5, errors5),
    ("Test 6", tokens6, errors6),
    ("Test 7", tokens7, errors7),
    ("Test 8", tokens8, errors8),
    ("Test 9", tokens9, errors9),
    ("Test 10", tokens10, errors10),
    ("Test 11", tokens11, errors11),
    ("Test 12", tokens12, errors12),
    ("Test 13", tokens13, errors13),
    ("Test 14", tokens14, errors14),
    ("Test 15", tokens15, errors15),
    ("Test 16", tokens16, errors16),
    ("Test 17", tokens17, errors17),
    ("Test 18", tokens18, errors18),
    ("Test 19", tokens19, errors19),
    ("Test 20", tokens20, errors20),
]

total_tokens = 0
total_errors = 0
tests_with_errors = 0

for name, toks, errs in tests:
    token_count = len([t for t in toks if t.type != 'EOF'])
    total_tokens += token_count
    total_errors += len(errs)
    if errs:
        tests_with_errors += 1
        status = f"✗ ({len(errs)} errors)"
    else:
        status = "✓"
    print(f"  {name:20s}: {token_count:3d} tokens  {status}")

print(f"\n  Total Tokens: {total_tokens}")
print(f"  Total Errors: {total_errors}")
print(f"  Tests with Errors: {tests_with_errors}/20")
print(f"  Success Rate: {100 * (20 - tests_with_errors) / 20:.1f}%")

print(f"\n{'='*70}")
print("All tests completed!")
print(f"{'='*70}\n")
