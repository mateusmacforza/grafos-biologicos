
import pytest
import numpy as np

from sympy import Symbol

from src.leitor_grafo import carregar_grafo
from src.gerador_edos import gerar_edos

from src.simulacao import (
    carregar_parametros,
    aplicar_nocaute,
    simular
)


def carregar_modelo(numero):

    grafo = carregar_grafo(
        f"entradas/grafo{numero}.json"
    )

    parametros = carregar_parametros(
        f"parametros/grafo{numero}.json"
    )

    return grafo, parametros


@pytest.mark.parametrize("numero", [1, 2, 3, 4])
def test_simulacao_normal(numero):

    grafo, parametros = carregar_modelo(numero)

    resultado, _ = simular(grafo, parametros)

    assert resultado.success

    assert resultado.y.shape[0] == len(
        grafo["vertices"]
    )

    assert np.all(np.isfinite(resultado.y))

    assert np.min(resultado.y) >= -1e-7

    assert resultado.t[-1] == pytest.approx(
        parametros["tempo_final"]
    )


def test_solucao_analitica_grafo1():

    grafo, parametros = carregar_modelo(1)

    resultado, _ = simular(grafo, parametros)

    A0 = parametros["iniciais"]["A"]

    k1 = parametros["taxas"]["k1"]

    esperado = A0 * np.exp(
        -k1 * resultado.t
    )

    indice = grafo["vertices"].index("A")

    np.testing.assert_allclose(
        resultado.y[indice],
        esperado,
        rtol=1e-6,
        atol=1e-8
    )


@pytest.mark.parametrize("numero, vertice", [
    (1, "A"),
    (1, "B"),
    (2, "A"),
    (2, "B"),
    (3, "S"),
    (3, "P"),
    (3, "R"),
    (4, "V"),
    (4, "I"),
    (4, "T"),
    (4, "C")
])
def test_nocaute_permanente(numero, vertice):

    grafo, parametros = carregar_modelo(numero)

    resultado, equacoes = simular(
        grafo, parametros, vertice
    )

    indice = grafo["vertices"].index(vertice)

    assert resultado.success

    assert equacoes[vertice] == 0

    assert np.allclose(
        resultado.y[indice],
        0
    )

    assert np.all(np.isfinite(resultado.y))

    assert np.min(resultado.y) >= -1e-7

    for expressao in equacoes.values():

        assert Symbol(vertice) not in (
            expressao.free_symbols
        )


def test_nocaute_invalido():

    grafo, _ = carregar_modelo(1)

    equacoes = gerar_edos(grafo)

    with pytest.raises(ValueError):

        aplicar_nocaute(equacoes, "X")


def test_crescimento_sem_inibicao():

    grafo, parametros = carregar_modelo(2)

    resultado, _ = simular(
        grafo, parametros, "B"
    )

    A0 = parametros["iniciais"]["A"]

    r_A = parametros["taxas"]["r_A"]

    esperado = A0 * np.exp(
        r_A * resultado.t
    )

    indice = grafo["vertices"].index("A")

    np.testing.assert_allclose(
        resultado.y[indice],
        esperado,
        rtol=1e-6,
        atol=1e-8
    )
