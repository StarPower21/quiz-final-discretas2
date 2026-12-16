# Integrante1: Dayan Stefany Marulanda Pulido – 202477427
# Integrante2: Schneider Álvarez Gil – 202569328
# Integrante3: Juan Alejandro Marquez – 202559853
#
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5 (Quiz final)

# Propósito: generar los grafos de prueba para medir el rendimiento de
# Dijkstra. Cada grafo es no dirigido, CONEXO y con pesos positivos, y se
# genera con una semilla fija para que siempre salga exactamente el mismo.
#
# Construcción de un grafo de n vértices (N1, N2, ..., Nn):
#   1. Se barajan los vértices y cada uno, desde el segundo, se une con un
#      vértice anterior escogido al azar. Así se forma un árbol de n - 1
#      aristas que conecta todos los vértices (el grafo queda conexo).
#   2. Se agregan aristas extra al azar, sin repetir pares ni crear lazos,
#      hasta llegar al número de aristas que pide el grado promedio.
#
# Los grafos se guardan en datos/grafos_generados/ como CSV (u,v,peso).

import csv
import os
import random

from grafo import agregar_arista, agregar_vertice, contar_aristas

TAMANOS = [50, 100, 500]        # número de vértices de los grafos generados
SEMILLA = 2026                  # semilla fija para repetir los mismos grafos
GRADO_PROMEDIO = 6              # aristas por vértice en promedio (2|E| / |V|)
PESO_MINIMO = 1
PESO_MAXIMO = 1000

CARPETA_GRAFOS = os.path.join(os.path.dirname(__file__), "..", "datos",
                              "grafos_generados")


# Descripción de la función: genera un grafo no dirigido, conexo y con pesos
#   positivos de n vértices.
# Parámetros:
#   n              -> número de vértices (entero >= 2).
#   semilla        -> semilla del generador aleatorio (mismo valor, mismo grafo).
#   grado_promedio -> grado promedio deseado; define |E| = n * grado / 2.
#   peso_minimo, peso_maximo -> rango de los pesos enteros de las aristas.
# Resultado: tupla (grafo, aristas), donde grafo es el diccionario de listas
#   de adyacencia y aristas la lista de tuplas (u, v, peso).
# Ejemplo: grafo, aristas = generar_grafo_conexo(50)
#          -> len(grafo) = 50, len(aristas) = 150
def generar_grafo_conexo(n, semilla=SEMILLA, grado_promedio=GRADO_PROMEDIO,
                         peso_minimo=PESO_MINIMO, peso_maximo=PESO_MAXIMO):
    if n < 2:
        raise ValueError("El grafo debe tener al menos 2 vértices.")
    if peso_minimo <= 0:
        raise ValueError("Los pesos deben ser positivos.")

    # Un generador propio evita que otras partes del programa alteren la
    # secuencia aleatoria.
    aleatorio = random.Random(semilla)

    vertices = [f"N{i}" for i in range(1, n + 1)]
    grafo = {}
    for vertice in vertices:
        agregar_vertice(grafo, vertice)

    aristas = []
    pares_usados = set()    # pares {u, v} ya unidos, para no repetir aristas

    # Paso 1: árbol aleatorio que garantiza que el grafo sea conexo.
    orden = vertices[:]
    aleatorio.shuffle(orden)
    for i in range(1, n):
        u = orden[i]
        v = orden[aleatorio.randrange(i)]
        peso = aleatorio.randint(peso_minimo, peso_maximo)
        agregar_arista(grafo, u, v, peso)
        aristas.append((u, v, peso))
        pares_usados.add(frozenset((u, v)))

    # Paso 2: aristas extra hasta alcanzar el grado promedio pedido, sin pasar
    # del máximo posible en un grafo simple, n(n - 1) / 2.
    maximo_aristas = n * (n - 1) // 2
    objetivo = min(n * grado_promedio // 2, maximo_aristas)
    while len(aristas) < objetivo:
        u, v = aleatorio.sample(vertices, 2)
        par = frozenset((u, v))
        if par in pares_usados:
            continue
        peso = aleatorio.randint(peso_minimo, peso_maximo)
        agregar_arista(grafo, u, v, peso)
        aristas.append((u, v, peso))
        pares_usados.add(par)

    return grafo, aristas


# Descripción de la función: calcula la densidad de un grafo no dirigido,
#   es decir, la fracción de aristas presentes respecto al máximo posible.
# Parámetros:
#   grafo -> diccionario de listas de adyacencia.
# Resultado: número entre 0 y 1: 2|E| / (|V| (|V| - 1)).
# Ejemplo: calcular_densidad(crear_grafo_original()) -> 26 / 56 = 0.4643
def calcular_densidad(grafo):
    v = len(grafo)
    if v < 2:
        return 0.0
    return 2 * contar_aristas(grafo) / (v * (v - 1))


# Descripción de la función: verifica que todos los vértices sean alcanzables
#   desde uno cualquiera, recorriendo el grafo con una pila.
# Parámetros:
#   grafo -> diccionario de listas de adyacencia.
# Resultado: True si el grafo es conexo, False si no.
# Ejemplo: es_conexo({"A": [("B", 1)], "B": [("A", 1)], "C": []}) -> False
def es_conexo(grafo):
    if not grafo:
        return True
    inicio = next(iter(grafo))
    visitados = {inicio}
    pila = [inicio]
    while pila:
        actual = pila.pop()
        for vecino, _ in grafo[actual]:
            if vecino not in visitados:
                visitados.add(vecino)
                pila.append(vecino)
    return len(visitados) == len(grafo)


# Descripción de la función: guarda las aristas de un grafo en un CSV con
#   columnas u, v, peso.
# Parámetros:
#   aristas -> lista de tuplas (u, v, peso).
#   ruta    -> ruta del archivo CSV que se va a escribir.
# Resultado: no retorna nada; crea o reemplaza el archivo.
# Ejemplo: guardar_grafo(aristas, "datos/grafos_generados/grafo_50.csv")
def guardar_grafo(aristas, ruta):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["u", "v", "peso"])
        for u, v, peso in aristas:
            escritor.writerow([u, v, peso])


