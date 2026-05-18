#!/usr/bin/env python3
"""
Semantic Analyzer Test Suite
Runs several test programs through lexer -> parser -> semantic and reports errors and symbols.
"""

import sys
sys.path.insert(0, '.')

from lexer import tokenize
from parser import Parser
from semantic import SemanticAnalyzer

TESTS = [
    ("Correct declarations",
     """
int x = 5;
float y = 3.14;
int a[10];
a[0] = x;
"""),

    ("Redeclaration in same scope",
     """
int x = 1;
int x = 2;
"""),

    ("Undeclared variable",
     """
x = 5;
"""),

    ("Type mismatch: float -> int",
     """
int x;
float y = 2.5;
x = y;
"""),

    ("Int to float promotion",
     """
float z;
int v = 3;
z = v;  // allowed
"""),

    ("Array index type error",
     """
int a[5];
a["str"] = 1;
"""),

    ("Using non-array as array",
     """
int x = 1;
x[0] = 5;
"""),

    ("Shadowing and scoping",
     """
int x = 1;
{
    int x = 2;
    int y = x;
}
int z = x;
"""),

    ("Missing declaration in nested scope",
     """
{
    int x = 1;
}
print(x);
"""),
]


def run_test(name, source):
    print('\n' + '='*70)
    print(f'TEST: {name}')
    print('-'*70)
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
        # continue to semantic to show behavior

    analyzer = SemanticAnalyzer()
    analyzer.analyze(ast)

    print('\nSemantic Errors:')
    if analyzer.errors:
        for e in analyzer.errors:
            print('  ', e)
    else:
        print('  None')

    print('\nSymbol Table:')
    for s in analyzer.sym_table.get_all():
        print('  ', s)


if __name__ == '__main__':
    for name, src in TESTS:
        run_test(name, src)

    print('\nAll semantic tests executed.')
