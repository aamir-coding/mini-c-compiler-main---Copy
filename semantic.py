"""
Semantic Analyzer (Stage 3):
  - Maintains a Symbol Table (scoped)
  - Performs type checking
  - Annotates AST nodes with types
"""

from ast_nodes import *


class Symbol:
    def __init__(self, name, type_, kind, scope, size=None, line=None):
        self.name = name
        self.type_ = type_   # 'int' | 'float' | 'string'
        self.kind = kind     # 'variable' | 'array'
        self.scope = scope
        self.size = size     # for arrays
        self.line = line

    def __repr__(self):
        s = f"Symbol(name={self.name!r}, type={self.type_!r}, kind={self.kind!r}, scope={self.scope!r}"
        if self.size is not None:
            s += f", size={self.size}"
        return s + ")"


class SymbolTable:
    def __init__(self):
        self.scopes = [{}]   # stack of dicts
        self.all_symbols = []  # flat list for reporting

    def enter_scope(self):
        self.scopes.append({})

    def exit_scope(self):
        self.scopes.pop()

    def current_scope_name(self):
        return 'global' if len(self.scopes) == 1 else 'local'

    def declare(self, symbol: Symbol):
        current = self.scopes[-1]
        if symbol.name in current:
            return False  # already declared
        current[symbol.name] = symbol
        self.all_symbols.append(symbol)
        return True

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

    def get_all(self):
        return self.all_symbols


class SemanticError(Exception):
    pass


class SemanticAnalyzer:
    def __init__(self):
        self.sym_table = SymbolTable()
        self.errors = []

    def analyze(self, node):
        return self._visit(node)

    def _visit(self, node):
        method = '_visit_' + type(node).__name__
        visitor = getattr(self, method, self._generic_visit)
        return visitor(node)

    def _generic_visit(self, node):
        return None

    def _visit_Program(self, node):
        for stmt in node.stmts:
            self._visit(stmt)

    def _visit_VarDecl(self, node):
        init_type = None
        if node.init:
            init_type = self._visit(node.init)

        declared_type = 'float' if node.type_ == 'float' else 'int'

        if init_type and init_type != 'string':
            # Allow int -> float promotion
            if declared_type == 'float' and init_type == 'int':
                pass  # allowed
            elif declared_type != init_type:
                self.errors.append(
                    f"Semantic Error (line {node.line}): Type mismatch — cannot assign '{init_type}' to '{declared_type}' variable '{node.name}'"
                )

        sym = Symbol(node.name, declared_type, 'variable', self.sym_table.current_scope_name(), line=node.line)
        if not self.sym_table.declare(sym):
            self.errors.append(
                f"Semantic Error (line {node.line}): Variable '{node.name}' already declared in this scope"
            )

    def _visit_ArrayDecl(self, node):
        sym = Symbol(node.name, 'int', 'array', self.sym_table.current_scope_name(), size=node.size, line=node.line)
        if not self.sym_table.declare(sym):
            self.errors.append(
                f"Semantic Error (line {node.line}): Array '{node.name}' already declared in this scope"
            )

    def _visit_Assign(self, node):
        sym = self.sym_table.lookup(node.name)
        if sym is None:
            self.errors.append(
                f"Semantic Error (line {node.line}): Undeclared variable '{node.name}'"
            )
            return

        if node.index is not None:
            if sym.kind != 'array':
                self.errors.append(
                    f"Semantic Error (line {node.line}): '{node.name}' is not an array"
                )
            idx_type = self._visit(node.index)
            if idx_type and idx_type != 'int':
                self.errors.append(
                    f"Semantic Error (line {node.line}): Array index must be 'int', got '{idx_type}'"
                )

        expr_type = self._visit(node.expr)
        if expr_type and sym.type_ != 'string':
            if sym.type_ == 'float' and expr_type == 'int':
                pass  # promotion ok
            elif expr_type != sym.type_ and expr_type != 'string':
                self.errors.append(
                    f"Semantic Error (line {node.line}): Type mismatch — cannot assign '{expr_type}' to '{sym.type_}'"
                )

    def _visit_If(self, node):
        self._visit(node.cond)
        self.sym_table.enter_scope()
        self._visit(node.then_body)
        self.sym_table.exit_scope()
        if node.else_body:
            self.sym_table.enter_scope()
            self._visit(node.else_body)
            self.sym_table.exit_scope()

    def _visit_While(self, node):
        self._visit(node.cond)
        self.sym_table.enter_scope()
        self._visit(node.body)
        self.sym_table.exit_scope()

    def _visit_For(self, node):
        self.sym_table.enter_scope()
        self._visit(node.init)
        self._visit(node.cond)
        self._visit(node.update)
        self._visit(node.body)
        self.sym_table.exit_scope()

    def _visit_Print(self, node):
        for arg in node.args:
            self._visit(arg)

    def _visit_Block(self, node):
        for stmt in node.stmts:
            self._visit(stmt)

    # Expressions — return type strings
    def _visit_BinOp(self, node):
        lt = self._visit(node.left)
        rt = self._visit(node.right)
        if lt == 'float' or rt == 'float':
            node._type = 'float'
            return 'float'
        node._type = lt or 'int'
        return node._type

    def _visit_UnaryOp(self, node):
        t = self._visit(node.operand)
        node._type = t
        return t

    def _visit_Var(self, node):
        sym = self.sym_table.lookup(node.name)
        if sym is None:
            self.errors.append(f"Semantic Error: Undeclared variable '{node.name}'")
            return 'int'
        if node.index is not None:
            if sym.kind != 'array':
                self.errors.append(f"Semantic Error: '{node.name}' is not an array")
            idx_type = self._visit(node.index)
            if idx_type and idx_type != 'int':
                self.errors.append(f"Semantic Error: Array index must be int, got '{idx_type}'")
        node._type = sym.type_
        return sym.type_

    def _visit_IntLit(self, node):
        node._type = 'int'
        return 'int'

    def _visit_FloatLit(self, node):
        node._type = 'float'
        return 'float'

    def _visit_StringLit(self, node):
        node._type = 'string'
        return 'string'
