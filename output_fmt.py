"""
Output formatter: Produces the Symbol Table, TAC quadruples table, and HTML report.
"""


def format_symbol_table(symbols):
    lines = []
    lines.append("=" * 72)
    lines.append("SYMBOL TABLE")
    lines.append("=" * 72)
    header = f"{'#':<4} {'Name':<15} {'Type':<8} {'Kind':<10} {'Scope':<10} {'Size'}"
    lines.append(header)
    lines.append("-" * 72)
    for i, sym in enumerate(symbols, 1):
        size_str = str(sym.size) if sym.size is not None else '-'
        lines.append(
            f"{i:<4} {sym.name:<15} {sym.type_:<8} {sym.kind:<10} {sym.scope:<10} {size_str}"
        )
    lines.append("=" * 72)
    return "\n".join(lines)


def format_quads(quads):
    lines = []
    lines.append("=" * 72)
    lines.append("INTERMEDIATE REPRESENTATION — Three-Address Code (Quadruples)")
    lines.append("=" * 72)

    def quad_text(q):
        op = q.op
        a1 = q.arg1
        a2 = q.arg2
        res = q.result
        if op == 'decl':
            return f'decl {a2} {a1}' if a2 is not None else f'decl {a1}'
        if op == 'alloc_array':
            return f'decl_array {a1} {res}[{a2}]'
        if op == '=':
            return f'{res} = {a1}'
        if op == '[]=':
            return f'{res}[{a2}] = {a1}'
        if op == '[]':
            return f'{res} = {a1}[{a2}]'
        if op in {'+', '-', '*', '/', '<', '>', '<=', '>=', '==', '!='}:
            return f'{res} = {a1} {op} {a2}'
        if op == 'neg':
            return f'{res} = -{a1}'
        if op == 'if_false':
            return f'if {a1} == 0 goto ({res})'
        if op == 'goto':
            return f'goto ({res})'
        if op == 'param':
            return f'param {a1}'
        if op == 'call':
            return f'call {a1}, {a2}' if a2 is not None else f'call {a1}'
        return f'{op} {a1} {a2} {res}'.strip()

    # Numbered plain TAC listing
    lines.append("--- Three-Address Code (text) ---")
    for i, q in enumerate(quads):
        lines.append(f"{i}. {quad_text(q)}")
    lines.append("")

    header = f"{'#':<5} {'Op':<12} {'Arg1':<18} {'Arg2':<12} {'Result'}"
    lines.append(header)
    lines.append("-" * 72)
    for i, q in enumerate(quads):
        a1 = str(q.arg1) if q.arg1 is not None else '-'
        a2 = str(q.arg2) if q.arg2 is not None else '-'
        res = str(q.result) if q.result is not None else '-'
        lines.append(f"{i:<5} {q.op:<12} {a1:<18} {a2:<12} {res}")
    lines.append("=" * 72)
    return "\n".join(lines)


def format_tokens(tokens):
    lines = []
    lines.append("=" * 60)
    lines.append("TOKENS")
    lines.append("=" * 60)
    header = f"{'#':<5} {'Type':<15} {'Value':<25} {'Line'}"
    lines.append(header)
    lines.append("-" * 60)
    for i, tok in enumerate(tokens):
        if tok.type == 'EOF':
            break
        lines.append(f"{i:<5} {tok.type:<15} {tok.value!r:<25} {tok.line}")
    lines.append("=" * 60)
    return "\n".join(lines)


