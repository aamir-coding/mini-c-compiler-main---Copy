"""
Parser (Stage 2): Builds an Abstract Syntax Tree from the token stream.
Grammar:
  program       -> stmt*
  stmt          -> var_decl | array_decl | assign | if_stmt | while_stmt
                 | for_stmt | print_stmt | block
  var_decl      -> ('int'|'float') IDENT ['=' expr] ';'
  array_decl    -> 'int' IDENT '[' INT_LIT ']' ';'
  assign        -> IDENT ('[' expr ']')? '=' expr ';'
  if_stmt       -> 'if' '(' expr ')' block ['else' block]
  while_stmt    -> 'while' '(' expr ')' block
  for_stmt      -> 'for' '(' (var_decl|assign) expr ';' assign_no_semi ')' block
  print_stmt    -> 'print' '(' arg (',' arg)* ')' ';'
  block         -> '{' stmt* '}'
  expr          -> comparison
  comparison    -> addition (relop addition)?
  addition      -> term (('+' | '-') term)*
  term          -> unary (('*' | '/') unary)*
  unary         -> '-' unary | primary
  primary       -> INT_LIT | FLOAT_LIT | STRING_LIT | IDENT('[' expr ']')? | '(' expr ')'
"""

from ast_nodes import *


class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.errors = []

    def current(self):
        return self.tokens[self.pos]

    def peek(self, offset=1):
        idx = self.pos + offset
        return self.tokens[idx] if idx < len(self.tokens) else self.tokens[-1]

    def consume(self, type_=None):
        tok = self.tokens[self.pos]
        if type_ and tok.type != type_:
            raise ParseError(
                f"Syntax Error (line {tok.line}): Expected '{type_}', got '{tok.type}' ('{tok.value}')"
            )
        self.pos += 1
        return tok

    def match(self, *types):
        return self.current().type in types

    def parse(self):
        stmts = []
        while not self.match('EOF'):
            try:
                stmts.append(self.parse_stmt())
            except ParseError as e:
                self.errors.append(str(e))
                # Panic mode: skip to next semicolon or brace
                while not self.match('SEMICOLON', 'RBRACE', 'EOF'):
                    self.pos += 1
                if self.match('SEMICOLON'):
                    self.pos += 1
        return Program(stmts)

    def parse_stmt(self):
        tok = self.current()

        if self.match('INT', 'FLOAT'):
            # Could be var decl or array decl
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
            raise ParseError(
                f"Syntax Error (line {tok.line}): Unexpected token '{tok.value}'"
            )

    def parse_var_decl_rest(self, type_tok, name_tok):
        init = None
        if self.match('ASSIGN'):
            self.consume('ASSIGN')
            init = self.parse_expr()
        self.consume('SEMICOLON')
        return VarDecl(type_tok.value, name_tok.value, init, line=type_tok.line)

    def parse_array_decl_rest(self, type_tok, name_tok):
        self.consume('LBRACKET')
        size_tok = self.consume('INT_LIT')
        self.consume('RBRACKET')
        self.consume('SEMICOLON')
        return ArrayDecl(type_tok.value, name_tok.value, int(size_tok.value), line=type_tok.line)

    def parse_assign_stmt(self):
        name_tok = self.consume('IDENT')
        index = None
        if self.match('LBRACKET'):
            self.consume('LBRACKET')
            index = self.parse_expr()
            self.consume('RBRACKET')
        self.consume('ASSIGN')
        expr = self.parse_expr()
        self.consume('SEMICOLON')
        return Assign(name_tok.value, expr, index, line=name_tok.line)

    def parse_assign_no_semi(self):
        """Assignment without trailing semicolon (used in for-loop update)."""
        name_tok = self.consume('IDENT')
        index = None
        if self.match('LBRACKET'):
            self.consume('LBRACKET')
            index = self.parse_expr()
            self.consume('RBRACKET')
        self.consume('ASSIGN')
        expr = self.parse_expr()
        return Assign(name_tok.value, expr, index, line=name_tok.line)

    def parse_if(self):
        line = self.current().line
        self.consume('IF')
        self.consume('LPAREN')
        cond = self.parse_expr()
        self.consume('RPAREN')
        then_body = self.parse_block()
        else_body = None
        if self.match('ELSE'):
            self.consume('ELSE')
            else_body = self.parse_block()
        return If(cond, then_body, else_body, line=line)

    def parse_while(self):
        line = self.current().line
        self.consume('WHILE')
        self.consume('LPAREN')
        cond = self.parse_expr()
        self.consume('RPAREN')
        body = self.parse_block()
        return While(cond, body, line=line)

    def parse_for(self):
        line = self.current().line
        self.consume('FOR')
        self.consume('LPAREN')

        # init: var_decl or assign
        if self.match('INT', 'FLOAT'):
            type_tok = self.consume()
            name_tok = self.consume('IDENT')
            init = self.parse_var_decl_rest(type_tok, name_tok)
        else:
            init = self.parse_assign_stmt()

        cond = self.parse_expr()
        self.consume('SEMICOLON')
        update = self.parse_assign_no_semi()
        self.consume('RPAREN')
        body = self.parse_block()
        return For(init, cond, update, body, line=line)

    def parse_print(self):
        line = self.current().line
        self.consume('PRINT')
        self.consume('LPAREN')
        args = [self.parse_expr()]
        while self.match('COMMA'):
            self.consume('COMMA')
            args.append(self.parse_expr())
        self.consume('RPAREN')
        self.consume('SEMICOLON')
        return Print(args, line=line)

    def parse_block(self):
        self.consume('LBRACE')
        stmts = []
        while not self.match('RBRACE', 'EOF'):
            try:
                stmts.append(self.parse_stmt())
            except ParseError as e:
                self.errors.append(str(e))
                while not self.match('SEMICOLON', 'RBRACE', 'EOF'):
                    self.pos += 1
                if self.match('SEMICOLON'):
                    self.pos += 1
        self.consume('RBRACE')
        return Block(stmts)

    # Expression parsing (recursive descent)
    def parse_expr(self):
        return self.parse_comparison()

    def parse_comparison(self):
        left = self.parse_addition()
        if self.match('LT', 'GT', 'LEQ', 'GEQ', 'EQ', 'NEQ'):
            op_tok = self.consume()
            right = self.parse_addition()
            return BinOp(op_tok.value, left, right)
        return left

    def parse_addition(self):
        node = self.parse_term()
        while self.match('PLUS', 'MINUS'):
            op_tok = self.consume()
            node = BinOp(op_tok.value, node, self.parse_term())
        return node

    def parse_term(self):
        node = self.parse_unary()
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
        tok = self.current()

        if self.match('INT_LIT'):
            self.consume()
            return IntLit(int(tok.value))

        elif self.match('FLOAT_LIT'):
            self.consume()
            return FloatLit(float(tok.value))

        elif self.match('STRING_LIT'):
            self.consume()
            return StringLit(tok.value[1:-1])  # strip quotes

        elif self.match('IDENT'):
            self.consume()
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
            raise ParseError(
                f"Syntax Error (line {tok.line}): Unexpected token '{tok.value}' in expression"
            )
