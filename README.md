# quiz-final-discretas2

Proyecto final (Quiz final / Laboratorio 5) de **Matemáticas Discretas II** – Universidad del Valle, sede Tuluá.
Optimización de rutas mediante algoritmos de grafos (Dijkstra) e inteligencia artificial local.

**Docente:** Luis Germán Toro Pareja
**Número de grupo:** 51

## Integrantes

| Nombre | Código |
|---|---|
| Dayan Stefany Marulanda Pulido | 202477427 |
| Schneider Álvarez Gil | 202569328 |
| Juan Alejandro Marquez | 202559853 |

## Estructura

```
src/
  grafo.py              # grafo original (8 nodos) con listas de adyacencia
  dijkstra.py           # implementación propia de Dijkstra (selección lineal y heapq)
  tabla_iteraciones.py  # tabla de iteraciones de Dijkstra de P a V
  generador.py          # grafos conexos de 50, 100 y 500 vértices
  medicion.py           # medición de tiempos y CSV
  graficas.py           # gráficas a partir del CSV
  agente.py             # agente IA local (Ollama + qwen2.5:0.5b-instruct)
  Consistencia.py       # prueba de consistencia del agente
pruebas/
  test_dijkstra.py      # pruebas automatizadas de Dijkstra
datos/grafos_generados/ # grafo_50.csv, grafo_100.csv, grafo_500.csv
resultados/             # mediciones, tabla de iteraciones, consistencia del agente
resultados/graficas/    # gráficas de tiempo vs. número de vértices
docs/conceptual.md      # BFS, DFS, Kruskal, Prim, Fleury, flujo máximo (solo conceptual)
```

## Instalación

Se necesita **Python 3** (las mediciones se hicieron con Python 3.14 en Windows 11) y **Ollama**.

1. Instalar Python 3 desde https://www.python.org/downloads/.
2. Abrir una terminal en la carpeta raíz del repositorio e instalar las librerías de apoyo (matplotlib para las gráficas y requests para hablar con Ollama):

```
pip install -r requirements.txt
```

3. Instalar Ollama desde https://ollama.com/download y descargar el modelo:

```
ollama pull qwen2.5:0.5b-instruct
```

4. Probar el modelo:

```
ollama run qwen2.5:0.5b-instruct
```

5. Comprobar que el servicio local responde abriendo http://localhost:11434 en el navegador (debe decir "Ollama is running"). Si no responde, iniciarlo con:

```
ollama serve
```

## Ejecución

Todos los comandos se escriben **desde la carpeta raíz del repositorio**. En Windows, si `python` no se reconoce, se puede usar `py`.

### Dijkstra sobre el grafo original

Resuelve P → V con las dos versiones (selección lineal y heapq) y muestra ruta, costo, orden de extracción, distancias y predecesores:

```
python src/dijkstra.py
```

Muestra la tabla de iteraciones de P a V y la guarda en `resultados/tabla_iteraciones.csv`:

```
python src/tabla_iteraciones.py
```

### Pruebas automatizadas

```
python -m unittest discover -s pruebas -v
```

### Medición de tiempos

Genera los grafos de 50, 100 y 500 vértices en `datos/grafos_generados/` (semilla fija, conexos y con pesos positivos):

```
python src/generador.py
```

Mide los tiempos de las dos versiones de Dijkstra (30 repeticiones por grafo) y guarda `resultados/mediciones.csv` y `resultados/mediciones_detalle.csv`:

```
python src/medicion.py
```

Dibuja las gráficas a partir del CSV y las guarda en `resultados/graficas/`:

```
python src/graficas.py
```

### Agente de IA local

Ollama debe estar activo antes de abrir el agente.

```
python src/agente.py
```

El agente muestra un menú:

1. **Consultar ruta:** se puede escribir solo el par (`P a V`, `C a A`) o una pregunta completa (`¿Cuál es la ruta de menor costo entre P y V?`). Después se pueden hacer preguntas sobre esa ruta, por ejemplo `¿Cuál es el costo total de la ruta encontrada?`, `¿Qué nodos fueron seleccionados durante la ejecución de Dijkstra?` o `¿Qué sucede si aumento el peso de la arista D–F a 500?` (Python vuelve a ejecutar Dijkstra sobre una copia del grafo, sin cambiar el grafo actual). Para volver al menú se deja la línea vacía o se escribe `volver`.
2. **Cambiar peso de una arista:** cambia el peso en el grafo actual; las consultas siguientes usan el grafo actualizado.
3. **Restaurar grafo original.**
4. **Analizar código:** el modelo revisa un archivo del proyecto (por ejemplo `src/dijkstra.py`) junto con el resultado de las pruebas automatizadas.
5. **Salir.**

La ruta y el costo siempre los calcula Python con nuestra implementación de Dijkstra; el modelo solo redacta la explicación con esos datos.

### Prueba de consistencia del agente

Hace 13 consultas con distintos pares de origen y destino (algunas con pesos cambiados), compara la respuesta del agente con Dijkstra y guarda la tabla con la precisión en `resultados/consistencia_agente.csv`:

```
python src/Consistencia.py
```
