#!/usr/bin/env python3
"""
Mini-C Compiler — Main Driver
Course: CSC301A — Compilers (2023 Batch)

Usage:
    python compiler.py <source_file.mc>

Output:
    <source_file>_output.txt  — Symbol Table + TAC printed to file
    <source_file>_report.html — Interactive visual report
    Console output of both tables + any errors
"""

import sys
import os
import argparse

from lexer import tokenize
from parser import Parser
from semantic import SemanticAnalyzer
from ir_gen import IRGenerator
from output_fmt import format_tokens, format_symbol_table, format_quads, build_html_report


def format_ast(node, indent=0):
    pad = "  " * indent
    if node is None:
        return f"{pad}<none>"

    lines = [f"{pad}{type(node).__name__}"]
    for key, value in vars(node).items():
        if key.startswith('_'):
            continue
        if isinstance(value, list):
            lines.append(f"{pad}  {key}:")
            if value:
                for item in value:
                    if hasattr(item, '__dict__'):
                        lines.append(format_ast(item, indent + 2))
                    else:
                        lines.append(f"{pad}    {item}")
            else:
                lines.append(f"{pad}    <empty>")
        elif hasattr(value, '__dict__'):
            lines.append(f"{pad}  {key}:")
            lines.append(format_ast(value, indent + 2))
        else:
            lines.append(f"{pad}  {key}: {value}")
    return "\n".join(lines)


def compile_source(source: str, filename: str = "<stdin>", stage: str = "all"):
    all_errors = []

    print(f"\n{'='*60}")
    print(f"  Mini-C Compiler — {filename}")
    print(f"{'='*60}\n")

    run_lexer = stage in {'lexer', 'parser', 'semantic', 'ir', 'all'}
    run_parser = stage in {'parser', 'semantic', 'ir', 'all'}
    run_semantic = stage in {'semantic', 'ir', 'all'}
    run_ir = stage in {'ir', 'all'}

    # ── Stage 1: Lexical Analysis ──────────────────────────────
    tokens = []
    lex_errors = []
    if run_lexer:
        print("▶ Stage 1: Lexical Analysis")
        tokens, lex_errors = tokenize(source)
        all_errors.extend(lex_errors)

        tok_display = format_tokens(tokens)
        print(tok_display)

        if lex_errors:
            for e in lex_errors:
                print(f"  {e}")

        if stage == 'lexer':
            return tokens, None, None, None, all_errors
        
        # Stop compilation if lexical errors and user didn't explicitly request only lexer stage
        if lex_errors:
            return tokens, None, None, None, all_errors

    # ── Stage 2: Syntax Analysis (AST) ─────────────────────────
    ast = None
    if run_parser:
        print("\n▶ Stage 2: Syntax Analysis (Building AST)")
        parser = Parser(tokens)
        ast = parser.parse()
        all_errors.extend(parser.errors)

        if parser.errors:
            for e in parser.errors:
                print(f"  {e}")
        else:
            print("  ✓ AST constructed successfully")

        print("\n  AST:")
        print(format_ast(ast))

        if stage == 'parser':
            return tokens, ast, None, None, all_errors
        
        # Stop compilation if syntax errors and user didn't explicitly request only parser stage
        if parser.errors:
            return tokens, ast, None, None, all_errors

    # ── Stage 3: Semantic Analysis ─────────────────────────────
    analyzer = None
    if run_semantic:
        print("\n▶ Stage 3: Semantic Analysis + Symbol Table")
        analyzer = SemanticAnalyzer()
        analyzer.analyze(ast)
        all_errors.extend(analyzer.errors)

        sym_display = format_symbol_table(analyzer.sym_table.get_all())
        print(sym_display)

        if analyzer.errors:
            for e in analyzer.errors:
                print(f"  {e}")
        else:
            print("  ✓ Semantic analysis passed")

        if stage == 'semantic':
            return tokens, ast, analyzer.sym_table.get_all(), None, all_errors
        
        # Stop compilation if semantic errors and user didn't explicitly request only semantic stage
        if analyzer.errors:
            return tokens, ast, analyzer.sym_table.get_all(), None, all_errors

    # ── Stage 4: IR Generation (TAC / Quadruples) ─────────────
    ir_gen = None
    if run_ir:
        print("\n▶ Stage 4: Intermediate Representation (TAC — Quadruples)")
        ir_gen = IRGenerator()
        ir_gen.generate(ast)
        all_errors.extend(ir_gen.errors)

        quad_display = format_quads(ir_gen.quads)
        print(quad_display)

    # ── Summary ────────────────────────────────────────────────
    print()
    if all_errors:
        print(f"  ⚠  Compilation finished with {len(all_errors)} error(s):")
        for e in all_errors:
            print(f"     • {e}")
    else:
        print("  ✓  Compilation completed successfully — no errors.")

    symbols = analyzer.sym_table.get_all() if analyzer else []
    quads = ir_gen.quads if ir_gen else []
    return tokens, ast, symbols, quads, all_errors


