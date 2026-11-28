// Calc formatting rules. Comments are part of the AST: a comment either
// has a line of its own or follows an expression on the same line.

rule Calc = list(node.lines, item, line()) ++ line();

rule ExprLine =
    format(node.expr) ++
    optional(node.comment, "  " ++ node.comment);

rule CommentLine = node.text;

rule BinaryOp =
    group(
        format(node.left) ++ " " ++ node.op ++ softline() ++ format(node.right)
    );

rule Paren = "(" ++ format(node.expr) ++ ")";

rule Number = node.value;

rule String = "\"" ++ node.value ++ "\"";