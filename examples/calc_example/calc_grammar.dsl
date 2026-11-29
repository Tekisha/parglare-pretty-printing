Calc: EOL? lines=Line+ ;

Line: ExprLine
    | CommentLine
    ;

ExprLine: expr=Expr comment=Comment? EOL ;

CommentLine: comment=Comment EOL ;

Expr: left=Expr op=("+" | "-") EOL? right=Term {left}
    | Term
    ;

Term: left=Term op=("*" | "/") EOL? right=Factor {left}
    | Factor
    ;

Factor: "(" expr=Expr ")"
      | number=Number
      | string=String
      ;

terminals

Number: /[0-9]+/ ;
String: /"(\\.|[^"\\\r\n])*"/ ;
Comment: /\/\/[^\r\n]*/ {15} ;
EOL: /[\r\n]([ \t]*[\r\n])*/ ;