#!/usr/bin/env python3
"""
Syntax Analysis (Parser) Testing Suite
Tests various parsing scenarios for the Mini-C Parser
"""

import sys
sys.path.insert(0, '.')

from lexer import tokenize
from parser import Parser

def format_ast_compact(node, indent=0):
    """Compact AST formatting for readability"""
    if node is None:
        return "<none>"
    
    pad = "  " * indent
    node_type = type(node).__name__
    
    # Handle simple leaf nodes
    if hasattr(node, 'value') and not hasattr(node, '__dict__') or len(vars(node)) <= 2:
        if node_type in ['IntLit', 'FloatLit', 'StringLit']:
            return f"{node_type}({node.value})"
        if node_type == 'Var':
            if hasattr(node, 'index') and node.index:
                return f"Var({node.name}[...])"
            return f"Var({node.name})"
    
    # Complex nodes
    lines = [f"{pad}{node_type}"]
    for key, value in vars(node).items():
        if key.startswith('_') or value is None:
            continue
        if isinstance(value, list):
            if value:
                lines.append(f"{pad}  {key}: [{len(value)} items]")
            else:
                lines.append(f"{pad}  {key}: []")
        elif hasattr(value, '__dict__'):
            lines.append(f"{pad}  {key}:")
            for line in format_ast_compact(value, indent + 2).split('\n'):
                lines.append(line)
        else:
            lines.append(f"{pad}  {key}: {value}")
    
    return "\n".join(lines)


def print_test_result(test_num, test_name, source, ast, errors):
    """Pretty print test results"""
    print(f"\n{'='*75}")
    print(f"TEST {test_num}: {test_name}")
    print(f"{'='*75}")
    print(f"Source Code:")
    for i, line in enumerate(source.strip().split('\n'), 1):
        print(f"  {i} | {line}")
    
    print(f"\n{'-'*75}")
    print(f"AST:")
    print(format_ast_compact(ast, 1))
    
    if errors:
        print(f"\n{'-'*75}")
        print(f"ERRORS ({len(errors)}):")
        for err in errors:
            print(f"  ⚠  {err}")
        status = "✗"
    else:
        status = "✓"
    
    print(f"\nStatus: {status}")


# ─────────────────────────────────────────────────────────────────────────────
# TEST 1: Simple Variable Declaration
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "="*75)
print("PARSER TEST SUITE — Mini-C Compiler")
print("="*75)

