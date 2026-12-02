from lark import Lark

GRAMMAR = r"""
    start: statement*

    statement: var_decl
             | value

    var_decl: "var" NAME "=" value ";"

    expression: "#[" expression_tokens "]"

    expression_tokens: (NAME | NUMBER | OPERATOR | FUNCTION)+

    value: NUMBER
         | array
         | expression
         | varref

    varref: NAME

    array: "list" "(" value_list ")"

    value_list: (value ("," value)*)?

    NAME: /[a-zA-Z]+/
    NUMBER: /[+-]?\d+\.\d+/
    OPERATOR: "+"
    FUNCTION.2: "pow" | "sqrt"

    COMMENT: /![^\n]*/
    MULTILINE_COMMENT: /{{!--[\s\S]*?--}}/

    %ignore COMMENT
    %ignore MULTILINE_COMMENT
    %ignore /\s+/
"""

def tokenize(text):
    """Токенизирует входной текст."""
    parser = Lark(GRAMMAR, parser='lalr', maybe_placeholders=False)
    return parser.parse(text)