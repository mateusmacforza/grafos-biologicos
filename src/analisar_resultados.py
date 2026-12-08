
from pathlib import Path

import pandas as pd
import numpy as np


def analisar_arquivo(caminho):

    dados = pd.read_csv(caminho)

    resultados = []

    for vertice in dados.columns:

        if vertice == "tempo":
            continue

        valores = dados[vertice]

        inicial = valores.iloc[0]
        final = valores.iloc[-1]

        maximo = valores.max()
        minimo = valores.min()

        indice_pico = valores.idxmax()

        tempo_pico = dados.loc[
            indice_pico, "tempo"
        ]

    
        quantidade = max(
            2, len(valores) // 10
        )

        trecho = valores.iloc[-quantidade:]

        tempos = dados["tempo"].iloc[
            -quantidade:
        ]

        inclinacao = np.polyfit(
            tempos, trecho, 1
        )[0]

        if np.all(np.abs(valores) < 1e-10):
            tendencia = "Zerada"

        elif final < 0.01:
            tendencia = "Proxima de zero"

        elif inclinacao > 0.001:
            tendencia = "Crescente"

        elif inclinacao < -0.001:
            tendencia = "Decrescente"

        else:
            tendencia = "Pouca variacao"

        resultados.append({
            "grafo": caminho.parent.name,
            "cenario": caminho.stem,
            "populacao": vertice,
            "inicial": inicial,
            "final": final,
            "maximo": maximo,
            "minimo": minimo,
            "tempo_pico": tempo_pico,
            "inclinacao_final": inclinacao,
            "tendencia": tendencia
        })

    return resultados


def main():

    pasta = Path(
        "resultados/simulacoes"
    )

    resultados = []

    for arquivo in sorted(
        pasta.rglob("*.csv")
    ):

        resultados.extend(
            analisar_arquivo(arquivo)
        )

    tabela = pd.DataFrame(resultados)

    if tabela.empty:
        raise RuntimeError(
            "Nenhuma simulacao encontrada."
        )

    caminho = Path(
        "resultados/resumo_simulacoes.csv"
    )

    tabela.to_csv(
        caminho,
        index=False,
        float_format="%.8g"
    )

    print(
        tabela.to_string(
            index=False,
            float_format=lambda x: f"{x:.5g}"
        )
    )

    print()

    print(
        f"Total de registros: {len(tabela)}"
    )

    print(
        f"Resumo salvo em: {caminho}"
    )


if __name__ == "__main__":
    main()
