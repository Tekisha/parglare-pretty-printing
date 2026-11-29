import re
import sys
from pathlib import Path

from parglare_formatter.dsl.parser import parse_dsl

CONTEXTS = ["before_else", "else_branch", "statement", "branch", "bare"]

DECL = re.compile(
    r"^(\s*)rule\s+([A-Za-z0-9_]+(?:\s*,\s*[A-Za-z0-9_]+)*)\s*=",
    re.MULTILINE,
)


def convert(match):
    indent = match.group(1)
    names = [n.strip() for n in match.group(2).split(",")]
    for ctx in CONTEXTS:
        prefix = ctx + "_"
        if all(n.startswith(prefix) and len(n) > len(prefix) for n in names):
            short = ", ".join(n[len(prefix):] for n in names)
            return f"{indent}rule {short} in {ctx} ="
    return match.group(0)


path = Path(sys.argv[1])
original = path.read_text(encoding="utf-8")
converted = DECL.sub(convert, original)

assert parse_dsl(original) == parse_dsl(converted), "rules changed, aborting"

path.write_text(converted, encoding="utf-8")
print(f"Rewrote {path}")