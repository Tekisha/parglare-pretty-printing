from examples.ast_base import Node

class Number(Node):
    def __init__(self, value):
        self.value = int(value)

    def __repr__(self):
        return f"Number({self.value!r})"


class BinaryOp(Node):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op  # "+", "-", "*", "/"
        self.right = right

    def __repr__(self):
        return f"BinaryOp({self.left!r}, {self.op!r}, {self.right!r})"


class String(Node):
    def __init__(self, value):
        # Raw text between the quotes; escape sequences are not decoded.
        self.value = value

    def __repr__(self):
        return f"String({self.value!r})"


class ExprLine(Node):
    def __init__(self, expr, comment=None):
        self.expr = expr
        self.comment = comment  # normalized "// text" or None

    def __repr__(self):
        return f"ExprLine({self.expr!r}, {self})"


class CommentLine(Node):
    def __init__(self, text):
        self.text = text  # normalized "// text"

    def __repr__(self):
        return f"CommentLine({self.text!r})"


class Calc(Node):
    def __init__(self, lines):
        self.lines = lines or []

    def __repr__(self):
        return f"Calc({self.lines!r})"

class Paren(Node):
    def __init__(self, expr):
        self.expr = expr

    def __repr__(self):
        return f"Paren({self.expr!r})"