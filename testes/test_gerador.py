
import pytest
from sympy import Symbol, simplify

from src.leitor_grafo import carregar_grafo
from src.gerador_edos import gerar_edos


A, B, S, P, R, V, I, T, C = [
    Symbol(v) for v in "A B S P R V I T C".split()
]

k1, k2, d_B, r_A = [
    Symbol(v) for v in "k1 k2 d_B r_A".split()
]

r_S, k_diff, d_P, r_R, k_inh = [
    Symbol(v)
    for v in "r_S k_diff d_P r_R k_inh".split()
]

p_V, c_V, beta, k_kill, k_T, r_T, d_T, k_C, d_C = [
    Symbol(v)
    for v in "p_V c_V beta k_kill k_T r_T d_T k_C d_C".split()
]


@pytest.mark.parametrize("numero, esperado", [
    (1, {
        "A": -k1 * A,
        "B": k1 * A - d_B * B
    }),
    (2, {
        "A": r_A * A - k2 * A * B,
        "B": k1 * A - d_B * B
    }),
    (3, {
        "S": r_S * S - k_diff * S * R,
        "P": k_diff * S * R - d_P * P,
        "R": r_R * R - k_inh * P * R
    }),
    (4, {
        "V": p_V * I - c_V * V,
        "I": beta * V - k_kill * T * I,
        "T": k_T * C + r_T * T * C - d_T * T,
        "C": k_C * I - d_C * C
    })
])
def test_grafos(numero, esperado):

    grafo = carregar_grafo(
        f"entradas/grafo{numero}.json"
    )

    resultado = gerar_edos(grafo)

    assert resultado.keys() == esperado.keys()

    for vertice in esperado:
        assert simplify(
            resultado[vertice] - esperado[vertice]
        ) == 0


def test_moduladores():

    grafo = {
        "vertices": ["A", "B", "C", "D"],
        "arestas": [
            {
                "origem": "A",
                "destino": "B",
                "tipo": "+",
                "rate": "k",
                "pos": ["C"],
                "neg": ["D"]
            }
        ]
    }

    resultado = gerar_edos(grafo)

    k = Symbol("k")
    D = Symbol("D")
    K_D = Symbol("K_D")

    esperado = k * A * C / (1 + K_D * D)

    assert simplify(resultado["B"] - esperado) == 0


def test_grafo_invalido():

    grafo = {
        "vertices": ["A", "B"],
        "arestas": [
            {
                "origem": "A",
                "destino": "X",
                "tipo": "+",
                "rate": "k"
            }
        ]
    }

    with pytest.raises(ValueError):
        gerar_edos(grafo)
