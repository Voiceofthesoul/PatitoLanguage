"""
Scanner for the Patito language implemented with PLY.
"""

import ply.lex as lex

reserved = {
    "programa": "PROGRAM",
    "var": "VAR",
    "inicio": "BEGIN",
    "fin": "END",
    "si": "IF",
    "sino": "ELSE",
    "mientras": "WHILE",
    "haz": "DO",
    "imprime": "PRINT",
    "entero": "TYPE_INT",
    "flotante": "TYPE_FLOAT",
    "nula": "TYPE_NULL",
}

tokens = [
    "ID",
    "CTE_INT",
    "CTE_FLOAT",
    "CTE_STRING",
    "PLUS",
    "MINUS",
    "TIMES",
    "DIVIDE",
    "LT",
    "LE",
    "GT",
    "GE",
    "EQ",
    "NE",
    "ASSIGN",
    "SEMI",
    "COMMA",
    "COLON",
    "LPAREN",
    "RPAREN",
    "LBRACE",
    "RBRACE",
] + list(reserved.values())

# Simple token definitions
t_PLUS = r"\+"
t_MINUS = r"-"
t_TIMES = r"\*"
t_DIVIDE = r"/"
t_LE = r"<="
t_LT = r"<"
t_GE = r">="
t_GT = r">"
t_EQ = r"=="
t_NE = r"!="
t_ASSIGN = r"="
t_SEMI = r";"
t_COMMA = r","
t_COLON = r":"
t_LPAREN = r"\("
t_RPAREN = r"\)"
t_LBRACE = r"\{"
t_RBRACE = r"\}"

t_ignore = " \t"


def t_newline(t):
    r"\n+"
    t.lexer.lineno += len(t.value)


def t_COMMENT(t):
    r"/\*(.|\n)*?\*/"
    t.lexer.lineno += t.value.count("\n")


def t_ID(t):
    r"[A-Za-z_][A-Za-z_0-9]*"
    t.type = reserved.get(t.value.lower(), "ID")
    return t


def t_CTE_FLOAT(t):
    r"\d+\.\d+"
    t.value = float(t.value)
    return t


def t_CTE_INT(t):
    r"\d+"
    t.value = int(t.value)
    return t


def t_CTE_STRING(t):
    r"'([^'\\]|\\.)*'"
    # Remove surrounding quotes and keep escaped characters handled by Python
    value = t.value[1:-1]
    t.value = value.encode("utf-8").decode("unicode_escape")
    return t


def t_error(t):
            raise SyntaxError('Caracter ilegal ' + str(t.value[0]) + ' en linea ' + str(t.lineno))


lexer = lex.lex()
