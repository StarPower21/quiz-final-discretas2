# Integrante1: Dayan Stefany Marulanda Pulido – 202477427
# Integrante2: Schneider Álvarez Gil – 202569328
# Integrante3: Juan Alejandro Marquez – 202559853
#
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5 (Quiz final)

# Propósito: representar el grafo del ejercicio G = (V, E) mediante listas de
# adyacencia. El grafo es no dirigido, ponderado, conexo y con pesos positivos.
#
# Estructura usada:
#   grafo = {
#       "P": [("A", 350), ("B", 520)],
#       "A": [("P", 350), ("C", 400), ("D", 600)],
#       ...
#   }
# Cada clave es un vértice y su valor es la lista de (vecino, peso).


# Aristas del grafo original y sus pesos (metros simulados).
# Cada tupla es (vértice1, vértice2, peso).
ARISTAS_ORIGINALES = [
    ("P", "A", 350),
    ("P", "B", 520),
    ("A", "C", 400),
    ("A", "D", 600),
    ("B", "D", 220),
    ("B", "E", 500),
    ("C", "D", 250),
    ("C", "F", 450),
    ("D", "F", 180),
    ("D", "E", 300),
    ("E", "F", 250),
    ("E", "V", 350),
    ("F", "V", 390),
]


# Descripción de la función: agrega un vértice al grafo si todavía no existe.
# Parámetros:
#   grafo  -> diccionario de listas de adyacencia (se modifica).
#   vertice -> nombre del vértice (str).
# Resultado: no retorna nada; el grafo queda con el vértice agregado.
# Ejemplo: g = {} ; agregar_vertice(g, "Z") -> g = {"Z": []}
def agregar_vertice(grafo, vertice):
    if vertice not in grafo:
        grafo[vertice] = []


# Descripción de la función: agrega una arista NO dirigida (en ambos sentidos)
#   entre u y v con el peso indicado. No permite pesos negativos.
# Parámetros:
#   grafo -> diccionario de listas de adyacencia (se modifica).
#   u, v  -> vértices extremos de la arista (str).
#   peso  -> costo de la arista (número >= 0).
# Resultado: no retorna nada. Lanza ValueError si el peso es negativo.
# Ejemplo: g = {} ; agregar_arista(g, "P", "A", 350)
#          -> g = {"P": [("A", 350)], "A": [("P", 350)]}
def agregar_arista(grafo, u, v, peso):
    if peso < 0:
        raise ValueError(f"La arista {u}–{v} tiene peso negativo ({peso}).")
    agregar_vertice(grafo, u)
    agregar_vertice(grafo, v)
    grafo[u].append((v, peso))
    grafo[v].append((u, peso))


# Descripción de la función: construye un grafo a partir de una lista de
#   aristas (u, v, peso).
# Parámetros:
#   aristas -> lista de tuplas (u, v, peso).
# Resultado: diccionario de listas de adyacencia.
# Ejemplo: construir_grafo([("P", "A", 350)])
#          -> {"P": [("A", 350)], "A": [("P", 350)]}
def construir_grafo(aristas):
    grafo = {}
    for u, v, peso in aristas:
        agregar_arista(grafo, u, v, peso)
    return grafo


# Descripción de la función: crea el grafo académico original de 8 vértices
#   (P, A, B, C, D, E, F, V) con sus 13 aristas.
# Parámetros: ninguno.
# Resultado: diccionario de listas de adyacencia del grafo original.
# Ejemplo: crear_grafo_original()["P"] -> [("A", 350), ("B", 520)]
def crear_grafo_original():
    return construir_grafo(ARISTAS_ORIGINALES)


# Descripción de la función: cambia el peso de la arista u–v en ambos
#   sentidos.
# Parámetros:
#   grafo      -> diccionario de listas de adyacencia (se modifica).
#   u, v       -> extremos de la arista que ya existe (str).
#   nuevo_peso -> nuevo costo de la arista (número >= 0).
# Resultado: no retorna nada. Lanza ValueError si la arista no existe o si
#   el nuevo peso es negativo.
# Ejemplo: cambiar_peso(g, "D", "F", 500) -> la arista D–F ahora pesa 500.
def cambiar_peso(grafo, u, v, nuevo_peso):
    if nuevo_peso < 0:
        raise ValueError(f"El nuevo peso de {u}–{v} es negativo ({nuevo_peso}).")
    if u not in grafo or v not in grafo:
        raise ValueError(f"La arista {u}–{v} no existe en el grafo.")

    encontrada = False
    # Se recorre la lista de u para cambiar (v, peso) y la de v para (u, peso).
    for i in range(len(grafo[u])):
        if grafo[u][i][0] == v:
            grafo[u][i] = (v, nuevo_peso)
            encontrada = True
    for i in range(len(grafo[v])):
        if grafo[v][i][0] == u:
            grafo[v][i] = (u, nuevo_peso)

    if not encontrada:
        raise ValueError(f"La arista {u}–{v} no existe en el grafo.")


# Descripción de la función: cuenta las aristas del grafo no dirigido.
#   Como cada arista aparece dos veces (u->v y v->u), se divide entre 2.
# Parámetros:
#   grafo -> diccionario de listas de adyacencia.
# Resultado: número entero de aristas |E|.
# Ejemplo: contar_aristas(crear_grafo_original()) -> 13
def contar_aristas(grafo):
    total = 0
    for vertice in grafo:
        total += len(grafo[vertice])
    return total // 2


# Descripción de la función: imprime el grafo, un vértice por línea con sus
#   vecinos y pesos.
# Parámetros:
#   grafo -> diccionario de listas de adyacencia.
# Resultado: no retorna nada; solo imprime en pantalla.
# Ejemplo: mostrar_grafo(g) -> "P: A(350), B(520)" ...
def mostrar_grafo(grafo):
    for vertice in grafo:
        vecinos = ", ".join(f"{vecino}({peso})" for vecino, peso in grafo[vertice])
        print(f"{vertice}: {vecinos}")


if __name__ == "__main__":
    g = crear_grafo_original()
    print(f"|V| = {len(g)}, |E| = {contar_aristas(g)}")
    mostrar_grafo(g)
