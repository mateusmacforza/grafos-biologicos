
from sympy import Symbol, Integer
from .leitor_grafo import validar_grafo


def gerar_edos(grafo):

    validar_grafo(grafo)

    simbolos = {
        v: Symbol(v)
        for v in grafo["vertices"]
    }

    equacoes = {
        v: Integer(0)
        for v in simbolos
    }

    for aresta in grafo["arestas"]:

        origem = aresta["origem"]
        destino = aresta["destino"]
        tipo = aresta["tipo"]

        A = simbolos[origem]
        B = simbolos[destino]
        k = Symbol(aresta["rate"])

        
        termo = k * A

        for p in aresta.get("pos", []):
            termo *= simbolos[p]

        for n in aresta.get("neg", []):
            termo /= (
                1 + Symbol("K_" + n) * simbolos[n]
            )

        if tipo == "+":
            equacoes[destino] += termo

        elif tipo == "-":

            if origem != destino:
                termo *= B

            equacoes[destino] -= termo

        
        elif tipo == "-+":
            equacoes[origem] -= termo
            equacoes[destino] += termo

    return equacoes