def main():
    parser = argparse.ArgumentParser(description="Mini-C compiler pipeline")
    parser.add_argument("source_file", nargs="?", help="Mini-C source file")
    parser.add_argument(
        "--stage",
        choices=["lexer", "parser", "semantic", "ir", "all"],
        default="all",
        help="Run only up to the selected stage",
    )
    args = parser.parse_args()

    if not args.source_file:
        print("Usage: python compiler.py [--stage lexer|parser|semantic|ir|all] <source_file.mc>")
        print("\nRunning built-in demo program...\n")
        source = DEMO_SOURCE
        filename = "demo.mc"
    else:
        filename = args.source_file
        if not os.path.isfile(filename):
            print(f"Error: File '{filename}' not found.")
            sys.exit(1)
        with open(filename, encoding='utf-8') as f:
            source = f.read()

    tokens, ast, symbols, quads, errors = compile_source(source, filename, args.stage)
    symbols = symbols or []
    quads = quads or []

    # ── Write output file ──────────────────────────────────────
    base = os.path.splitext(filename)[0]
    txt_out = base + "_output.txt"
    html_out = base + "_report.html"

    # Import formatter components
    from output_fmt import format_tokens, format_symbol_table, format_quads
    with open(txt_out, 'w', encoding='utf-8') as f:
        # Read source again for text file
        if filename == "demo.mc":
            src = DEMO_SOURCE
        else:
            with open(filename, encoding='utf-8') as sf:
                src = sf.read()
        f.write(f"Mini-C Compiler Output\nSource: {filename}\n\n")
        f.write(format_tokens(tokens) + "\n\n")
        if ast is not None:
            f.write("AST\n")
            f.write(format_ast(ast) + "\n\n")
        if symbols:
            f.write(format_symbol_table(symbols) + "\n\n")
        if quads:
            f.write(format_quads(quads) + "\n")
        if errors:
            f.write("\nERRORS:\n")
            for e in errors:
                f.write(f"  {e}\n")
    print(f"\n  📄 Text output  → {txt_out}")

    # HTML report
    if filename == "demo.mc":
        src = DEMO_SOURCE
    else:
        with open(filename, encoding='utf-8') as sf:
            src = sf.read()

    html = build_html_report(src, tokens, symbols, quads, errors, os.path.basename(filename))
    with open(html_out, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"  🌐 HTML report  → {html_out}")


# ── Built-in Demo Program ──────────────────────────────────────────────────
DEMO_SOURCE = """\
int x;
int y = 5;
float z = 3.14;
int list[10];

x = y + 2;
z = z * 2.0;
list[0] = 42;

if (x > 4) {
    int result;
    result = x * y;
    print(result);
} else {
    print(x);
}

int i = 0;
while (i < 5) {
    list[i] = i * 2;
    i = i + 1;
}

for (int j = 0; j < 3; j = j + 1) {
    print(list[j]);
}

print("Done");
"""

if __name__ == '__main__':
    main()
