from pathlib import Path

import pytest

from examples.json_example.json_lang_parser import build_parser
from examples.calc_example.calc_parser import parse_calc
from parglare_formatter.formatter import Formatter

FIXTURES_DIR = Path(__file__).parent / "fixtures"
WIDTHS = [1, 5, 10, 40, 80, 200]


def _formatter(name: str, grammar=None) -> Formatter:
    src = (FIXTURES_DIR / name).read_text(encoding="utf-8")
    return Formatter.from_dsl_source(src, grammar=grammar)


def assert_roundtrip(parse, formatter, source, width):
    ast1 = parse(source)
    out1 = formatter.format(ast1, width=width)

    ast2 = parse(out1)
    assert ast2 == ast1, (
        f"AST changed after format+parse (width={width}).\n"
        f"Formatted output:\n{out1}"
    )

    out2 = formatter.format(ast2, width=width)
    assert out2 == out1, f"Formatting is not idempotent (width={width})"


# ---------------- JSON ----------------

JSON_CASES = [
    '{"x": true, "y": [2, 3]}',
    '{"s": "x", "n": 1, "b": false, "u": null, "a": [1, 2]}',
    '{"a": [1, 2, 3], "b": {"c": null}}',
    '{"msg": "He said \\"hello\\"\\nPath: C\\\\temp"}',
    '[]',
    '{}',
    '[[1], [2, [3]]]',
]

@pytest.fixture(scope="module")
def json_parser():
    return build_parser()


@pytest.fixture(scope="module")
def json_parse(json_parser):
    return json_parser.parse


@pytest.fixture(scope="module", params=["explicit", "derived"])
def json_formatter(request, json_parser):
    if request.param == "explicit":
        return _formatter("json_formatting_rules.dsl")
    return _formatter(
        "json_formatting_rules_derived.dsl",
        grammar=json_parser.grammar,
    )


@pytest.mark.parametrize("width", WIDTHS)
@pytest.mark.parametrize("source", JSON_CASES)
def test_json_roundtrip(json_parse, json_formatter, source, width):
    assert_roundtrip(json_parse, json_formatter, source, width)

@pytest.mark.parametrize("width", WIDTHS)
@pytest.mark.parametrize("source", JSON_CASES)
def test_json_derived_equals_explicit(json_parser, source, width):
    ast = json_parser.parse(source)
    explicit = _formatter("json_formatting_rules.dsl")
    derived = _formatter(
        "json_formatting_rules_derived.dsl", grammar=json_parser.grammar
    )
    assert derived.format(ast, width=width) == explicit.format(ast, width=width)

# ---------------- Calc ----------------

CALC_CASES = [
    "1 + 2 * 3\n10 - 5\n",
    "1 + 2 * 3\n(1 + 2) * 3\n",
    "1 - (2 - 3)\n",
    "((1))\n",
    "1 + 2 + 3 + 4\n",
    # multi-line expression
    "1 +\n2\n",
    # strings
    '"hello"\n',
    '"a" + "b"\n',
    '"say \\"hi\\" \\\\ \\n"\n',
    '"// not a comment"\n',
    # comments
    "1 + 2 // trailing\n",
    "// leading\n1 + 2\n",
    "1 + 2\n// between\n3 * 4\n",
    '1 + 2 // first\n"x" // second\n',
    "// only a comment\n",
    "//no space\n1 //tight\n",
    "1 / 2 // division, then a comment\n",
    "1 // 2\n",
    "1 +\n2 // after a multi-line expression\n",
    # blank lines
    "\n1\n\n\n2\n",
    "1\n   \n2\n",
    '"a // b" + "c"\n',
    '"a // b" // real comment\n',
    '"say \\"hi\\" // x" * 2 // end\n',
    '"" + ""\n',
]


@pytest.fixture(scope="module")
def calc_formatter():
    return _formatter("calc_formatting_rules.dsl")


@pytest.mark.parametrize("width", WIDTHS)
@pytest.mark.parametrize("source", CALC_CASES)
def test_calc_roundtrip(calc_formatter, source, width):
    assert_roundtrip(parse_calc, calc_formatter, source, width)