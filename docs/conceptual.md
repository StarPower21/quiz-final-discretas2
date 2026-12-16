# Análisis conceptual de algoritmos

> Según la aclaración del docente, en este proyecto **solo Dijkstra se implementa**.
> Los siguientes algoritmos se trabajan únicamente con explicación y, si aplica,
> un ejemplo pequeño hecho a mano (sin código).

## BFS (búsqueda en anchura)
<!-- TODO: recorrido por niveles; camino con menor número de aristas en un grafo
no ponderado o con pesos iguales; por qué no garantiza el menor costo en un grafo
ponderado. Solo explicación conceptual, NO se implementa. -->
### Idea

BFS explora el grafo por niveles. Primero visita el origen, luego todos sus vecinos directos (nivel 1), luego los vecinos de estos que aún no se hayan visitado (nivel 2), y así sucesivamente. Usa una **cola FIFO** y un registro de vértices visitados.

Como cada nivel se agota antes de pasar al siguiente, el primer momento en que BFS alcanza un vértice es por el camino con **menos aristas**. Por eso resuelve caminos mínimos en grafos **no ponderados** o con **todos los pesos iguales**.

- **Complejidad:** O(V + E)
- **Estructura clave:** cola (FIFO)

### Demostración sobre el grafo del proyecto

Origen **P**, destino **V**. Los vecinos se atienden en orden alfabético.

| Paso | Vértice que sale de la cola | Vértices nuevos | Cola resultante |
|---|---|---|---|
| 0 | (inicio) | P | [P] |
| 1 | P | A, B | [A, B] |
| 2 | A | C, D | [B, C, D] |
| 3 | B | E | [C, D, E] |
| 4 | C | F | [D, E, F] |
| 5 | D | ninguno | [E, F] |
| 6 | E | V | [F, V] |
| 7–8 | F, V | ninguno | [ ] |

| Nivel | Vértices |
|---|---|
| 0 | P |
| 1 | A, B |
| 2 | C, D, E |
| 3 | F, V |

V aparece en el nivel 3, y el camino con menos aristas es **P–B–E–V (3 aristas)**. Es además el único camino de 3 aristas, porque la única forma de llegar a V en tres pasos es pasar por E, y E solo es vecino de B entre los vértices del nivel 1.

El orden de atención de los vecinos puede cambiar qué vértice "descubre" a otro (por ejemplo, D podría haber sido descubierto por B en lugar de A), pero los niveles y la cantidad mínima de aristas no cambian.


## DFS (búsqueda en profundidad)
<!-- TODO: orden de exploración; explicar que no garantiza el camino de menor
costo. Solo explicación conceptual, NO se implementa. -->
### Idea

DFS avanza lo más lejos posible por una rama antes de retroceder (*backtracking*). Usa una **pila**, explícita o implícita mediante la recursión, y un registro de vértices visitados.

Su orden de exploración depende solo de la estructura del grafo y del orden en que se atienden los vecinos. **No mira los pesos**, así que no garantiza el camino con menos aristas ni el de menor costo. Su utilidad está en otras tareas: detectar ciclos, hallar componentes conexas, puentes y puntos de articulación, u obtener un orden topológico en grafos dirigidos acíclicos.

- **Complejidad:** O(V + E)
- **Estructura clave:** pila (o recursión)

### Demostración sobre el grafo del proyecto

Origen **P**. Los vecinos se atienden en orden alfabético.

| Orden de visita | Vértice | Descubierto desde |
|---|---|---|
| 1 | P | (origen) |
| 2 | A | P |
| 3 | C | A |
| 4 | D | C |
| 5 | B | D |
| 6 | E | B |
| 7 | F | E |
| 8 | V | F |

Desde P se entra a A (el primer vecino), desde A a C, desde C a D, desde D a B (A y C ya estaban visitados), desde B a E, desde E a F y desde F a V. Al llegar a V ya están los 8 vértices visitados, y la pila se vacía retrocediendo hasta P.

Las aristas del árbol DFS son P–A, A–C, C–D, D–B, B–E, E–F y F–V. Las otras 6 aristas (P–B, A–D, C–F, D–E, D–F y E–V) son de retroceso, y su existencia revela que el grafo tiene ciclos.