test1_source = "int x = 5;"
tokens1, _ = tokenize(test1_source)
parser1 = Parser(tokens1)
ast1 = parser1.parse()
print_test_result(1, "Simple Variable Declaration", test1_source, ast1, parser1.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 2: Multiple Declarations
# ─────────────────────────────────────────────────────────────────────────────
test2_source = """
int x = 5;
float y = 3.14;
int z;
"""
tokens2, _ = tokenize(test2_source)
parser2 = Parser(tokens2)
ast2 = parser2.parse()
print_test_result(2, "Multiple Variable Declarations", test2_source, ast2, parser2.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 3: Array Declaration
# ─────────────────────────────────────────────────────────────────────────────
test3_source = "int arr[100];"
tokens3, _ = tokenize(test3_source)
parser3 = Parser(tokens3)
ast3 = parser3.parse()
print_test_result(3, "Array Declaration", test3_source, ast3, parser3.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 4: Simple Assignment
# ─────────────────────────────────────────────────────────────────────────────
test4_source = "x = 10;"
tokens4, _ = tokenize(test4_source)
parser4 = Parser(tokens4)
ast4 = parser4.parse()
print_test_result(4, "Simple Assignment", test4_source, ast4, parser4.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 5: Array Assignment
# ─────────────────────────────────────────────────────────────────────────────
test5_source = "arr[0] = 42;"
tokens5, _ = tokenize(test5_source)
parser5 = Parser(tokens5)
ast5 = parser5.parse()
print_test_result(5, "Array Element Assignment", test5_source, ast5, parser5.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 6: Operator Precedence (*, / before +, -)
# ─────────────────────────────────────────────────────────────────────────────
test6_source = "z = 2 + 3 * 4;"
tokens6, _ = tokenize(test6_source)
parser6 = Parser(tokens6)
ast6 = parser6.parse()
print_test_result(6, "Operator Precedence (* before +)", test6_source, ast6, parser6.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 7: Operator Associativity (left-to-right)
# ─────────────────────────────────────────────────────────────────────────────
test7_source = "result = a - b - c;"
tokens7, _ = tokenize(test7_source)
parser7 = Parser(tokens7)
ast7 = parser7.parse()
print_test_result(7, "Left Associativity (a - b - c)", test7_source, ast7, parser7.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 8: Parenthesized Expression
# ─────────────────────────────────────────────────────────────────────────────
test8_source = "y = (2 + 3) * 4;"
tokens8, _ = tokenize(test8_source)
parser8 = Parser(tokens8)
ast8 = parser8.parse()
print_test_result(8, "Parenthesized Expression", test8_source, ast8, parser8.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 9: Unary Minus
# ─────────────────────────────────────────────────────────────────────────────
test9_source = "x = -5;"
tokens9, _ = tokenize(test9_source)
parser9 = Parser(tokens9)
ast9 = parser9.parse()
print_test_result(9, "Unary Minus Operator", test9_source, ast9, parser9.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 10: Comparison Operator
# ─────────────────────────────────────────────────────────────────────────────
test10_source = "if (x > 5) { y = 1; }"
tokens10, _ = tokenize(test10_source)
parser10 = Parser(tokens10)
ast10 = parser10.parse()
print_test_result(10, "If Statement with Comparison", test10_source, ast10, parser10.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 11: If-Else Statement
# ─────────────────────────────────────────────────────────────────────────────
test11_source = """
if (x > 10) {
    y = 1;
} else {
    y = 0;
}
"""
tokens11, _ = tokenize(test11_source)
parser11 = Parser(tokens11)
ast11 = parser11.parse()
print_test_result(11, "If-Else Statement", test11_source, ast11, parser11.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 12: While Loop
# ─────────────────────────────────────────────────────────────────────────────
test12_source = """
while (x < 100) {
    x = x * 2;
}
"""
tokens12, _ = tokenize(test12_source)
parser12 = Parser(tokens12)
ast12 = parser12.parse()
print_test_result(12, "While Loop", test12_source, ast12, parser12.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 13: For Loop
# ─────────────────────────────────────────────────────────────────────────────
test13_source = """
for (int i = 0; i < 10; i = i + 1) {
    print(i);
}
"""
tokens13, _ = tokenize(test13_source)
parser13 = Parser(tokens13)
ast13 = parser13.parse()
print_test_result(13, "For Loop", test13_source, ast13, parser13.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 14: Nested Blocks
# ─────────────────────────────────────────────────────────────────────────────
test14_source = """
{
    int x = 1;
    {
        x = 2;
    }
}
"""
tokens14, _ = tokenize(test14_source)
parser14 = Parser(tokens14)
ast14 = parser14.parse()
print_test_result(14, "Nested Blocks (Scoping)", test14_source, ast14, parser14.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 15: Print Statement Single Argument
# ─────────────────────────────────────────────────────────────────────────────
test15_source = 'print(x);'
tokens15, _ = tokenize(test15_source)
parser15 = Parser(tokens15)
ast15 = parser15.parse()
print_test_result(15, "Print Statement (Single Argument)", test15_source, ast15, parser15.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 16: Print Statement Multiple Arguments
# ─────────────────────────────────────────────────────────────────────────────
test16_source = 'print("Result:", x, y);'
tokens16, _ = tokenize(test16_source)
parser16 = Parser(tokens16)
ast16 = parser16.parse()
print_test_result(16, "Print Statement (Multiple Arguments)", test16_source, ast16, parser16.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 17: Comparison Operators
# ─────────────────────────────────────────────────────────────────────────────
test17_source = """
if (x == 5 && y != 10 && z <= 3) {
    print(x);
}
"""
tokens17, _ = tokenize(test17_source)
parser17 = Parser(tokens17)
ast17 = parser17.parse()
print_test_result(17, "Multiple Comparisons", test17_source, ast17, parser17.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 18: Complex Expression
# ─────────────────────────────────────────────────────────────────────────────
test18_source = "result = (a + b) * (c - d) / e;"
tokens18, _ = tokenize(test18_source)
parser18 = Parser(tokens18)
ast18 = parser18.parse()
print_test_result(18, "Complex Nested Expression", test18_source, ast18, parser18.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 19: Error - Missing Semicolon
# ─────────────────────────────────────────────────────────────────────────────
test19_source = """
int x = 5
int y = 10;
"""
tokens19, _ = tokenize(test19_source)
parser19 = Parser(tokens19)
ast19 = parser19.parse()
print_test_result(19, "Error: Missing Semicolon", test19_source, ast19, parser19.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 20: Error - Missing Closing Parenthesis
# ─────────────────────────────────────────────────────────────────────────────
test20_source = """
if (x > 5 {
    y = 1;
}
"""
tokens20, _ = tokenize(test20_source)
parser20 = Parser(tokens20)
ast20 = parser20.parse()
print_test_result(20, "Error: Missing Closing Parenthesis", test20_source, ast20, parser20.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 21: Empty Program
# ─────────────────────────────────────────────────────────────────────────────
test21_source = ""
tokens21, _ = tokenize(test21_source)
parser21 = Parser(tokens21)
ast21 = parser21.parse()
print_test_result(21, "Empty Program", test21_source, ast21, parser21.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 22: Else-If Chain
# ─────────────────────────────────────────────────────────────────────────────
test22_source = """
if (x > 10) {
    print(1);
} else if (x > 5) {
    print(2);
} else {
    print(3);
}
"""
tokens22, _ = tokenize(test22_source)
parser22 = Parser(tokens22)
ast22 = parser22.parse()
print_test_result(22, "Else-If Chain", test22_source, ast22, parser22.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 23: Complex Condition
# ─────────────────────────────────────────────────────────────────────────────
test23_source = "if (x >= 5 && y < 20) { print(x); }"
tokens23, _ = tokenize(test23_source)
parser23 = Parser(tokens23)
ast23 = parser23.parse()
print_test_result(23, "Complex Boolean Expression", test23_source, ast23, parser23.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 24: Mixed Operations
# ─────────────────────────────────────────────────────────────────────────────
test24_source = """
int x = 5;
float y = 3.14;
int arr[10];
arr[0] = x + 1;
if (arr[0] > 0) {
    print("positive");
}
"""
tokens24, _ = tokenize(test24_source)
parser24 = Parser(tokens24)
ast24 = parser24.parse()
print_test_result(24, "Mixed Statements (Integration)", test24_source, ast24, parser24.errors)

# ─────────────────────────────────────────────────────────────────────────────
# TEST 25: Error - Invalid Expression
# ─────────────────────────────────────────────────────────────────────────────
test25_source = "y = * x;"  # Missing left operand
tokens25, _ = tokenize(test25_source)
parser25 = Parser(tokens25)
ast25 = parser25.parse()
print_test_result(25, "Error: Invalid Expression (Missing Operand)", test25_source, ast25, parser25.errors)

# ─────────────────────────────────────────────────────────────────────────────
# SUMMARY STATISTICS
# ─────────────────────────────────────────────────────────────────────────────
print(f"\n\n{'='*75}")
print("SUMMARY STATISTICS")
print(f"{'='*75}")

tests = [
    ("Test 1", parser1.errors),
    ("Test 2", parser2.errors),
    ("Test 3", parser3.errors),
    ("Test 4", parser4.errors),
    ("Test 5", parser5.errors),
    ("Test 6", parser6.errors),
    ("Test 7", parser7.errors),
    ("Test 8", parser8.errors),
    ("Test 9", parser9.errors),
    ("Test 10", parser10.errors),
    ("Test 11", parser11.errors),
    ("Test 12", parser12.errors),
    ("Test 13", parser13.errors),
    ("Test 14", parser14.errors),
    ("Test 15", parser15.errors),
    ("Test 16", parser16.errors),
    ("Test 17", parser17.errors),
    ("Test 18", parser18.errors),
    ("Test 19", parser19.errors),
    ("Test 20", parser20.errors),
    ("Test 21", parser21.errors),
    ("Test 22", parser22.errors),
    ("Test 23", parser23.errors),
    ("Test 24", parser24.errors),
    ("Test 25", parser25.errors),
]

total_errors = 0
tests_with_errors = 0
expected_errors = [19, 20, 25]  # Tests that should have errors

for i, (name, errs) in enumerate(tests, 1):
    total_errors += len(errs)
    if errs:
        tests_with_errors += 1
        status = f"✗ ({len(errs)} error{'s' if len(errs) != 1 else ''})"
        if i in expected_errors:
            status += " [EXPECTED]"
    else:
        status = "✓"
        if i in expected_errors:
            status += " [UNEXPECTED - should have error]"
    
    print(f"  {name:25s}: {status}")

print(f"\n  Total Errors: {total_errors}")
print(f"  Tests with Errors: {tests_with_errors}/25")
print(f"  Expected Errors: {len(expected_errors)}")
print(f"  Success Rate: {100 * (25 - tests_with_errors) / 25:.1f}%")

print(f"\n{'='*75}")
print("All tests completed!")
print(f"{'='*75}\n")
