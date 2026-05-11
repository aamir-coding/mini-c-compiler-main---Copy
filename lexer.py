"""
Lexer (Stage 1): Tokenizes Mini-C source code into a list of tokens.
"""

import re

# Token types
TT = {
    'INT': 'INT', 'FLOAT': 'FLOAT', 'IF': 'IF', 'ELSE': 'ELSE',
    'WHILE': 'WHILE', 'FOR': 'FOR', 'PRINT': 'PRINT',
    'IDENT': 'IDENT', 'INT_LIT': 'INT_LIT', 'FLOAT_LIT': 'FLOAT_LIT',
    'STRING_LIT': 'STRING_LIT',
    'PLUS': 'PLUS', 'MINUS': 'MINUS', 'STAR': 'STAR', 'SLASH': 'SLASH',
    'EQ': 'EQ', 'NEQ': 'NEQ', 'LT': 'LT', 'GT': 'GT',
    'LEQ': 'LEQ', 'GEQ': 'GEQ',
    'ASSIGN': 'ASSIGN',
    'LPAREN': 'LPAREN', 'RPAREN': 'RPAREN',
    'LBRACE': 'LBRACE', 'RBRACE': 'RBRACE',
    'LBRACKET': 'LBRACKET', 'RBRACKET': 'RBRACKET',
    'SEMICOLON': 'SEMICOLON', 'COMMA': 'COMMA',
    'EOF': 'EOF',
}

KEYWORDS = {'int': 'INT', 'float': 'FLOAT', 'if': 'IF', 'else': 'ELSE',
            'while': 'WHILE', 'for': 'FOR', 'print': 'PRINT'}

TOKEN_PATTERNS = [
    ('FLOAT_LIT',   r'\d+\.\d+'),
    ('INT_LIT',     r'\d+'),
    ('STRING_LIT',  r'"[^"]*"'),
    ('LEQ',         r'<='),
    ('GEQ',         r'>='),
    ('EQ',          r'=='),
    ('NEQ',         r'!='),
    ('ASSIGN',      r'='),
    ('LT',          r'<'),
    ('GT',          r'>'),
    ('PLUS',        r'\+'),
    ('MINUS',       r'-'),
    ('STAR',        r'\*'),
    ('SLASH',       r'/'),
    ('LPAREN',      r'\('),
    ('RPAREN',      r'\)'),
    ('LBRACE',      r'\{'),
    ('RBRACE',      r'\}'),
    ('LBRACKET',    r'\['),
    ('RBRACKET',    r'\]'),
    ('SEMICOLON',   r';'),
    ('COMMA',       r','),
    ('IDENT',       r'[a-zA-Z_]\w*'),
    ('SKIP',        r'[ \t\r\n]+'),
    ('COMMENT',     r'//[^\n]*'),
    ('MISMATCH',    r'.'),
]

master_pattern = re.compile('|'.join(f'(?P<{n}>{p})' for n, p in TOKEN_PATTERNS))


class Token:
    def __init__(self, type_, value, line):
        self.type = type_
        self.value = value
        self.line = line

    def __repr__(self):
        return f'Token({self.type}, {self.value!r}, line={self.line})'


def tokenize(source: str):
    tokens = []
    errors = []
    line = 1

    for mo in master_pattern.finditer(source):
        kind = mo.lastgroup
        value = mo.group()
        if kind == 'SKIP':
            line += value.count('\n')
            continue
        elif kind == 'COMMENT':
            continue
        elif kind == 'MISMATCH':
            errors.append(f"Lexical Error (line {line}): Invalid symbol '{value}'")
            continue
        elif kind == 'IDENT':
            kind = KEYWORDS.get(value, 'IDENT')
        tokens.append(Token(kind, value, line))

    tokens.append(Token('EOF', '', line))
    return tokens, errors
