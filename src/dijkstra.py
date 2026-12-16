# Integrante1: Dayan Stefany Marulanda Pulido – 202477427
# Integrante2: Schneider Álvarez Gil – 202569328
# Integrante3: Juan Alejandro Marquez – 202559853
#
# Docente: Luis Germán Toro Pareja
# Número de grupo: 51
# Laboratorio 5 (Quiz final)

# Propósito: implementación del algoritmo de Dijkstra para
# encontrar el camino de costo mínimo entre un origen y un destino en un grafo
# ponderado con pesos NO negativos.
#
# Ambas versiones devuelven un diccionario con:
#   "existe_ruta"           -> True / False
#   "ruta"                  -> lista de vértices desde origen hasta destino
#                              ([] si no hay ruta)
#   "costo"                 -> costo total (INFINITO si no hay ruta)
#   "distancias"            -> distancia final conocida de cada vértice
#   "predecesores"          -> predecesor de cada vértice (None si no tiene)
#   "orden_extraccion"      -> vértices en el orden en que quedaron fijados
#   "nodos_extraidos"       -> cantidad de vértices extraídos / seleccionados
#   "relajaciones_exitosas" -> cantidad de veces que se mejoró una distancia

import heapq

INFINITO = float("inf")


# Descripción de la función: verifica que ninguna arista tenga peso negativo,
#   porque Dijkstra no funciona correctamente con pesos negativos.
# Parámetros:
#   grafo -> diccionario de listas de adyacencia {vertice: [(vecino, peso)]}.
# Resultado: no retorna nada si todo está bien; lanza ValueError si encuentra
#   un peso negativo.
# Ejemplo: validar_pesos({"A": [("B", -5)], "B": []}) -> ValueError
def validar_pesos(grafo):
    for vertice in grafo:
        for vecino, peso in grafo[vertice]:
            if peso < 0:
                raise ValueError(
                    f"Dijkstra no admite pesos negativos: la arista "
                    f"{vertice}–{vecino} tiene peso {peso}."
                )


# Descripción de la función: comprueba que el grafo sea válido para Dijkstra
#   y que el origen y el destino existan.
# Parámetros:
#   grafo   -> diccionario de listas de adyacencia.
#   origen  -> vértice de partida (str).
#   destino -> vértice de llegada (str).
# Resultado: no retorna nada; lanza ValueError si algo no es válido.
# Ejemplo: validar_entrada(g, "P", "X") -> ValueError (X no existe)
def validar_entrada(grafo, origen, destino):
    if origen not in grafo:
        raise ValueError(f"El vértice de origen '{origen}' no existe en el grafo.")
    if destino not in grafo:
        raise ValueError(f"El vértice de destino '{destino}' no existe en el grafo.")
    validar_pesos(grafo)


# Descripción de la función: reconstruye la ruta desde el origen hasta el
#   destino siguiendo los predecesores hacia atrás (destino -> ... -> origen)
#   y luego invirtiendo la lista.
# Parámetros:
#   predecesores -> diccionario {vertice: predecesor o None}.
#   origen       -> vértice de partida (str).
#   destino      -> vértice de llegada (str).
# Resultado: lista con la ruta; lista vacía si el destino no fue alcanzado.
# Ejemplo: reconstruir_ruta({"P": None, "B": "P", "D": "B"}, "P", "D")
#          -> ["P", "B", "D"]
def reconstruir_ruta(predecesores, origen, destino):
    ruta = []
    actual = destino
    while actual is not None:
        ruta.append(actual)
        actual = predecesores[actual]
    ruta.reverse()

    # Si la ruta no empieza en el origen, el destino nunca se alcanzó.
    if ruta[0] != origen:
        return []
    return ruta


# Descripción de la función: arma el diccionario de resultados que devuelven
#   las dos versiones de Dijkstra.
# Parámetros:
#   origen, destino        -> vértices de la consulta.
#   distancias             -> diccionario de distancias finales.
#   predecesores           -> diccionario de predecesores.
#   orden_extraccion       -> lista de vértices en el orden en que se fijaron.
#   relajaciones_exitosas  -> número de relajaciones que mejoraron distancias.
# Resultado: diccionario con todos los campos descritos al inicio del archivo.
# Ejemplo: armar_resultado("P", "P", {"P": 0}, {"P": None}, ["P"], 0)
#          -> {"existe_ruta": True, "ruta": ["P"], "costo": 0, ...}
def armar_resultado(origen, destino, distancias, predecesores,
                    orden_extraccion, relajaciones_exitosas):
    ruta = reconstruir_ruta(predecesores, origen, destino)
    existe_ruta = len(ruta) > 0
    return {
        "existe_ruta": existe_ruta,
        "ruta": ruta,
        "costo": distancias[destino] if existe_ruta else INFINITO,
        "distancias": distancias,
        "predecesores": predecesores,
        "orden_extraccion": orden_extraccion,
        "nodos_extraidos": len(orden_extraccion),
        "relajaciones_exitosas": relajaciones_exitosas,
    }


