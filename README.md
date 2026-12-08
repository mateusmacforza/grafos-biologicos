## Objetivo

Desenvolver algoritmos para representação, análise estrutural e simulação computacional de redes de interações biológicas.

## Funcionalidades

- Leitura e validação de grafos em JSON.
- Geração automática de equações diferenciais ordinárias.
- Métrica de Centralidade de Influência Biológica (MCIB).
- Busca em largura (BFS).
- Simulação numérica utilizando SciPy.
- Simulação de nocautes individuais.
- Geração de gráficos e arquivos CSV.
- Testes automatizados.

## Gerador de EDOs

```bash
python -m src.main entradas/grafo1.json
```

## Centralidade

```bash
python -m src.centralidade entradas/grafo1.json
```

## Simulação normal

```bash
python -m src.simulacao entradas/grafo1.json parametros/grafo1.json
```

## Simulação com nocaute

```bash
python -m src.simulacao entradas/grafo1.json parametros/grafo1.json --nocaute A
```

## Análise dos resultados

```bash
python -m src.analisar_resultados
```

## Testes automatizados

```bash
python -m pytest -v
```

## Resultados

O projeto contempla quatro modelos biológicos, 15 cenários de simulação e 45 arquivos de resultados, incluindo gráficos, dados numéricos e equações diferenciais.

## Tecnologias

Python, SymPy, SciPy, NumPy, pandas, Matplotlib e Pytest.
