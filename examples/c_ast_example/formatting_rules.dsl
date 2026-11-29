// Formatting rules for a subset of pycparser's C AST.
//
// Contexts (a rule named `context_Class` overrides `Class` when the
// parent asks for that context; `context_default` is the fallback):
//   statement   - node printed as a statement (adds ';' where needed)
//   bare        - expression without its outer parentheses
//   branch      - body of if / while / for
//   else_branch - body after `else`
//   before_else - text between the `then` branch and `else`


rule FileAST =
    list(
        node.ext,
        format(item, statement),
        line() ++ line()
    ) ++
    line();

rule FuncDef =
    format(node.decl) ++
    " " ++
    format(node.body);

rule Decl =
    format(node.type) ++
    optional(
        node.init,
        " = " ++ format(node.init)
    );

rule FuncDecl =
    group(
        format(node.type) ++
        "(" ++
        optional(node.args, format(node.args)) ++
        ")"
    );

rule ParamList =
    list(
        node.params,
        item,
        "," ++ softline()
    );

rule Typename =
    format(node.type);

rule TypeDecl =
    format(node.type) ++
    optional(
        node.declname,
        " " ++ node.declname
    );

rule IdentifierType =
    list(node.names, item, " ");

rule Compound =
    "{" ++
    optional(
        node.block_items,
        nest(
            4,
            line() ++
            list(
                node.block_items,
                format(item, statement),
                line()
            )
        )
    ) ++
    line() ++
    "}";

rule Compound in branch =
    " " ++ format(node);

rule Return =
    "return" ++
    optional(
        node.expr,
        " " ++ format(node.expr)
    ) ++
    ";";

rule Constant =
    node.value;

rule ID =
    node.name;

// Expressions are always parenthesized so the printed text keeps the
// structure of the AST; statements and conditions use the `bare` form.
rule BinaryOp =
    group(
        "(" ++
        format(node.left) ++
        " " ++
        node.op ++
        nest(
            4,
            softline() ++ format(node.right)
        ) ++
        ")"
    );

rule Assignment =
    "(" ++ format(node, bare) ++ ")";

rule Assignment in bare =
    format(node.lvalue) ++
    " " ++
    node.op ++
    " " ++
    format(node.rvalue);

rule FuncCall =
    group(
        format(node.name) ++
        "(" ++
        optional(node.args, format(node.args)) ++
        ")"
    );

rule ExprList =
    nest(
        4,
        list(
            node.exprs,
            item,
            "," ++ softline()
        )
    );

rule BinaryOp in bare =
    group(
        format(node.left) ++
        " " ++
        node.op ++
        nest(
            4,
            softline() ++ format(node.right)
        )
    );

rule If =
    "if (" ++
    format(node.cond, bare) ++
    ")" ++
    format(node.iftrue, branch) ++
    optional(
        node.iffalse,
        format(node.iftrue, before_else) ++
        format(node.iffalse, else_branch)
    );

rule If in else_branch =
    " " ++ format(node);

rule default in else_branch =
    format(node, branch);

rule Compound in before_else =
    " else";

rule default in before_else =
    line() ++ "else";

rule While =
    "while (" ++
    format(node.cond, bare) ++
    ")" ++
    format(node.stmt, branch);

rule UnaryOp in bare =
    when(
        node.op, "p++",
        format(node.expr) ++ "++",
        when(
            node.op, "p--",
            format(node.expr) ++ "--",
            when(
                node.op, "sizeof",
                "sizeof " ++ format(node.expr),
                node.op ++ format(node.expr)
            )
        )
    );

rule UnaryOp =
    "(" ++ format(node, bare) ++ ")";

rule DeclList =
    list(node.decls, item, ", ");

rule For =
    "for (" ++
    optional(node.init, format(node.init, bare)) ++
    ";" ++
    optional(node.cond, " " ++ format(node.cond, bare)) ++
    ";" ++
    optional(node.next, " " ++ format(node.next, bare)) ++
    ")" ++
    format(node.stmt, branch);

rule default in branch =
    nest(4, line() ++ format(node, statement));

rule Decl, FuncCall in statement =
    format(node) ++ ";";

rule Assignment, UnaryOp in statement =
    format(node, bare) ++ ";";