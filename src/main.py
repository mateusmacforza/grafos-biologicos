
import argparse
from pathlib import Path

from .leitor_grafo import carregar_grafo
from .gerador_edos import gerar_edos


def main():

    parser = argparse.ArgumentParser(
        description="Gerador de EDOs biologicas"
    )

    parser.add_argument("entrada")

    parser.add_argument(
        "-o", "--saida"
    )

    args = parser.parse_args()


    grafo = carregar_grafo(args.entrada)

    equacoes = gerar_edos(grafo)

    texto = "\n".join(
        f"d{v}/dt = {expr}"
        for v, expr in equacoes.items()
    )
    print(texto)
    if args.saida:

        caminho = Path(args.saida)

        caminho.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        caminho.write_text(
            texto + "\n",
            encoding="utf-8"
        )


if __name__ == "__main__":
    main()
