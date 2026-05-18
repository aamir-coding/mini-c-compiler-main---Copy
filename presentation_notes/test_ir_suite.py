#!/usr/bin/env python3
"""
IR Generator Test Suite
Run through lexer -> parser -> semantic -> ir generator and print quadruples.
"""

import sys
sys.path.insert(0, '.')

from lexer import tokenize
from parser import Parser
from semantic import SemanticAnalyzer
from ir_gen import IRGenerator

TESTS = [
    ("Demo program", None),  # None uses DEMO_SOURCE from compiler.py
    ("Simple arithmetic and assign",
     """
int x = 5;
int y = 2;
int z;
z = x + y * 3;
print(z);
"""),

    ("If-Else and prints",
     """
int a = 1;
int b = 4;
if (a + b > 3) { print("big"); } else { print("small"); }
"""),

    ("While loop",
     """
int i = 0;
int sum = 0;
while (i < 3) { sum = sum + i; i = i + 1; }
print(sum);
"""),

    ("For loop and arrays",
     """
int arr[5];
for (int j = 0; j < 3; j = j + 1) { arr[j] = j * 2; }
print(arr[0]);
"""),
]

# If DEMO_SOURCE exists in compiler.py, import it
try:
    from compiler import DEMO_SOURCE
except Exception:
    DEMO_SOURCE = None


def run_test(name, source):
    print('\n' + '='*80)
    print(f'TEST: {name}')
    print('-'*80)
    if source is None:
        if DEMO_SOURCE is None:
            print('No demo source available; skipping')
            return
        source = DEMO_SOURCE

    print('Source:')
    print(source)

    tokens, lex_errors = tokenize(source)
    if lex_errors:
        print('\nLexical errors:')
        for e in lex_errors:
            print('  ', e)
        return

    parser = Parser(tokens)
    ast = parser.parse()
    if parser.errors:
        print('\nParser errors:')
        for e in parser.errors:
            print('  ', e)
        # continue to show IR behavior on malformed input

    analyzer = SemanticAnalyzer()
    analyzer.analyze(ast)
    if analyzer.errors:
        print('\nSemantic errors:')
        for e in analyzer.errors:
            print('  ', e)
        # continue to show whatever IR is generated

    ir = IRGenerator()
    ir.generate(ast)

    print('\nQuads:')
    for i, q in enumerate(ir.quads):
        print(f"  [{i:03d}] {q}")

    if ir.errors:
        print('\nIR Errors:')
        for e in ir.errors:
            print('  ', e)


if __name__ == '__main__':
    for name, src in TESTS:
        run_test(name, src)
    print('\nIR tests completed.')
