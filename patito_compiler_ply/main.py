"""Command line entry point for the Patito compiler front-end."""

import argparse
from pathlib import Path
from typing import Optional

from patito import parse


def parse_source(path: Optional[Path]) -> None:
    if path is None:
        path = Path(__file__).parent / "examples" / "demo_ok.patito"
        print(f"Usando ejemplo predeterminado: {path}")

    source = path.read_text(encoding="utf-8")
    try:
        ast = parse(source)
    except SyntaxError as exc:
        print(f"Error al analizar {path}: {exc}")
        raise
    else:
        print("AST resultante:")
        print(ast)


def main():
    parser = argparse.ArgumentParser(description="Patito compiler front-end (scanner + parser + AST).")
    parser.add_argument(
        "archivo",
        nargs="?",
        type=Path,
        help="Ruta al archivo .patito que se desea analizar.",
    )
    args = parser.parse_args()
    parse_source(args.archivo)


if __name__ == "__main__":
    main()
