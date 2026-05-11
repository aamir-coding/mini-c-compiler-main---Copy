"""
IR Generator (Stage 4): Generates Three-Address Code represented as Quadruples.
Format: (op, arg1, arg2, result)
No labels are used. Control flow is represented via conditional/unconditional jump
quadruples referencing instruction indices.
"""

from ast_nodes import *


class Quad:
    """A single Three-Address Code quadruple: (op, arg1, arg2, result)."""
    def __init__(self, op, arg1=None, arg2=None, result=None):
        self.op = op
        self.arg1 = arg1
        self.arg2 = arg2
        self.result = result

    def __repr__(self):
        return f"({self.op}, {self.arg1}, {self.arg2}, {self.result})"


class IRGenerator:
    def __init__(self):
        self.quads = []       # list of Quad
        self.temp_count = 0
        self.errors = []

    def new_temp(self):
        t = f"t{self.temp_count}"
        self.temp_count += 1
        return t

    def emit(self, op, arg1=None, arg2=None, result=None):
        q = Quad(op, arg1, arg2, result)
        self.quads.append(q)
        return len(self.quads) - 1   # index of this quad

    def backpatch(self, idx, target):
        """Fill in the jump target for quad at index idx."""
        self.quads[idx].result = target

    def generate(self, node):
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

    def _visit_Block(self, node):
        for stmt in node.stmts:
            self._visit(stmt)

    # ── Declarations ──────────────────────────────────────────────
    def _visit_VarDecl(self, node):
        if node.init:
            val = self._visit_expr(node.init)
            self.emit('=', val, None, node.name)

    def _visit_ArrayDecl(self, node):
        self.emit('alloc_array', node.type_, node.size, node.name)

    # ── Assignment ────────────────────────────────────────────────
    def _visit_Assign(self, node):
        val = self._visit_expr(node.expr)
        if node.index is not None:
            idx = self._visit_expr(node.index)
            self.emit('[]=', val, idx, node.name)   # node.name[idx] = val
        else:
            self.emit('=', val, None, node.name)

    # ── Control Flow ──────────────────────────────────────────────
    def _visit_If(self, node):
        cond = self._visit_expr(node.cond)
        # Conditional jump: if cond == 0 jump to else/end
        jf_idx = self.emit('if_false', cond, None, None)   # backpatch later

        self._visit(node.then_body)

        if node.else_body:
            jmp_idx = self.emit('goto', None, None, None)  # jump over else
            else_start = len(self.quads)
            self.backpatch(jf_idx, else_start)
            self._visit(node.else_body)
            end = len(self.quads)
            self.backpatch(jmp_idx, end)
        else:
            end = len(self.quads)
            self.backpatch(jf_idx, end)

    def _visit_While(self, node):
        loop_start = len(self.quads)
        cond = self._visit_expr(node.cond)
        jf_idx = self.emit('if_false', cond, None, None)
        self._visit(node.body)
        self.emit('goto', None, None, loop_start)
        loop_end = len(self.quads)
        self.backpatch(jf_idx, loop_end)

    def _visit_For(self, node):
        self._visit(node.init)
        loop_start = len(self.quads)
        cond = self._visit_expr(node.cond)
        jf_idx = self.emit('if_false', cond, None, None)
        self._visit(node.body)
        self._visit(node.update)
        self.emit('goto', None, None, loop_start)
        loop_end = len(self.quads)
        self.backpatch(jf_idx, loop_end)

    # ── Print / Function Call ─────────────────────────────────────
    def _visit_Print(self, node):
        args = []
        for arg in node.args:
            val = self._visit_expr(arg)
            args.append(val)
        for val in args:
            self.emit('param', val, None, None)
        self.emit('call', 'printf', len(args), None)

    # ── Expression evaluation — returns place (temp or literal) ───
    def _visit_expr(self, node):
        method = '_expr_' + type(node).__name__
        visitor = getattr(self, method, None)
        if visitor:
            return visitor(node)
        return self._visit(node)

    def _expr_IntLit(self, node):
        return str(node.value)

    def _expr_FloatLit(self, node):
        return str(node.value)

    def _expr_StringLit(self, node):
        return f'"{node.value}"'

    def _expr_Var(self, node):
        if node.index is not None:
            idx = self._visit_expr(node.index)
            t = self.new_temp()
            self.emit('[]', node.name, idx, t)   # t = node.name[idx]
            return t
        return node.name

    def _expr_BinOp(self, node):
        l = self._visit_expr(node.left)
        r = self._visit_expr(node.right)
        t = self.new_temp()
        self.emit(node.op, l, r, t)
        return t

    def _expr_UnaryOp(self, node):
        operand = self._visit_expr(node.operand)
        t = self.new_temp()
        self.emit('neg', operand, None, t)
        return t
