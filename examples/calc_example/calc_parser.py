from pathlib import Path

from parglare import Grammar, Parser

from .calc_ast import Number, BinaryOp, ExprLine, Calc, Paren, String, CommentLine


def _load_grammar_source() -> str:
    grammar_path = Path(__file__).parent / "calc_grammar.dsl"
    return grammar_path.read_text(encoding="utf-8")


GRAMMAR_SOURCE = _load_grammar_source()

def _normalize_comment(raw: str) -> str:
    body = raw[2:].strip()
    return "// " + body if body else "//"


def _pass(ctx, nodes):
    return nodes[0]

actions = {
    "Number": lambda ctx, value: Number(value),
    "String": lambda ctx, value: String(value[1:-1]),

    "Expr": [
        lambda ctx, nodes, left, op, right: BinaryOp(left, op, right),
        _pass,
    ],

    "Term": [
        lambda ctx, nodes, left, op, right: BinaryOp(left, op, right),
        _pass,
    ],

    "Factor": [
        # Factor: "(" Expr ")"
        lambda ctx, nodes, expr: Paren(expr),
        # Factor: number=Number
        lambda ctx, nodes, number: number,
        # Factor: string=String
        lambda ctx, nodes, string: string,
    ],

    "Line": [_pass, _pass],

    "ExprLine": lambda ctx, nodes, expr, comment: ExprLine(
        expr, _normalize_comment(comment) if comment else None
    ),

    "CommentLine": lambda ctx, nodes, comment: CommentLine(
        _normalize_comment(comment)
    ),

    "Calc": lambda ctx, nodes, lines: Calc(lines),
}


_grammar_cache = None


def get_grammar() -> Grammar:
    global _grammar_cache
    if _grammar_cache is None:
        _grammar_cache = Grammar.from_string(GRAMMAR_SOURCE)
    return _grammar_cache


def build_parser() -> Parser:
    grammar = get_grammar()
    return Parser(grammar, actions=actions, ws=" \t")


def parse_calc(source: str) -> Calc:
    parser = build_parser()
    return parser.parse(source)