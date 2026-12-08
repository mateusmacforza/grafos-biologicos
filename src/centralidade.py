
import argparse
from collections import deque
from pathlib import Path

from .leitor_grafo import carregar_grafo, validar_grafo


def construir_dependencias(grafo):

    validar_grafo(grafo)

    dependencias = {
        v: [] for v in grafo["vertices"]
    }

    for aresta in grafo["arestas"]:

        origem = aresta["origem"]
        destino = aresta["destino"]
        tipo = aresta["tipo"]

        positivos = set(aresta.get("pos", []))
        negativos = set(aresta.get("neg", []))

        # Populacoes presentes no numerador
        participantes = {origem} | positivos

        # Definir as equacoes afetadas
        if tipo == "+":

            efeitos = [(destino, 1)]

        elif tipo == "-":

            efeitos = [(destino, -1)]

            if origem != destino:
                participantes.add(destino)

        elif tipo == "-+":

            efeitos = [
                (origem, -1),
                (destino, 1)
            ]

        # Registrar influencias estruturais
        for alvo, sinal in efeitos:

            for participante in sorted(participantes):

                dependencias[participante].append(
                    (alvo, sinal)
                )

            # Moduladores negativos invertem
            # o sinal da contribuicao
            for modulador in sorted(negativos):

                dependencias[modulador].append(
                    (alvo, -sinal)
                )

    return dependencias


def calcular_distancias(dependencias, origem):

    distancias = {origem: 0}

    fila = deque([origem])

    while fila:

        atual = fila.popleft()

        for destino, sinal in dependencias[atual]:

            if destino not in distancias:

                distancias[destino] = (
                    distancias[atual] + 1
                )

                fila.append(destino)

    return distancias


def calcular_centralidade(grafo, peso_loop=0.5):

    dependencias = construir_dependencias(grafo)

    resultados = {}

    for vertice in grafo["vertices"]:

        direta = 0
        indireta = 0.0
        loops = 0

        positivas = 0
        negativas = 0

        # Influencias diretas e proprias
        for destino, sinal in dependencias[vertice]:

            if destino == vertice:
                loops += 1
            else:
                direta += 1

            if sinal == 1:
                positivas += 1
            else:
                negativas += 1

        # Influencias indiretas
        distancias = calcular_distancias(
            dependencias,
            vertice
        )

        for destino, distancia in distancias.items():

            if distancia >= 2:
                indireta += 1 / distancia

        # Metrica proposta
        pontuacao = (
            direta
            + indireta
            + peso_loop * loops
        )

        resultados[vertice] = {
            "direta": direta,
            "indireta": indireta,
            "loops": loops,
            "positivas": positivas,
            "negativas": negativas,
            "mcib": pontuacao
        }

    return resultados


def gerar_ranking(resultados):

    return sorted(
        resultados.items(),
        key=lambda item: (
            -round(item[1]["mcib"], 10),
            item[0]
        )
    )


def formatar_ranking(ranking):

    linhas = []

    cabecalho = (
        f"{'No':<8}"
        f"{'Direta':>10}"
        f"{'Indireta':>12}"
        f"{'Loops':>8}"
        f"{'Pos':>8}"
        f"{'Neg':>8}"
        f"{'MCIB':>10}"
    )

    linhas.append(cabecalho)
    linhas.append("-" * len(cabecalho))

    for vertice, dados in ranking:

        linha = (
            f"{vertice:<8}"
            f"{dados['direta']:>10}"
            f"{dados['indireta']:>12.3f}"
            f"{dados['loops']:>8}"
            f"{dados['positivas']:>8}"
            f"{dados['negativas']:>8}"
            f"{dados['mcib']:>10.3f}"
        )

        linhas.append(linha)

    if ranking:

        maior = ranking[0][1]["mcib"]

        melhores = [
            vertice
            for vertice, dados in ranking
            if abs(dados["mcib"] - maior) < 1e-9
        ]

        linhas.append("")
        linhas.append(
            "Populacao mais influente: "
            + ", ".join(melhores)
        )

        linhas.append(
            f"Pontuacao MCIB: {maior:.3f}"
        )

    return "\n".join(linhas)


def main():

    parser = argparse.ArgumentParser(
        description="Centralidade biologica MCIB"
    )

    parser.add_argument("entrada")

    parser.add_argument(
        "-o", "--saida"
    )

    args = parser.parse_args()

    grafo = carregar_grafo(args.entrada)

    resultados = calcular_centralidade(grafo)

    ranking = gerar_ranking(resultados)

    texto = formatar_ranking(ranking)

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
