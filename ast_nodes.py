"""
AST Node definitions for Mini-C.
"""

class Node:
    pass

class Program(Node):
    def __init__(self, stmts):
        self.stmts = stmts

class VarDecl(Node):
    def __init__(self, type_, name, init=None, line=None):
        self.type_ = type_
        self.name = name
        self.init = init
        self.line = line

class ArrayDecl(Node):
    def __init__(self, type_, name, size, line=None):
        self.type_ = type_
        self.name = name
        self.size = size
        self.line = line

class Assign(Node):
    def __init__(self, name, expr, index=None, line=None):
        self.name = name
        self.expr = expr
        self.index = index   # for array element assign
        self.line = line

class If(Node):
    def __init__(self, cond, then_body, else_body=None, line=None):
        self.cond = cond
        self.then_body = then_body
        self.else_body = else_body
        self.line = line

class While(Node):
    def __init__(self, cond, body, line=None):
        self.cond = cond
        self.body = body
        self.line = line

class For(Node):
    def __init__(self, init, cond, update, body, line=None):
        self.init = init
        self.cond = cond
        self.update = update
        self.body = body
        self.line = line

class Print(Node):
    def __init__(self, args, line=None):
        self.args = args
        self.line = line

class Block(Node):
    def __init__(self, stmts):
        self.stmts = stmts

# Expressions
class BinOp(Node):
    def __init__(self, op, left, right):
        self.op = op
        self.left = left
        self.right = right

class UnaryOp(Node):
    def __init__(self, op, operand):
        self.op = op
        self.operand = operand

class Var(Node):
    def __init__(self, name, index=None):
        self.name = name
        self.index = index   # array subscript expression

class IntLit(Node):
    def __init__(self, value):
        self.value = value

class FloatLit(Node):
    def __init__(self, value):
        self.value = value

class StringLit(Node):
    def __init__(self, value):
        self.value = value
