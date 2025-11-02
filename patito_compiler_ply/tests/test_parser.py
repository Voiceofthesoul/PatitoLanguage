import pytest

from patito.parser_patito import Node, parse


@pytest.mark.parametrize(
    "source",
    [
        "programa p; inicio { } fin",
        "programa p; var a,b: entero; var z: flotante; inicio { } fin",
        "programa p; var x: entero; inicio { x = 1 + 2 * 3; } fin",
        "programa p; var x: entero; inicio { si (x >= 10) { imprime('ok'); } sino { imprime('no'); } } fin",
        "programa p; var x: entero; inicio { mientras (x < 5) haz { x = x + 1; } } fin",
    ],
)
def test_valid_programs(source):
    ast = parse(source)
    assert isinstance(ast, Node)
    assert ast.tag == "Program"


@pytest.mark.parametrize(
    "source",
    [
        "programa p inicio { } fin",  # falta punto y coma
        "programa p; inicio { ",  # llave o paréntesis faltante
        "programa p; var x: entero; inicio { x = @; } fin",  # carácter ilegal
    ],
)
def test_invalid_programs(source):
    with pytest.raises(SyntaxError):
        parse(source)