# Descripción de la función: Dijkstra con SELECCIÓN LINEAL. En cada iteración
#   se recorre todo el grafo para escoger el vértice no fijado con menor
#   distancia provisional. Complejidad O(V^2 + E).
# Parámetros:
#   grafo   -> diccionario de listas de adyacencia, pesos >= 0.
#   origen  -> vértice de partida (str).
#   destino -> vértice de llegada (str).
# Resultado: diccionario con existe_ruta, ruta, costo, distancias,
#   predecesores, orden_extraccion, nodos_extraidos y relajaciones_exitosas.
# Ejemplo: dijkstra(crear_grafo_original(), "P", "V")
#          -> ruta = ["P", "B", "D", "F", "V"], costo = 1310
def dijkstra(grafo, origen, destino):
    validar_entrada(grafo, origen, destino)

    # Paso 1: distancia 0 al origen e infinito a los demás; sin predecesores.
    distancias = {}
    predecesores = {}
    for vertice in grafo:
        distancias[vertice] = INFINITO
        predecesores[vertice] = None
    distancias[origen] = 0

    fijados = set()          # vértices con distancia definitiva
    orden_extraccion = []
    relajaciones_exitosas = 0

    while len(fijados) < len(grafo):
        # Paso 2: seleccionar (lineal) el vértice no fijado de menor distancia.
        actual = None
        menor = INFINITO
        for vertice in grafo:
            if vertice not in fijados and distancias[vertice] < menor:
                menor = distancias[vertice]
                actual = vertice

        # Si no queda ningún vértice alcanzable, se termina.
        if actual is None:
            break

        fijados.add(actual)
        orden_extraccion.append(actual)

        # Paso 3: detenerse cuando el destino queda fijado como definitivo.
        if actual == destino:
            break

        # Paso 4: relajar las aristas del vértice actual.
        for vecino, peso in grafo[actual]:
            if vecino in fijados:
                continue
            nueva_distancia = distancias[actual] + peso
            if nueva_distancia < distancias[vecino]:
                distancias[vecino] = nueva_distancia
                predecesores[vecino] = actual   # Paso 5: registrar predecesor
                relajaciones_exitosas += 1

    return armar_resultado(origen, destino, distancias, predecesores,
                           orden_extraccion, relajaciones_exitosas)


# Descripción de la función: Dijkstra con COLA DE PRIORIDAD (heapq). En lugar
#   de recorrer todo el grafo, se saca del montículo el par (distancia, vértice)
#   más pequeño. Complejidad O((V + E) log V).
#   Un vértice puede quedar varias veces en el montículo con distancias
#   viejas; esas entradas se ignoran si el vértice ya estaba fijado.
# Parámetros:
#   grafo   -> diccionario de listas de adyacencia, pesos >= 0.
#   origen  -> vértice de partida (str).
#   destino -> vértice de llegada (str).
# Resultado: el mismo diccionario que la función dijkstra.
# Ejemplo: dijkstra_heap(crear_grafo_original(), "P", "V")
#          -> ruta = ["P", "B", "D", "F", "V"], costo = 1310
def dijkstra_heap(grafo, origen, destino):
    validar_entrada(grafo, origen, destino)

    distancias = {}
    predecesores = {}
    for vertice in grafo:
        distancias[vertice] = INFINITO
        predecesores[vertice] = None
    distancias[origen] = 0

    fijados = set()
    orden_extraccion = []
    relajaciones_exitosas = 0

    monticulo = [(0, origen)]   # pares (distancia, vértice)

    while monticulo:
        distancia_actual, actual = heapq.heappop(monticulo)

        # Entrada vieja: el vértice ya tiene distancia definitiva.
        if actual in fijados:
            continue

        fijados.add(actual)
        orden_extraccion.append(actual)

        if actual == destino:
            break

        for vecino, peso in grafo[actual]:
            if vecino in fijados:
                continue
            nueva_distancia = distancia_actual + peso
            if nueva_distancia < distancias[vecino]:
                distancias[vecino] = nueva_distancia
                predecesores[vecino] = actual
                relajaciones_exitosas += 1
                heapq.heappush(monticulo, (nueva_distancia, vecino))

    return armar_resultado(origen, destino, distancias, predecesores,
                           orden_extraccion, relajaciones_exitosas)


# Descripción de la función: imprime de forma legible el resultado de Dijkstra.
# Parámetros:
#   resultado -> diccionario devuelto por dijkstra o dijkstra_heap.
# Resultado: no retorna nada; solo imprime en pantalla.
# Ejemplo: mostrar_resultado(dijkstra(g, "P", "V"))
#          -> "Ruta: P -> B -> D -> F -> V" ...
def mostrar_resultado(resultado):
    if resultado["existe_ruta"]:
        print("Ruta:", " -> ".join(resultado["ruta"]))
        print("Costo total:", resultado["costo"])
    else:
        print("No existe ruta entre el origen y el destino.")
    print("Orden de extracción:", ", ".join(resultado["orden_extraccion"]))
    print("Nodos extraídos:", resultado["nodos_extraidos"])
    print("Relajaciones exitosas:", resultado["relajaciones_exitosas"])
    print("Distancias:", resultado["distancias"])
    print("Predecesores:", resultado["predecesores"])

# Demostración: resuelve P -> V en el grafo original con las dos versiones de
# Dijkstra e imprime ruta, costo, orden de extracción y predecesores.
if __name__ == "__main__":
    from grafo import crear_grafo_original

    g = crear_grafo_original()
    print("=== Dijkstra (selección lineal) P -> V ===")
    mostrar_resultado(dijkstra(g, "P", "V"))
    print()
    print("=== Dijkstra (heapq) P -> V ===")
    mostrar_resultado(dijkstra_heap(g, "P", "V"))