## Kruskal y Prim
<!-- TODO: árbol de expansión mínima; conectan todos los vértices con costo total
mínimo pero no resuelven directamente el camino P–V; por qué Kruskal no reemplaza
a Dijkstra. -->
### Idea

Ambos resuelven el problema del **árbol de expansión mínima** (AEM): en un grafo conexo, no dirigido y ponderado, elegir el subconjunto de aristas que **conecta todos los vértices**, sin ciclos, con el **menor costo total**. Un árbol con V vértices tiene V − 1 aristas (aquí, 7).

Los dos son algoritmos voraces y su corrección se apoya en la propiedad del corte: la arista más barata que cruza cualquier partición del grafo pertenece a algún AEM.

| | Kruskal | Prim |
|---|---|---|
| Razona sobre | aristas | vértices |
| Cómo avanza | ordena las aristas y añade la más barata que no forme ciclo | hace crecer un árbol desde un vértice, añadiendo la arista más barata que lo conecte con un vértice nuevo |
| Estructura clave | Union-Find | cola de prioridad |
| Complejidad | O(E log E) | O(E log V) |

### Demostración con Kruskal

Aristas en orden creciente de peso. Los empates (250 y 350) se tomaron en el orden de la lista del proyecto; otro desempate no cambia el costo total.

| # | Arista | Peso | Decisión | Costo acumulado |
|---|---|---|---|---|
| 1 | D–F | 180 | acepta | 180 |
| 2 | B–D | 220 | acepta | 400 |
| 3 | C–D | 250 | acepta | 650 |
| 4 | E–F | 250 | acepta | 900 |
| 5 | D–E | 300 | rechaza (cierra el ciclo D–F–E) | 900 |
| 6 | P–A | 350 | acepta | 1250 |
| 7 | E–V | 350 | acepta | 1600 |
| 8 | F–V | 390 | rechaza (cierra el ciclo E–F–V) | 1600 |
| 9 | A–C | 400 | acepta (une {P, A} con el resto) | **2000** |

Con 7 aristas aceptadas el algoritmo se detiene. El AEM es {D–F, B–D, C–D, E–F, P–A, E–V, A–C}, con **costo total 2000**.

### Demostración con Prim (desde P)

| Paso | Vértice añadido | Arista usada | Peso | Costo acumulado |
|---|---|---|---|---|
| 1 | A | P–A | 350 | 350 |
| 2 | C | A–C | 400 | 750 |
| 3 | D | C–D | 250 | 1000 |
| 4 | F | D–F | 180 | 1180 |
| 5 | B | B–D | 220 | 1400 |
| 6 | E | E–F | 250 | 1650 |
| 7 | V | E–V | 350 | **2000** |

Prim llega al mismo árbol y al mismo costo que Kruskal.

## Fleury
<!-- TODO: recorrido euleriano; comprobar condiciones de existencia en el grafo
del ejercicio (grados de los vértices); busca recorrer aristas, no minimizar
distancia. -->
### Idea

Fleury construye un **recorrido euleriano**: un camino que usa **cada arista exactamente una vez**. Si termina donde empezó se llama circuito; si no, camino. Su regla central es no cruzar un **puente** (una arista cuya eliminación desconecta lo que falta por recorrer) salvo que no haya otra opción, y eliminar cada arista una vez recorrida. Su complejidad es aproximadamente O(E²).

### Condiciones de existencia

Con el grafo conexo en sus aristas, depende del número de vértices de grado impar:

| Vértices de grado impar | Resultado |
|---|---|
| 0 | existe un circuito euleriano |
| 2 | existe un camino euleriano (de un impar al otro) |
| cualquier otro número | no existe recorrido euleriano |

### Comprobación en el grafo del proyecto

| Vértice | P | A | B | C | D | E | F | V |
|---|---|---|---|---|---|---|---|---|
| Grado | 2 | 3 | 3 | 3 | 5 | 4 | 4 | 2 |

La suma de grados es 26, igual a 2 × 13 aristas. El grafo es conexo (BFS alcanza los 8 vértices) y tiene **4 vértices de grado impar: A, B, C y D**. Por tanto no existe circuito ni camino euleriano, y **Fleury no puede aplicarse directamente a este grafo**.

