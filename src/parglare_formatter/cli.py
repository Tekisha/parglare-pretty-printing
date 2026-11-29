"""Command line interface: python -m parglare_formatter ..."""
import argparse
import importlib
import os
import sys
from pathlib import Path

from parglare_formatter.formatter import Formatter


def _load(spec):
    """Resolve 'package.module:name' to the named object."""
    module_name, sep, attr = spec.partition(":")
    if not (sep and module_name and attr):
        raise SystemExit(
            f"error: {spec!r} must look like 'package.module:name'"
        )

    # Let users import modules that live next to the file they are
    # formatting (the current directory), as `python -m` does.
    cwd = os.getcwd()
    if cwd not in sys.path:
        sys.path.insert(0, cwd)

    try:
        module = importlib.import_module(module_name)
    except ImportError as exc:
        raise SystemExit(f"error: cannot import {module_name!r}: {exc}")

    try:
        return getattr(module, attr)
    except AttributeError:
        raise SystemExit(f"error: module {module_name!r} has no {attr!r}")


def _load_grammar(spec):
    """Accepts a Grammar, a parser with `.grammar`, or a callable
    returning either."""
    obj = _load(spec)
    if callable(obj):
        obj = obj()
    return getattr(obj, "grammar", obj)


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="parglare_formatter",
        description="Format a source file with a DSL rule file.",
    )
    ap.add_argument("file", help="file to format ('-' reads stdin)")
    ap.add_argument(
        "--parser", required=True,
        help="module:function that turns source text into an AST",
    )
    ap.add_argument(
        "--rules", required=True,
        help="path to a .dsl formatting rules file",
    )
    ap.add_argument(
        "--grammar",
        help="module:name of the parglare Grammar (or a parser/callable "
             "that provides it); enables list separators derived from "
             "the grammar",
    )
    ap.add_argument("--width", type=int, default=80)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument(
        "-w", "--write", action="store_true",
        help="overwrite the file with the formatted text",
    )
    mode.add_argument(
        "--check", action="store_true",
        help="exit 1 if the file is not already formatted",
    )
    args = ap.parse_args(argv)

    if args.file == "-" and args.write:
        ap.error("--write needs a file, not stdin")

    parse = _load(args.parser)
    grammar = _load_grammar(args.grammar) if args.grammar else None

    try:
        if args.file == "-":
            source = sys.stdin.read()
        else:
            source = Path(args.file).read_text(encoding="utf-8")

        formatter = Formatter.from_dsl_file(args.rules, grammar=grammar)
        output = formatter.format(parse(source), width=args.width)
    except Exception as exc:
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2

    if args.check:
        if output != source:
            print(f"{args.file} would be reformatted", file=sys.stderr)
            return 1
        return 0

    if args.write:
        Path(args.file).write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)
    return 0