def build_html_report(source, tokens, symbols, quads, errors, source_name='source'):
    """Build a single self-contained HTML page with all compiler output."""

    def escape(value):
        return (str(value)
                .replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;'))

    def token_label(token_type):
        mapping = {
            'INT': ('INT', 'tok-kw'),
            'FLOAT': ('FLOAT', 'tok-kw'),
            'IF': ('IF', 'tok-kw'),
            'ELSE': ('ELSE', 'tok-kw'),
            'WHILE': ('WHILE', 'tok-kw'),
            'FOR': ('FOR', 'tok-kw'),
            'PRINT': ('PRINT', 'tok-kw'),
            'IDENT': ('ID', 'tok-id'),
            'INT_LIT': ('ICONST', 'tok-num'),
            'FLOAT_LIT': ('FCONST', 'tok-num'),
            'STRING_LIT': ('STRLIT', 'tok-str'),
            'ASSIGN': ('ASSIGN', 'tok-op'),
            'PLUS': ('PLUS', 'tok-op'),
            'MINUS': ('MINUS', 'tok-op'),
            'STAR': ('TIMES', 'tok-op'),
            'SLASH': ('DIV', 'tok-op'),
            'LT': ('LT', 'tok-op'),
            'GT': ('GT', 'tok-op'),
            'LEQ': ('LE', 'tok-op'),
            'GEQ': ('GE', 'tok-op'),
            'EQ': ('EQ', 'tok-op'),
            'NEQ': ('NEQ', 'tok-op'),
            'LPAREN': ('LPAREN', 'tok-punct'),
            'RPAREN': ('RPAREN', 'tok-punct'),
            'LBRACE': ('LBRACE', 'tok-punct'),
            'RBRACE': ('RBRACE', 'tok-punct'),
            'LBRACKET': ('LBRACKET', 'tok-punct'),
            'RBRACKET': ('RBRACKET', 'tok-punct'),
            'SEMICOLON': ('SEMICOLON', 'tok-punct'),
            'COMMA': ('COMMA', 'tok-punct'),
        }
        return mapping.get(token_type, (token_type, 'tok-punct'))

    def quad_class(op):
        if op in {'+', '-', '*', '/', 'neg'}:
            return 'op-arith'
        if op in {'<', '>', '<=', '>=', '==', '!='}:
            return 'op-rel'
        if op in {'if_false', 'goto'}:
            return 'op-ctrl'
        if op in {'param', 'call', '[]'}:
            return 'op-call'
        if op in {'=', '[]='}:
            return 'op-assign'
        if op in {'decl', 'alloc_array'}:
            return 'op-decl'
        return 'op-decl'

    def quad_text(q):
        op = q.op
        a1 = q.arg1
        a2 = q.arg2
        res = q.result
        if op == 'decl':
            return f'decl {a2} {a1}' if a2 is not None else f'decl {a1}'
        if op == 'alloc_array':
            return f'decl_array {a1} {res}[{a2}]'
        if op == '=':
            return f'{res} = {a1}'
        if op == '[]=':
            return f'{res}[{a2}] = {a1}'
        if op == '[]':
            return f'{res} = {a1}[{a2}]'
        if op in {'+', '-', '*', '/', '<', '>', '<=', '>=', '==', '!='}:
            return f'{res} = {a1} {op} {a2}'
        if op == 'neg':
            return f'{res} = -{a1}'
        if op == 'if_false':
            return f'if {a1} == 0 goto ({res})'
        if op == 'goto':
            return f'goto ({res})'
        if op == 'param':
            return f'param {a1}'
        if op == 'call':
            return f'call {a1}, {a2}' if a2 is not None else f'call {a1}'
        return f'{op} {a1} {a2} {res}'.strip()

    token_count = sum(1 for t in tokens if t.type != 'EOF')
    call_count = sum(1 for q in quads if q.op == 'call')
    error_count = len(errors)
    success = error_count == 0
    source_lines = []
    for line_number, line in enumerate(source.splitlines(), 1):
        source_lines.append(
            f'<div class="src-line"><span class="src-num">{line_number}</span><span class="src-text">{escape(line)}</span></div>'
        )

    tok_rows = []
    for token in tokens:
        if token.type == 'EOF':
            break
        label, badge_class = token_label(token.type)
        tok_rows.append(
            f'<tr><td><span class="badge {badge_class}">{escape(label)}</span></td>'
            f'<td class="mono">{escape(token.value)}</td><td class="center mono dim">{token.line}</td></tr>'
        )

    sym_rows = []
    for symbol in symbols:
        size_str = str(symbol.size) if symbol.size is not None else '—'
        type_class = 'type-float' if symbol.type_ == 'float' else 'type-int'
        kind_class = 'kind-array' if symbol.kind == 'array' else 'kind-variable'
        sym_rows.append(
            '<tr>'
            f'<td class="mono fw">{escape(symbol.name)}</td>'
            f'<td><span class="type-badge {type_class}">{escape(symbol.type_)}</span></td>'
            f'<td><span class="kind-badge {kind_class}">{escape(symbol.kind)}</span></td>'
            f'<td class="center mono">{escape(symbol.scope)}</td>'
            f'<td class="center mono">{escape(size_str)}</td>'
            f'<td class="center mono dim">{getattr(symbol, "line", "—")}</td>'
            '</tr>'
        )

    quad_rows = []
    tac_lines = []
    for index, quad in enumerate(quads):
        op_class = quad_class(quad.op)
        a1 = '—' if quad.arg1 is None else escape(quad.arg1)
        a2 = '—' if quad.arg2 is None else escape(quad.arg2)
        res = '—' if quad.result is None else escape(quad.result)
        quad_rows.append(
            f'<tr><td class="center mono dim">{index}</td>'
            f'<td><span class="op-badge {op_class}">{escape(quad.op)}</span></td>'
            f'<td class="mono">{a1}</td><td class="mono">{a2}</td><td class="mono fw">{res}</td></tr>'
        )
        tac_lines.append(
            f'<div class="tac-line"><span class="tac-num">{index}</span><span class="tac-text">{escape(quad_text(quad))}</span></div>'
        )

    if success:
        status_html = '<span class="status-badge status-ok">✓ Compilation Successful</span>'
        error_section = '<div class="success-box">✓ Compilation successful — no errors detected.</div>'
    else:
        status_html = f'<span class="status-badge status-err">✗ {error_count} Error(s) Detected</span>'
        error_items = ''.join(f'<li class="err-item">{escape(error)}</li>' for error in errors)
        error_section = f'<div class="error-box"><h3>⚠ Errors ({error_count})</h3><ul>{error_items}</ul></div>'

    if symbols:
        symbol_table_body = ''.join(sym_rows)
    else:
        symbol_table_body = '<tr><td colspan="6" style="text-align:center;color:var(--muted);padding:20px">No symbols — errors prevented analysis</td></tr>'

    if quads:
        quad_table_body = ''.join(quad_rows)
        tac_body = ''.join(tac_lines)
    else:
        quad_table_body = '<tr><td colspan="5" style="text-align:center;color:var(--muted);padding:20px">No IR generated — fix errors first</td></tr>'
        tac_body = '<span style="color:var(--muted)">No TAC generated — fix errors first</span>'

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Mini-C Compiler — report</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500;600&family=Syne:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>
:root {{
  --bg:#0a0e17; --surface:#111827; --surface2:#1a2232; --border:#1e2d42;
  --accent:#00d4ff; --purple:#7c3aed; --green:#10b981; --amber:#f59e0b; --red:#ef4444;
  --text:#e2e8f0; --muted:#64748b;
  --mono:'JetBrains Mono',monospace; --sans:'Syne',sans-serif;
}}
*{{margin:0;padding:0;box-sizing:border-box;}}
body{{background:var(--bg);color:var(--text);font-family:var(--sans);}}
.hero{{position:relative;padding:56px 48px 44px;border-bottom:1px solid var(--border);background:radial-gradient(ellipse 90% 60% at 50% -10%,rgba(0,212,255,.1) 0%,transparent 70%);}}
.hero-inner{{max-width:1320px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:16px;}}
.hero h1{{font-size:clamp(26px,3.5vw,44px);font-weight:800;letter-spacing:-.03em;background:linear-gradient(135deg,var(--accent),#a78bfa);-webkit-background-clip:text;-webkit-text-fill-color:transparent;}}
.hero .sub{{margin-top:6px;font-family:var(--mono);font-size:12px;color:var(--muted);letter-spacing:.05em;}}
.hero .sub span{{color:var(--accent);}}
.status-badge{{font-family:var(--mono);font-size:12px;padding:8px 18px;border-radius:100px;font-weight:600;}}
.status-ok{{background:rgba(16,185,129,.12);color:var(--green);border:1px solid rgba(16,185,129,.3);}}
.status-err{{background:rgba(239,68,68,.12);color:var(--red);border:1px solid rgba(239,68,68,.3);}}
.nav{{position:sticky;top:0;z-index:99;background:rgba(10,14,23,.96);backdrop-filter:blur(14px);border-bottom:1px solid var(--border);padding:0 48px;}}
.nav-inner{{max-width:1320px;margin:0 auto;display:flex;overflow-x:auto;}}
.nav a{{display:flex;align-items:center;gap:7px;padding:15px 18px;color:var(--muted);text-decoration:none;font-size:12px;font-weight:600;letter-spacing:.04em;border-bottom:2px solid transparent;white-space:nowrap;transition:.15s;}}
.nav a:hover{{color:var(--text);}}
.nav a.active{{color:var(--accent);border-color:var(--accent);}}
.nav-pill{{background:var(--surface2);color:var(--muted);font-family:var(--mono);font-size:10px;padding:2px 7px;border-radius:100px;}}
.main{{max-width:1320px;margin:0 auto;padding:44px 48px;}}
.section{{margin-bottom:56px;scroll-margin-top:56px;}}
.section-header{{display:flex;align-items:baseline;gap:14px;margin-bottom:22px;padding-bottom:14px;border-bottom:1px solid var(--border);}}
.s-num{{font-family:var(--mono);font-size:11px;color:var(--accent);font-weight:600;letter-spacing:.1em;}}
.s-title{{font-size:20px;font-weight:700;letter-spacing:-.02em;}}
.s-desc{{font-size:12px;color:var(--muted);margin-left:auto;font-family:var(--mono);}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin-bottom:44px;}}
.stat{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:18px 22px;position:relative;overflow:hidden;}}
.stat::after{{content:'';position:absolute;top:0;left:0;right:0;height:2px;}}
.c1::after{{background:var(--accent);}} .c2::after{{background:var(--purple);}} .c3::after{{background:var(--green);}} .c4::after{{background:var(--amber);}} .c5::after{{background:var(--red);}}
.stat-n{{font-family:var(--mono);font-size:34px;font-weight:700;line-height:1;margin-bottom:5px;}}
.stat-l{{font-size:11px;color:var(--muted);font-weight:600;letter-spacing:.05em;text-transform:uppercase;}}
.c1 .stat-n{{color:var(--accent);}} .c2 .stat-n{{color:#a78bfa;}} .c3 .stat-n{{color:var(--green);}} .c4 .stat-n{{color:var(--amber);}} .c5 .stat-n{{color:var(--red);}}
.src-viewer{{background:#060c16;border:1px solid var(--border);border-radius:10px;overflow:auto;max-height:380px;padding:18px 0;font-family:var(--mono);font-size:12.5px;line-height:1.75;}}
.src-line{{display:flex;}} .src-line:hover{{background:rgba(255,255,255,.025);}}
.src-num{{min-width:44px;padding:0 14px;color:var(--muted);user-select:none;text-align:right;border-right:1px solid var(--border);margin-right:14px;}}
.src-text{{color:#a8d8f0;white-space:pre;}}
.card{{background:var(--surface);border:1px solid var(--border);border-radius:10px;overflow:hidden;}}
.table-wrap{{overflow-x:auto;}}
table{{width:100%;border-collapse:collapse;font-family:var(--mono);font-size:12.5px;}}
thead tr{{background:var(--surface2);border-bottom:1px solid var(--border);}}
th{{padding:11px 15px;text-align:left;font-size:10px;font-weight:600;letter-spacing:.1em;color:var(--muted);text-transform:uppercase;}}
td{{padding:9px 15px;border-bottom:1px solid rgba(30,45,66,.5);vertical-align:middle;}}
tr:last-child td{{border-bottom:none;}}
tr:hover td{{background:rgba(255,255,255,.018);}}
.mono{{font-family:var(--mono);}} .fw{{font-weight:600;color:#e2e8f0;}}
.center{{text-align:center;}} .dim{{color:var(--muted);}} .dash{{color:var(--border);}}
.badge{{display:inline-block;padding:2px 9px;border-radius:100px;font-size:11px;font-weight:600;font-family:var(--mono);}}
.tok-kw{{background:rgba(124,58,237,.18);color:#a78bfa;border:1px solid rgba(124,58,237,.28);}}
.tok-id{{background:rgba(0,212,255,.1); color:var(--accent);border:1px solid rgba(0,212,255,.2);}}
.tok-num{{background:rgba(245,158,11,.13);color:var(--amber);border:1px solid rgba(245,158,11,.23);}}
.tok-str{{background:rgba(16,185,129,.12);color:var(--green);border:1px solid rgba(16,185,129,.22);}}
.tok-op{{background:rgba(239,68,68,.1); color:#f87171;border:1px solid rgba(239,68,68,.2);}}
.tok-punct{{background:rgba(100,116,139,.12);color:var(--muted);border:1px solid rgba(100,116,139,.2);}}
.type-badge{{display:inline-block;padding:2px 9px;border-radius:4px;font-size:11px;font-weight:600;font-family:var(--mono);}}
.type-int{{background:rgba(0,212,255,.1);color:var(--accent);}}
.type-float{{background:rgba(245,158,11,.13);color:var(--amber);}}
.kind-badge{{display:inline-block;padding:2px 9px;border-radius:4px;font-size:11px;font-family:var(--mono);}}
.kind-variable{{background:rgba(16,185,129,.1);color:var(--green);}}
.kind-array{{background:rgba(239,68,68,.1);color:#f87171;}}
.op-badge{{display:inline-block;padding:3px 9px;border-radius:4px;font-size:11.5px;font-weight:700;font-family:var(--mono);}}
.op-arith{{background:rgba(245,158,11,.13);color:var(--amber);}}
.op-rel{{background:rgba(124,58,237,.18);color:#a78bfa;}}
.op-ctrl{{background:rgba(239,68,68,.12);color:#f87171;}}
.op-call{{background:rgba(0,212,255,.1); color:var(--accent);}}
.op-assign{{background:rgba(16,185,129,.12);color:var(--green);}}
.op-decl{{background:rgba(100,116,139,.15);color:var(--muted);}}
.tac-block{{background:#060c16;border:1px solid var(--border);border-radius:10px;padding:22px;font-family:var(--mono);font-size:12.5px;line-height:1.9;overflow-x:auto;max-height:580px;overflow-y:auto;}}
.tac-line{{display:flex;align-items:baseline;gap:14px;border-radius:3px;}}
.tac-line:hover{{background:rgba(255,255,255,.022);}}
.tac-num{{min-width:34px;text-align:right;color:var(--muted);font-size:11px;user-select:none;}}
.tac-text{{color:#c8e6ff;white-space:pre;}}
.error-box{{background:rgba(239,68,68,.07);border:1px solid rgba(239,68,68,.22);border-radius:10px;padding:22px;}}
.error-box h3{{color:#f87171;margin-bottom:12px;font-size:14px;}}
.err-item{{font-family:var(--mono);font-size:12.5px;color:#fca5a5;padding:6px 0;border-bottom:1px solid rgba(239,68,68,.08);list-style:none;}}
.err-item::before{{content:'→ ';color:var(--red);}}
.success-box{{background:rgba(16,185,129,.07);border:1px solid rgba(16,185,129,.22);border-radius:10px;padding:18px 22px;font-family:var(--mono);color:var(--green);font-size:13px;}}
footer{{text-align:center;padding:36px;border-top:1px solid var(--border);font-size:11px;color:var(--muted);font-family:var(--mono);}}
@media(max-width:640px){{.hero,.main,.nav{{padding-left:20px;padding-right:20px;}}}}
</style>
</head>
<body>

<div class="hero">
  <div class="hero-inner">
    <div>
      <h1>Mini-C Compiler</h1>
      <div class="sub">CSC301A &nbsp;·&nbsp; <span>{escape(source_name)}</span> &nbsp;·&nbsp; Ramaiah University of Applied Sciences</div>
    </div>
    {status_html}
  </div>
</div>

<nav class="nav">
  <div class="nav-inner">
    <a href="#source">Source</a>
    <a href="#tokens">Lexical Analysis <span class="nav-pill">{token_count}</span></a>
    <a href="#symtable">Symbol Table <span class="nav-pill">{len(symbols)}</span></a>
    <a href="#quads">Quadruples <span class="nav-pill">{len(quads)}</span></a>
    <a href="#tac">Three-Address Code</a>
    <a href="#errors">Errors <span class="nav-pill">{error_count}</span></a>
  </div>
</nav>

<main class="main">

<div class="stats">
  <div class="stat c1"><div class="stat-n">{token_count}</div><div class="stat-l">Tokens</div></div>
  <div class="stat c2"><div class="stat-n">{len(symbols)}</div><div class="stat-l">Symbols</div></div>
  <div class="stat c3"><div class="stat-n">{len(quads)}</div><div class="stat-l">IR Instructions</div></div>
  <div class="stat c4"><div class="stat-n">{call_count}</div><div class="stat-l">Function Calls</div></div>
  <div class="stat c5"><div class="stat-n">{error_count}</div><div class="stat-l">Errors</div></div>
</div>

<section id="source" class="section">
  <div class="section-header">
    <span class="s-num">STAGE 0</span>
    <span class="s-title">Source Code</span>
    <span class="s-desc">{escape(source_name)}</span>
  </div>
  <div class="src-viewer">{''.join(source_lines)}</div>
</section>

<section id="tokens" class="section">
  <div class="section-header">
    <span class="s-num">STAGE 1</span>
    <span class="s-title">Lexical Analysis — Token Stream</span>
    <span class="s-desc">{token_count} tokens identified</span>
  </div>
  <div class="card"><div class="table-wrap">
    <table>
      <thead><tr><th>Token Type</th><th>Value</th><th style="text-align:center">Line</th></tr></thead>
      <tbody>{''.join(tok_rows)}</tbody>
    </table>
  </div></div>
</section>

<section id="symtable" class="section">
  <div class="section-header">
    <span class="s-num">STAGE 3</span>
    <span class="s-title">Semantic Analysis — Symbol Table</span>
    <span class="s-desc">{len(symbols)} entries · type checked</span>
  </div>
  <div class="card"><div class="table-wrap">
    <table>
      <thead><tr><th>Name</th><th>Type</th><th>Kind</th><th style="text-align:center">Scope</th><th style="text-align:center">Size</th><th style="text-align:center">Line</th></tr></thead>
      <tbody>{symbol_table_body}</tbody>
    </table>
  </div></div>
</section>

<section id="quads" class="section">
  <div class="section-header">
    <span class="s-num">STAGE 4</span>
    <span class="s-title">Intermediate Representation — Quadruples</span>
    <span class="s-desc">{len(quads)} entries · (op, arg1, arg2, result)</span>
  </div>
  <div class="card"><div class="table-wrap">
    <table>
      <thead><tr><th style="text-align:center">#</th><th>Op</th><th>Arg1</th><th>Arg2</th><th>Result</th></tr></thead>
      <tbody>{quad_table_body}</tbody>
    </table>
  </div></div>
</section>

<section id="tac" class="section">
  <div class="section-header">
    <span class="s-num">STAGE 4</span>
    <span class="s-title">Three-Address Code</span>
    <span class="s-desc">instruction-index targets · no labels</span>
  </div>
  <div class="tac-block">{tac_body}</div>
</section>

<section id="errors" class="section">
  <div class="section-header">
    <span class="s-num">DIAGNOSTICS</span>
    <span class="s-title">Error Report</span>
  </div>
  {error_section}
</section>

</main>

<footer>Mini-C Compiler &nbsp;·&nbsp; CSC301A Compilers &nbsp;·&nbsp; Ramaiah University of Applied Sciences &nbsp;·&nbsp; Built with Python PLY (Lex + Yacc)</footer>

<script>
const secs = document.querySelectorAll('section[id]');
const links = document.querySelectorAll('.nav a');
window.addEventListener('scroll', () => {{
  let cur = '';
  secs.forEach(s => {{ if (window.scrollY >= s.offsetTop - 80) cur = s.id; }});
  links.forEach(a => a.classList.toggle('active', a.getAttribute('href') === '#'+cur));
}}, {{passive:true}});
</script>
</body>
</html>"""
    return html
