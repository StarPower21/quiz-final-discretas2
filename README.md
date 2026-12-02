# quiz-final-discretas2

Proyecto final (Quiz final / Laboratorio 5) de **Matemáticas Discretas II** – Universidad del Valle, sede Tuluá.
Optimización de rutas mediante algoritmos de grafos (Dijkstra) e inteligencia artificial local.

**Docente:** Luis Germán Toro Pareja
**Número de grupo:** _(por completar)_

## Integrantes

| Nombre | Código |
|---|---|
| Dayan Stefany Marulanda Pulido | 202477427 |
| Schneider Álvarez Gil | 202569328 |
| Juan Alejandro Marquez | 202559853 |



## Estructura

```
src/
  grafo.py        # grafo original (8 nodos) con listas de adyacencia
  dijkstra.py     # implementación propia de Dijkstra
  generador.py    # grafos conexos de 50, 100 y 500 vértices
  medicion.py     # medición de tiempos y CSV
  graficas.py     # gráficas a partir del CSV
  agente.py       # agente IA local (Ollama + qwen2.5:0.5b-instruct)
pruebas/
  test_dijkstra.py
datos/grafos_generados/
resultados/graficas/
docs/conceptual.md  # BFS, DFS, Kruskal, Prim, Fleury, flujo máximo (solo conceptual)
```

## Instalación

<!-- TODO: completar -->
1. Instalar Python 3.
2. `pip install -r requirements.txt`
3. Instalar Ollama y ejecutar `ollama pull qwen2.5:0.5b-instruct`.
4. Verificar que el servicio esté disponible en `http://localhost:11434`.

## Ejecución

<!-- TODO: completar con los comandos reales (Dijkstra, pruebas, medición, gráficas, agente). -->
