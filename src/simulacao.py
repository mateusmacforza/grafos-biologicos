
import argparse
import json
import csv

from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from scipy.integrate import solve_ivp
from sympy import Symbol, Integer, lambdify

from .leitor_grafo import carregar_grafo
from .gerador_edos import gerar_edos


def carregar_parametros(caminho):

    with open(caminho, encoding="utf-8") as arquivo:
        return json.load(arquivo)


def aplicar_nocaute(equacoes, vertice):

    if vertice not in equacoes:
        raise ValueError(
            f"Vertice inexistente: {vertice}"
        )

    simbolo = Symbol(vertice)

    novas_equacoes = {
        v: expr.subs(simbolo, 0)
        for v, expr in equacoes.items()
    }

    novas_equacoes[vertice] = Integer(0)

    return novas_equacoes


def simular(grafo, parametros, nocaute=None):

    vertices = grafo["vertices"]

    # Gerar equacoes simbolicas
    equacoes = gerar_edos(grafo)

    # Condicoes iniciais
    y0 = np.array([
        parametros["iniciais"][v]
        for v in vertices
    ], dtype=float)

    # Aplicar nocaute permanente
    if nocaute is not None:

        equacoes = aplicar_nocaute(
            equacoes, nocaute
        )

        indice = vertices.index(nocaute)

        y0[indice] = 0.0

    # Substituir as taxas simbolicas
    taxas = {
        Symbol(nome): valor
        for nome, valor
        in parametros["taxas"].items()
    }

    expressoes = [
        equacoes[v].subs(taxas)
        for v in vertices
    ]

    simbolos = [
        Symbol(v) for v in vertices
    ]

    # Verificar parametros ausentes
    for expr in expressoes:

        ausentes = (
            expr.free_symbols - set(simbolos)
        )

        if ausentes:
            raise ValueError(
                f"Parametros ausentes: {ausentes}"
            )

    # Converter expressoes em funcao numerica
    funcao = lambdify(
        simbolos,
        expressoes,
        modules="numpy"
    )

    def sistema(t, y):

        return np.asarray(
            funcao(*y),
            dtype=float
        )

    tf = float(parametros["tempo_final"])
    dt = float(parametros["dt"])

    if tf <= 0 or dt <= 0:
        raise ValueError(
            "Tempo final e dt devem ser positivos."
        )

    if not np.all(np.isfinite(y0)) or np.any(y0 < 0):
        raise ValueError(
            "Condicoes iniciais invalidas."
        )

    quantidade = int(np.ceil(tf / dt)) + 1

    tempos = np.linspace(
        0, tf, quantidade
    )

    resultado = solve_ivp(
        fun=sistema,
        t_span=(0, tf),
        y0=y0,
        t_eval=tempos,
        method="RK45",
        rtol=1e-8,
        atol=1e-10
    )

    if not resultado.success:
        raise RuntimeError(
            resultado.message
        )

    if not np.all(np.isfinite(resultado.y)):
        raise RuntimeError(
            "Resultado numerico nao finito."
        )

    return resultado, equacoes


def salvar_csv(resultado, vertices, caminho):

    with open(
        caminho,
        "w",
        newline="",
        encoding="utf-8"
    ) as arquivo:

        escritor = csv.writer(arquivo)

        escritor.writerow(
            ["tempo"] + vertices
        )

        for t, valores in zip(
            resultado.t,
            resultado.y.T
        ):

            escritor.writerow(
                [t] + valores.tolist()
            )


def salvar_grafico(
    resultado,
    vertices,
    caminho,
    titulo
):

    fig, ax = plt.subplots(
        figsize=(10, 6)
    )

    for i, vertice in enumerate(vertices):

        ax.plot(
            resultado.t,
            resultado.y[i],
            label=vertice,
            linewidth=2
        )

    ax.set_title(titulo)
    ax.set_xlabel("Tempo")
    ax.set_ylabel("Populacao / concentracao")

    ax.legend()

    ax.grid(
        True,
        alpha=0.3
    )

    fig.tight_layout()

    fig.savefig(
        caminho,
        dpi=200
    )

    plt.close(fig)


def main():

    parser = argparse.ArgumentParser(
        description="Simulador de grafos biologicos"
    )

    parser.add_argument("entrada")
    parser.add_argument("parametros")

    parser.add_argument(
        "--nocaute",
        default=None
    )

    parser.add_argument(
        "--saida",
        default="resultados/simulacoes"
    )

    args = parser.parse_args()

    grafo = carregar_grafo(args.entrada)

    parametros = carregar_parametros(
        args.parametros
    )

    resultado, equacoes = simular(
        grafo,
        parametros,
        args.nocaute
    )

    nome = Path(args.entrada).stem

    cenario = (
        f"nocaute_{args.nocaute}"
        if args.nocaute
        else "normal"
    )

    pasta = Path(args.saida) / nome

    pasta.mkdir(
        parents=True,
        exist_ok=True
    )

    caminho_csv = pasta / f"{cenario}.csv"
    caminho_png = pasta / f"{cenario}.png"
    caminho_txt = pasta / f"{cenario}.txt"

    salvar_csv(
        resultado,
        grafo["vertices"],
        caminho_csv
    )

    salvar_grafico(
        resultado,
        grafo["vertices"],
        caminho_png,
        f"{nome} - {cenario}"
    )

    texto = "\n".join(
        f"d{v}/dt = {expr}"
        for v, expr in equacoes.items()
    )

    caminho_txt.write_text(
        texto + "\n",
        encoding="utf-8"
    )

    print(f"Modelo: {nome}")
    print(f"Cenario: {cenario}")
    print()

    print("Equacoes:")

    print(texto)
    print()

    print("Populacoes finais:")

    for i, vertice in enumerate(
        grafo["vertices"]
    ):

        valor = resultado.y[i, -1]

        print(f"{vertice}: {valor:.6f}")

    print()
    print(f"CSV: {caminho_csv}")
    print(f"PNG: {caminho_png}")
    print(f"EDOs: {caminho_txt}")


if __name__ == "__main__":
    main()
