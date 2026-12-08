
import pytest

from src.leitor_grafo import carregar_grafo

from src.centralidade import (
    construir_dependencias,
    calcular_distancias,
    calcular_centralidade,
    gerar_ranking
)


@pytest.mark.parametrize("numero, esperado", [
    (1, {"A": 1.5, "B": 0.5}),

    (2, {"A": 2.0, "B": 1.5}),

    (3, {"R": 3.0, "S": 2.5, "P": 2.0}),

    (4, {
        "C": 10 / 3,
        "I": 3.0,
        "T": 3.0,
        "V": 7 / 3
    })
])
def test_centralidade(numero, esperado):

    grafo = carregar_grafo(
        f"entradas/grafo{numero}.json"
    )

    resultado = calcular_centralidade(grafo)

    assert resultado.keys() == esperado.keys()

    for vertice, valor in esperado.items():

        assert resultado[vertice]["mcib"] == (
            pytest.approx(valor)
        )


def test_bfs_ciclo():

    dependencias = {
        "A": [("B", 1)],
        "B": [("C", 1)],
        "C": [("A", -1)],
        "D": []
    }

    distancias = calcular_distancias(
        dependencias, "A"
    )

    assert distancias == {
        "A": 0,
        "B": 1,
        "C": 2
    }


def test_modulador_positivo():

    grafo = carregar_grafo(
        "entradas/grafo3.json"
    )

    dependencias = construir_dependencias(
        grafo
    )

    assert ("S", -1) in dependencias["R"]

    assert ("P", 1) in dependencias["R"]


def test_modulador_negativo():

    grafo = {
        "vertices": ["A", "B", "C"],
        "arestas": [
            {
                "origem": "A",
                "destino": "B",
                "tipo": "+",
                "rate": "k",
                "pos": [],
                "neg": ["C"]
            }
        ]
    }

    dependencias = construir_dependencias(
        grafo
    )

    assert ("B", -1) in dependencias["C"]


def test_ranking():

    grafo = carregar_grafo(
        "entradas/grafo3.json"
    )

    resultado = calcular_centralidade(grafo)

    ranking = gerar_ranking(resultado)

    assert ranking[0][0] == "R"
    assert ranking[1][0] == "S"
    assert ranking[2][0] == "P"
