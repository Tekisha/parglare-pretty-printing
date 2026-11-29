from pycparser import c_parser


def parse_c(source):
    return c_parser.CParser().parse(source)