# Descripción de la función: lee un grafo guardado con guardar_grafo.
# Parámetros:
#   ruta -> ruta del archivo CSV con columnas u, v, peso.
# Resultado: diccionario de listas de adyacencia.
# Ejemplo: cargar_grafo("datos/grafos_generados/grafo_50.csv") -> {"N1": [...], ...}
def cargar_grafo(ruta):
    grafo = {}
    with open(ruta, newline="", encoding="utf-8") as archivo:
        for fila in csv.DictReader(archivo):
            agregar_arista(grafo, fila["u"], fila["v"], int(fila["peso"]))
    return grafo


# Descripción de la función: ruta del CSV donde se guarda el grafo de n
#   vértices.
# Parámetros:
#   n -> número de vértices.
# Resultado: ruta del archivo (str).
# Ejemplo: ruta_grafo(50) -> ".../datos/grafos_generados/grafo_50.csv"
def ruta_grafo(n):
    return os.path.join(CARPETA_GRAFOS, f"grafo_{n}.csv")


# Descripción de la función: genera los grafos de todos los tamaños, verifica
#   que sean conexos y los guarda en datos/grafos_generados/.
# Parámetros:
#   tamanos -> lista con el número de vértices de cada grafo.
#   semilla -> semilla fija usada para todos los grafos.
# Resultado: diccionario {n: grafo}.
# Ejemplo: generar_todos() -> {50: {...}, 100: {...}, 500: {...}}
def generar_todos(tamanos=TAMANOS, semilla=SEMILLA):
    grafos = {}
    for n in tamanos:
        grafo, aristas = generar_grafo_conexo(n, semilla)
        if not es_conexo(grafo):
            raise RuntimeError(f"El grafo de {n} vértices no quedó conexo.")
        guardar_grafo(aristas, ruta_grafo(n))
        grafos[n] = grafo
    return grafos


if __name__ == "__main__":
    for n, g in generar_todos().items():
        print(f"|V| = {n:>3}  |E| = {contar_aristas(g):>4}  "
              f"densidad = {calcular_densidad(g):.4f}  "
              f"conexo = {es_conexo(g)}  -> {os.path.normpath(ruta_grafo(n))}")
