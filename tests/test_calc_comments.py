from pathlib import Path

import pytest
from parglare.exceptions import SyntaxError

from examples.calc_example.calc_ast import CommentLine, ExprLine
from examples.calc_example.calc_parser import parse_calc
from parglare_formatter.formatter import Formatter

FIXTURES_DIR = Path(__file__).parent / "fixtures"
WIDTHS = [1, 5, 10, 40, 80, 200]


@pytest.fixture(scope="module")
def calc_formatter():
    src = (FIXTURES_DIR / "calc_formatting_rules.dsl").read_text(encoding="utf-8")
    return Formatter.from_dsl_source(src)


def comments_of(calc):
    result = []
    for line in calc.lines:
        if isinstance(line, CommentLine):
            result.append(line.text)
        elif line.comment is not None:
            result.append(line.comment)
    return result


def test_trailing_comment_is_stored_on_the_expression_line():
    line = parse_calc("1 + 2 // sum\n").lines[0]

    assert isinstance(line, ExprLine)
    assert line.comment == "// sum"


def test_comment_line_is_a_separate_node():
    calc = parse_calc("// hi\n1\n")

    assert isinstance(calc.lines[0], CommentLine)
    assert calc.lines[0].text == "// hi"
    assert isinstance(calc.lines[1], ExprLine)


def test_slashes_inside_a_string_are_not_a_comment():
    line = parse_calc('"a // b"\n').lines[0]

    assert line.comment is None
    assert line.expr.value == "a // b"


def test_string_keeps_escape_sequences_as_written():
    line = parse_calc('"say \\"hi\\" // not" // real\n').lines[0]

    assert line.expr.value == 'say \\"hi\\" // not'
    assert line.comment == "// real"


def test_double_slash_after_an_operand_is_a_comment_not_division():
    line = parse_calc("1 // 2\n").lines[0]

    assert line.expr.value == 1
    assert line.comment == "// 2"


def test_single_slash_is_still_division():
    line = parse_calc("4 / 2\n").lines[0]

    assert line.expr.op == "/"
    assert line.comment is None


def test_comment_text_is_normalized():
    calc = parse_calc("//x   \n//\n")

    assert [l.text for l in calc.lines] == ["// x", "//"]


def test_multiline_expression_with_trailing_comment():
    line = parse_calc("1 +\n2 // c\n").lines[0]

    assert line.expr.op == "+"
    assert line.comment == "// c"


def test_comment_inside_an_expression_is_a_syntax_error():
    with pytest.raises(SyntaxError):
        parse_calc("1 + // oops\n2\n")


def test_unterminated_string_is_a_syntax_error():
    with pytest.raises(SyntaxError):
        parse_calc('1 + "abc // x\n')


def test_formatted_output(calc_formatter):
    source = '1 + 2 //   x\n// y\n"s"\n'

    out = calc_formatter.format(parse_calc(source))

    assert out == '1 + 2  // x\n// y\n"s"\n'


def test_strings_are_printed_back_unchanged(calc_formatter):
    source = '"a // b" + "c\\"d" // t\n'

    assert calc_formatter.format(parse_calc(source)) == (
        '"a // b" + "c\\"d"  // t\n'
    )


@pytest.mark.parametrize("width", WIDTHS)
def test_comments_survive_formatting_in_order(calc_formatter, width):
    source = '// header\n1 + 2 // one\n"a // b" // two\n// footer\n'

    out = calc_formatter.format(parse_calc(source), width=width)

    assert comments_of(parse_calc(out)) == [
        "// header", "// one", "// two", "// footer",
    ]