import io
from pathlib import Path

import pytest

from parglare_formatter.cli import main

RULES = str(Path(__file__).parent / "fixtures" / "calc_formatting_rules.dsl")
PARSER = "examples.calc_example.calc_parser:parse_calc"


def run(*extra):
    return main(["--parser", PARSER, "--rules", RULES, *extra])


def test_formats_to_stdout(tmp_path, capsys):
    src = tmp_path / "a.calc"
    src.write_text("1+2 // x\n", encoding="utf-8")

    assert run(str(src)) == 0
    assert capsys.readouterr().out == "1 + 2  // x\n"


def test_reads_stdin(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", io.StringIO("1+2\n"))

    assert run("-") == 0
    assert capsys.readouterr().out == "1 + 2\n"


def test_write_overwrites_the_file(tmp_path):
    src = tmp_path / "a.calc"
    src.write_text("1+2\n", encoding="utf-8")

    assert run(str(src), "--write") == 0
    assert src.read_text(encoding="utf-8") == "1 + 2\n"


def test_check_reports_unformatted_file(tmp_path):
    src = tmp_path / "a.calc"
    src.write_text("1+2\n", encoding="utf-8")

    assert run(str(src), "--check") == 1
    assert src.read_text(encoding="utf-8") == "1+2\n"


def test_check_passes_for_formatted_file(tmp_path):
    src = tmp_path / "a.calc"
    src.write_text("1 + 2\n", encoding="utf-8")

    assert run(str(src), "--check") == 0


def test_syntax_error_returns_2(tmp_path, capsys):
    src = tmp_path / "a.calc"
    src.write_text("(\n", encoding="utf-8")

    assert run(str(src)) == 2
    assert "error" in capsys.readouterr().err


def test_missing_rules_file_returns_2(tmp_path, capsys):
    src = tmp_path / "a.calc"
    src.write_text("1\n", encoding="utf-8")

    code = main(
        [str(src), "--parser", PARSER, "--rules", str(tmp_path / "nope.dsl")]
    )

    assert code == 2


def test_parser_and_rules_are_required(tmp_path):
    src = tmp_path / "a.calc"
    src.write_text("1\n", encoding="utf-8")

    with pytest.raises(SystemExit) as info:
        main([str(src)])

    assert info.value.code == 2


@pytest.mark.parametrize(
    "spec", ["no_colon", "nonexistent_module_xyz:f", "examples.calc_example.calc_parser:nope"]
)
def test_bad_parser_spec_exits_with_message(tmp_path, spec):
    src = tmp_path / "a.calc"
    src.write_text("1\n", encoding="utf-8")

    with pytest.raises(SystemExit) as info:
        main([str(src), "--parser", spec, "--rules", RULES])

    assert "error" in str(info.value.code)