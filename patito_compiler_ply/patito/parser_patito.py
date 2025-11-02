"""
Parser and AST builder for the Patito language using PLY Yacc.
"""

from __future__ import annotations

import sys
from typing import List, Optional

import ply.yacc as yacc

from . import lexer_patito
from .lexer_patito import lexer, tokens


class Node:
    def __init__(self, tag, **kw):
        self.tag = tag
        self.__dict__.update(kw)

    def __repr__(self):
        fields = ", ".join(f"{k}={v!r}" for k, v in self.__dict__.items() if k != "tag")
        return f"{self.tag}({fields})"


precedence = (
    ("right", "UMINUS"),
    ("left", "PLUS", "MINUS"),
    ("left", "TIMES", "DIVIDE"),
    ("nonassoc", "LT", "LE", "GT", "GE", "EQ", "NE"),
)


def _make_block(statements: Optional[List[Node]]) -> Node:
    return Node("Block", statements=statements or [])


def p_programa(p):
    "programa : PROGRAM ID SEMI vars_opt BEGIN body END"
    p[0] = Node(
        "Program",
        id=p[2],
        declarations=p[4],
        body=p[6],
    )


def p_vars_opt(p):
    "vars_opt : VAR vars_decl_list"
    p[0] = p[2]


def p_vars_opt_empty(p):
    "vars_opt :"
    p[0] = []


def p_vars_decl_list_single(p):
    "vars_decl_list : vars_decl"
    p[0] = [p[1]]


def p_vars_decl_list_multi(p):
    "vars_decl_list : vars_decl_list VAR vars_decl"
    if p[1]:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[3]]


def p_vars_decl(p):
    "vars_decl : id_list COLON tipo SEMI"
    p[0] = Node("VarDecl", ids=p[1], type=p[3])


def p_id_list(p):
    """id_list : ID
               | ID COMMA id_list"""
    if len(p) == 2:
        p[0] = [p[1]]
    else:
        p[0] = [p[1]] + p[3]


def p_tipo_int(p):
    "tipo : TYPE_INT"
    p[0] = "entero"


def p_tipo_float(p):
    "tipo : TYPE_FLOAT"
    p[0] = "flotante"


def p_body(p):
    "body : LBRACE stmt_list_opt RBRACE"
    p[0] = _make_block(p[2])


def p_stmt_list_opt(p):
    "stmt_list_opt : stmt_list"
    p[0] = p[1]


def p_stmt_list_opt_empty(p):
    "stmt_list_opt :"
    p[0] = []


def p_stmt_list(p):
    """stmt_list : stmt_list stmt
                 | stmt"""
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = [p[1]]


def p_stmt_assign(p):
    "stmt : assign SEMI"
    p[0] = p[1]


def p_stmt_condicion(p):
    "stmt : condicion"
    p[0] = p[1]


def p_stmt_ciclo(p):
    "stmt : ciclo"
    p[0] = p[1]


def p_stmt_imprime(p):
    "stmt : imprime SEMI"
    p[0] = p[1]


def p_assign(p):
    "assign : ID ASSIGN expresion"
    p[0] = Node("Assign", target=Node("Var", name=p[1]), value=p[3])


def p_condicion(p):
    "condicion : IF LPAREN expresion RPAREN body ELSE body"
    p[0] = Node("If", condition=p[3], then_branch=p[5], else_branch=p[7])


def p_ciclo(p):
    "ciclo : WHILE LPAREN expresion RPAREN DO body"
    p[0] = Node("While", condition=p[3], body=p[6])


def p_imprime(p):
    "imprime : PRINT LPAREN expresion RPAREN"
    p[0] = Node("Print", value=p[3])


def p_expresion_relop(p):
    """expresion : exp LT exp
                 | exp LE exp
                 | exp GT exp
                 | exp GE exp
                 | exp EQ exp
                 | exp NE exp"""
    p[0] = Node("BinaryOp", op=p[2], left=p[1], right=p[3])


def p_expresion_exp(p):
    "expresion : exp"
    p[0] = p[1]


def p_exp(p):
    """exp : exp PLUS term
           | exp MINUS term"""
    p[0] = Node("BinaryOp", op=p[2], left=p[1], right=p[3])


def p_exp_term(p):
    "exp : term"
    p[0] = p[1]


def p_term(p):
    """term : term TIMES factor
            | term DIVIDE factor"""
    p[0] = Node("BinaryOp", op=p[2], left=p[1], right=p[3])


def p_term_factor(p):
    "term : factor"
    p[0] = p[1]


def p_factor_group(p):
    "factor : LPAREN expresion RPAREN"
    p[0] = p[2]


def p_factor_id(p):
    "factor : ID"
    p[0] = Node("Var", name=p[1])


def p_factor_int(p):
    "factor : CTE_INT"
    p[0] = Node("IntLiteral", value=p[1])


def p_factor_float(p):
    "factor : CTE_FLOAT"
    p[0] = Node("FloatLiteral", value=p[1])


def p_factor_string(p):
    "factor : CTE_STRING"
    p[0] = Node("StringLiteral", value=p[1])


def p_factor_unary(p):
    "factor : MINUS factor %prec UMINUS"
    p[0] = Node("UnaryOp", op="-", value=p[2])


def p_error(p):
    if p is None:
        raise SyntaxError("Error de sintaxis al final del archivo")
    raise SyntaxError("Error de sintaxis con token " + p.type + " en linea " + str(p.lineno))


parser = yacc.yacc(module=sys.modules[__name__], write_tables=False, debug=False)


def parse(source: str):
    """Parse source code and return the AST root node."""
    lexer.lineno = 1
    return parser.parse(source, lexer=lexer)
