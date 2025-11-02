# Patito Compiler con PLY

Implementación de las primeras fases del compilador del mini-lenguaje Patito (scanner, parser y AST) usando [PLY](https://www.dabeaz.com/ply/).

## Requisitos

```bash
python -m venv .venv
.venv\Scripts\activate  # En Windows
pip install -r requirements.txt
```

## Uso

```bash
python main.py examples/demo_ok.patito
```

Si no proporcionas un archivo, se analiza automáticamente `examples/demo_ok.patito`.

## Pruebas

```bash
pytest -q
```

## Fases implementadas

- **Scanner (lexer)**: Reconoce palabras reservadas, identificadores, constantes, cadenas, operadores y comentarios estilo `/* ... */`.
- **Parser**: Gramática libre de contexto basada en los diagramas de Patito, produce un AST con nodos fuertemente tipados (ver `patito/parser_patito.py`).
- **AST**: Estructuras simples en Python para representar instrucciones, expresiones y bloques; cada nodo es una instancia de `Node`.

## Reglas léxicas

Las reglas se dieron de alta en `patito/lexer_patito.py` usando PLY-Lex. Las expresiones regulares clave son:

- Identificadores: `[A-Za-z_][A-Za-z_0-9]*`
- Enteros: `\d+`
- Flotantes: `\d+\.\d+`
- Cadenas: `'([^'\\]|\\.)*'`
- Operadores aritméticos: `+`, `-`, `*`, `/`
- Operadores relacionales: `<`, `<=`, `>`, `>=`, `==`, `!=`
- Símbolos de puntuación: `=`, `;`, `,`, `:`, `(`, `)`, `{`, `}`
- Comentarios de bloque: `/\*(.|\n)*?\*/`
- Palabras reservadas: `programa`, `var`, `inicio`, `fin`, `si`, `sino`, `mientras`, `haz`, `imprime`, `entero`, `flotante`

## Gramática formal

La gramática se implementó con PLY-Yacc en `patito/parser_patito.py`. En forma BNF simplificada:

```
<programa> ::= PROGRAM ID SEMI <vars_opt> BEGIN <body> END
<vars_opt> ::= VAR <vars_decl_list> | ε
<vars_decl_list> ::= <vars_decl_list> VAR <vars_decl> | <vars_decl>
<vars_decl> ::= <id_list> COLON <tipo> SEMI
<id_list> ::= ID | ID COMMA <id_list>
<tipo> ::= TYPE_INT | TYPE_FLOAT
<body> ::= LBRACE <stmt_list_opt> RBRACE
<stmt_list_opt> ::= <stmt_list> | ε
<stmt_list> ::= <stmt_list> <stmt> | <stmt>
<stmt> ::= <assign> SEMI | <condicion> | <ciclo> | <imprime> SEMI
<assign> ::= ID ASSIGN <expresion>
<condicion> ::= IF LPAREN <expresion> RPAREN <body> ELSE <body>
<ciclo> ::= WHILE LPAREN <expresion> RPAREN DO <body>
<imprime> ::= PRINT LPAREN <expresion> RPAREN
<expresion> ::= <exp> | <exp> <relop> <exp>
<relop> ::= LT | LE | GT | GE | EQ | NE
<exp> ::= <exp> PLUS <term> | <exp> MINUS <term> | <term>
<term> ::= <term> TIMES <factor> | <term> DIVIDE <factor> | <factor>
<factor> ::= LPAREN <expresion> RPAREN | ID | CTE_INT | CTE_FLOAT | CTE_STRING | MINUS <factor>
```

Esta notación alimenta directamente a PLY, donde cada producción tiene su función `p_<nombre>`.

## Test-plan y hallazgos

Se diseñó un conjunto mínimo de casos en `tests/test_parser.py` que cubre:

- Programa mínimo sin declaraciones (`programa p; inicio { } fin`).
- Declaraciones múltiples de variables enteras y flotantes.
- Asignaciones aritméticas con precedencia correcta.
- Estructura condicional `si ... sino`.
- Bucle `mientras ... haz`.
- Errores léxicos y sintácticos comunes: falta de `;`, delimitadores sin cerrar, carácter ilegal `@`.

Hallazgos principales:

- El lexer reconoce todos los tokens básicos y la advertencia de PLY sobre `TYPE_NULL` recuerda tipos reservados para etapas futuras.
- Las expresiones relacionales y aritméticas respetan la precedencia esperada gracias a las reglas de `precedence`.
- El AST facilita la inspección del árbol resultante en pruebas y ejemplos.

Este documento irá creciendo en las siguientes entregas para incluir validaciones semánticas, reglas adicionales y más casos de prueba.
