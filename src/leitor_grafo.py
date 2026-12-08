
import json


def validar_grafo(grafo):

    if "vertices" not in grafo or "arestas" not in grafo:
        raise ValueError("O grafo deve conter vertices e arestas.")

    vertices = grafo["vertices"]
    arestas = grafo["arestas"]

    if not isinstance(vertices, list):
        raise ValueError("Vertices deve ser uma lista.")

    if not isinstance(arestas, list):
        raise ValueError("Arestas deve ser uma lista.")

    for v in vertices:
        if not isinstance(v, str) or not v.isidentifier():
            raise ValueError(f"Vertice invalido: {v}")

    if len(vertices) != len(set(vertices)):
        raise ValueError("Existem vertices duplicados.")

    conjunto_vertices = set(vertices)

    tipos_validos = {"+", "-", "-+"}

    for aresta in arestas:

        campos = ["origem", "destino", "tipo", "rate"]

        for campo in campos:
            if campo not in aresta:
                raise ValueError(f"Campo obrigatorio ausente: {campo}")

        origem = aresta["origem"]
        destino = aresta["destino"]
        tipo = aresta["tipo"]
        rate = aresta["rate"]

        if origem not in conjunto_vertices:
            raise ValueError(f"Origem inexistente: {origem}")

        if destino not in conjunto_vertices:
            raise ValueError(f"Destino inexistente: {destino}")

        if tipo not in tipos_validos:
            raise ValueError(f"Tipo de aresta invalido: {tipo}")

        if not isinstance(rate, str) or not rate.isidentifier():
            raise ValueError(f"Taxa invalida: {rate}")

        if rate in conjunto_vertices:
            raise ValueError(f"Taxa conflita com vertice: {rate}")

        if tipo == "-+" and origem == destino:
            raise ValueError("Diferenciacao exige vertices distintos.")

        for campo in ["pos", "neg"]:

            moduladores = aresta.get(campo, [])

            if not isinstance(moduladores, list):
                raise ValueError(f"{campo} deve ser uma lista.")

            for modulador in moduladores:
                if modulador not in conjunto_vertices:
                    raise ValueError(
                        f"Modulador inexistente: {modulador}"
                    )

                if campo == "neg":
                    if "K_" + modulador in conjunto_vertices:
                        raise ValueError("Conflito no parametro de inibicao.")


def carregar_grafo(caminho):

    with open(caminho, encoding="utf-8") as arquivo:
        grafo = json.load(arquivo)

    validar_grafo(grafo)

    return grafo