### Recorrer aristas no es minimizar distancia

Fleury solo se ocupa de cubrir todas las aristas; no considera los pesos. Si existiera un recorrido euleriano, su costo sería siempre la suma de todos los pesos, **4760**, sin importar el orden. Eso lo distingue de Dijkstra (minimiza la distancia a un destino) y del AEM (minimiza el costo de conectar los vértices).


## Flujo máximo
<!-- TODO: red con capacidades y flujo máximo entre origen y destino (ejemplo
pequeño); no confundir capacidad con distancia. -->
### Idea

Una **red de flujo** es un grafo dirigido donde cada arista tiene una **capacidad**, con un vértice **origen** (fuente) y uno **destino** (sumidero). Un flujo es válido si ninguna arista supera su capacidad y, en cada vértice intermedio, lo que entra es igual a lo que sale. El **flujo máximo** es la mayor cantidad que se puede enviar del origen al destino.

El método de **Ford-Fulkerson** busca **caminos de aumento** en el **grafo residual** (capacidad aún disponible, más la posibilidad de deshacer flujo ya enviado) y envía por cada uno tanto flujo como permita su arista más estrecha. **Edmonds-Karp** elige siempre el camino con menos aristas, usando BFS, y tiene complejidad O(V·E²). El **teorema del flujo máximo y corte mínimo** dice que el flujo máximo es igual a la capacidad del corte mínimo.

### No confundir capacidad con distancia

| | Dijkstra (grafo del proyecto) | Flujo máximo |
|---|---|---|
| Qué significa el número de la arista | distancia o costo de recorrerla | cuánto puede pasar por ella |
| Dirección | no dirigido | dirigido |
| A lo largo de un camino, el valor | se **suma** | se toma el **mínimo** (cuello de botella) |
| Objetivo | un camino de costo mínimo | la mayor cantidad posible, repartida en varios caminos |
| Un valor mayor es | peor | mejor |

Por eso los pesos del grafo del proyecto, que son distancias, no pueden leerse como capacidades sin redefinir el problema.

### Ejemplo pequeño

Red independiente del grafo del proyecto, con origen **S** y destino **T**:

| Arista | Capacidad |
|---|---|
| S→X | 4 |
| S→Y | 3 |
| X→Y | 2 |
| X→T | 3 |
| Y→T | 5 |

| Iteración | Camino de aumento (BFS) | Cuello de botella | Flujo total |
|---|---|---|---|
| 1 | S→X→T | 3 | 3 |
| 2 | S→Y→T | 3 | 6 |
| 3 | S→X→Y→T | 1 | 7 |
| 4 | no existe camino | — | fin |

Flujo final por arista: S→X 4/4, S→Y 3/3, X→Y 1/2, X→T 3/3, Y→T 4/5. En X entran 4 y salen 1 + 3; en Y entran 3 + 1 y salen 4, así que se cumple la conservación.

El **flujo máximo es 7**. Coincide con el corte mínimo {S} | {X, Y, T}, cuyas aristas salientes suman 4 + 3 = 7, lo que confirma que no se puede enviar más. Nótese que el flujo se reparte por tres caminos distintos, mientras que en Dijkstra se busca uno solo.

## Resumen comparativo

| Algoritmo | Qué resuelve | Estructura clave | Complejidad | Resultado en el grafo del proyecto |
|---|---|---|---|---|
| BFS | camino con menos aristas | cola | O(V + E) | P–B–E–V (3 aristas, 1370) |
| DFS | exploración en profundidad | pila / recursión | O(V + E) | P–A–C–D–B–E–F–V (7 aristas, 2360) |
| Kruskal | árbol de expansión mínima | Union-Find | O(E log E) | costo 2000 |
| Prim | árbol de expansión mínima | cola de prioridad | O(E log V) | costo 2000 |
| Fleury | recorrido euleriano | detección de puentes | ≈ O(E²) | no aplicable (4 vértices impares) |
| Flujo máximo (Edmonds-Karp) | máximo envío origen → destino | grafo residual + BFS | O(V·E²) | ejemplo independiente: flujo 7 |
| Dijkstra | camino de menor costo | cola de prioridad | O((V + E) log V) | P–B–D–F–V (1310) |

