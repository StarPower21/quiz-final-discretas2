# Integrante1: Dayan Stefany Marulanda Pulido – 202477427
# Integrante2: Schneider Álvarez Gil – 202569328
# Integrante3: Juan Alejandro Marquez – 202559853
#
# Docente: Luis Germán Toro Pareja
# Laboratorio 5 (Quiz final)

# Propósito: agente de IA local por consola usando Ollama
# (http://localhost:11434) con el modelo qwen2.5:0.5b-instruct.
# La IA NO calcula la ruta ni modifica los resultados: Python ejecuta
# Dijkstra y le entrega al modelo los resultados estructurados.

from dijkstra import dijkstra
from grafo import crear_grafo_original, cambiar_peso
from time import perf_counter

import requests

import subprocess
import sys

URL_OLLAMA = "http://localhost:11434/api/chat"
MODELO = "qwen2.5:0.5b-instruct"

PALABRAS_CAMBIO = ("aument", "cambi", "modific", "sub", "reduc", "reduz", "disminu", "baj")

PROMPT_SISTEMA = (
    "Eres un asistente académico de Matemáticas Discretas que explica resultados del "
    "algoritmo de Dijkstra. Responde en español y en máximo 3 frases.\n"
    "Usa EXCLUSIVAMENTE los datos entregados al final. No calcules rutas ni cambies ningún número.\n"
    "- Ruta de menor costo, costo total o ambos: copia TEXTUALMENTE la línea 'Frase para copiar'.\n"
    "- Nodos seleccionados o extraídos: enumera los de la línea 'Nodos seleccionados', en ese orden. "
    "No los confundas con la ruta.\n"
    "- Preguntas teóricas (BFS, DFS, Kruskal): parafrasea el CONTEXTO TEÓRICO, sin mezclar algoritmos.\n"
    "- Tiempos: explica con el CONTEXTO TEÓRICO la diferencia entre el tiempo de Dijkstra y el "
    "tiempo total del agente. No uses números, porcentajes ni restas.\n"
)

CONTEXTO_ALGORITMOS = (
    "\nCONTEXTO TEÓRICO (úsalo solo para preguntas teóricas, parafraseando):\n"
    "- BFS: recorre por niveles y encuentra el camino con menos ARISTAS. En un grafo "
    "ponderado no garantiza el menor costo porque ignora los pesos.\n"
    "- DFS: explora una rama hasta el fondo antes de retroceder. No garantiza el camino "
    "de menor costo.\n"
    "- Kruskal: construye un árbol de expansión mínima: conecta TODOS los vértices con el "
    "menor costo total. No calcula el camino entre dos vértices como P y V.\n"
    "- Dijkstra: calcula el camino de menor costo entre dos vértices sumando los pesos de las aristas.\n"
    "- Por eso Kruskal no reemplaza a Dijkstra: resuelven problemas distintos.\n"
    "- Tiempo de Dijkstra y tiempo total del agente: el tiempo de Dijkstra es lo que tarda solo el "
    "algoritmo en Python, normalmente milisegundos. El tiempo total del agente suma ese tiempo más la "
    "inferencia del modelo de lenguaje en Ollama, que tarda segundos. Por eso casi todo el tiempo "
    "del agente corresponde al modelo y no al algoritmo.\n"
)


# Descripción de la función: identifica el vértice de origen y el de destino
#   en una consulta en lenguaje natural. Separa el texto en palabras, quita
#   los signos de puntuación y toma las dos primeras palabras que sean
#   vértices del grafo (en mayúscula). No usa el modelo de IA.
# Parámetros:
#   texto -> consulta del usuario (str).
#   grafo -> diccionario de listas de adyacencia (da los vértices válidos).
# Resultado: tupla (origen, destino), o None si no se encontraron dos
#   vértices en el texto.
# Ejemplo: extraer_origen_destino("ruta de C hacia V", g) -> ("C", "V")
def extraer_origen_destino(texto, grafo):
    vertices = []
    for palabra in texto.split():
        palabra = palabra.strip("¿?¡!.,;:()")
        if palabra in grafo:
            vertices.append(palabra)
    if len(vertices) < 2:
        return None
    return vertices[0], vertices[1]

# Descripción de la función: ejecuta una consulta completa. Si menciona dos
#   vértices (y no es una pregunta hipotética) calcula una ruta nueva con
#   Dijkstra; si no, reutiliza la última ruta guardada. Luego una sola
#   llamada al modelo responde según el tipo de pregunta.
# Parámetros:
#   grafo    -> diccionario de listas de adyacencia (grafo actual).
#   consulta -> pregunta del usuario (str).
#   ultimo   -> resumen de la última ruta calculada, o None.
# Resultado: el resumen vigente (nuevo o el anterior); imprime respuesta y tiempos.
# Ejemplo: consultar_ruta(g, "ruta de P a V") -> resumen de P -> V
def consultar_ruta(grafo, consulta, ultimo=None):
    inicio_total = perf_counter()
    par = extraer_origen_destino(consulta, grafo)
    hipotetica = any(p in consulta.lower() for p in PALABRAS_CAMBIO)
    resumen = ultimo
    es_nueva = par is not None and not hipotetica

    if es_nueva:
        inicio = perf_counter()
        resultado = dijkstra(grafo, par[0], par[1])
        t_dijkstra = perf_counter() - inicio
        if not resultado["existe_ruta"]:
            print(f"No existe ruta entre {par[0]} y {par[1]}.")
            return ultimo
        resumen = resumen_para_modelo(resultado, par[0], par[1], t_dijkstra)

    if resumen is None and not any(t in consulta.upper() for t in ("BFS", "DFS", "KRUSKAL", "PRIM")):
        print("Aún no hay una ruta calculada. Consulte primero una ruta, por ejemplo: ruta de P a V.")
        return None

    respuesta = responder_consulta(consulta, resumen)
    if respuesta is None:
        return resumen
    print(respuesta)

    t_total = perf_counter() - inicio_total
    if es_nueva:
        resumen["t_total_s"] = t_total
        print(f"[Dijkstra: {resumen['t_dijkstra_ms']:.3f} ms | "
              f"total del agente: {t_total:.2f} s]")
    else:
        print(f"[Respuesta contextual | total del agente: {t_total:.2f} s]")
    return resumen

# Descripción de la función: Invoca la implementación propia de Dijkstra
#   sobre el grafo dado.
# Parámetros:
#   grafo   -> diccionario de listas de adyacencia (grafo actual).
#   origen  -> vértice de partida (str).
#   destino -> vértice de llegada (str).
# Resultado: diccionario devuelto por dijkstra (existe_ruta, ruta, costo,
#   distancias, predecesores, orden_extraccion, ...).
# Ejemplo: ejecutar_dijkstra(g, "P", "V")["costo"] -> 1310
def ejecutar_dijkstra(grafo, origen, destino):
    return dijkstra(grafo, origen, destino)

# Descripción de la función: responde una consulta con la última ruta guardada.
#   Arma los datos que se le entregan al modelo local (ruta, costo y nodos
#   seleccionados) y luego casos especiales: si la consulta cambia el peso de
#   una arista, Python devuelve directamente la frase (sin usar el modelo); si
#   pregunta por tiempos, el modelo explica el concepto y Python agrega al final
#   los valores medidos. En los demás casos el modelo redacta con los datos
#   entregados por Python.
# Parámetros:
#   consulta -> pregunta del usuario (str).
#   resumen  -> diccionario creado por resumen_para_modelo, o None si aún no
#               se ha calculado ninguna ruta.
# Resultado: texto de la respuesta (str), o None si Ollama falló.
# Ejemplo: responder_consulta("¿Cuál es el costo total?", resumen) ->
#   "La ruta de menor costo de P a V es P -> B -> D -> F -> V con costo total de 1310."
def resumen_para_modelo(resultado, origen, destino, t_dijkstra=0.0):
    return {
        "origen": origen,
        "destino": destino,
        "ruta_texto": " -> ".join(resultado["ruta"]),
        "costo": resultado["costo"],
        "orden_extraccion": resultado["orden_extraccion"],
        "t_dijkstra_ms": t_dijkstra * 1000,
        "t_total_s": None,   # se llena cuando termina la respuesta
    }

# Descripción de la función: envía una lista de mensajes al modelo local de
#   Ollama y devuelve el texto de su respuesta. Si Ollama no responde,
#   muestra un mensaje y devuelve None.
# Parámetros:
#   mensajes -> lista de diccionarios {"role": ..., "content": ...}.
# Resultado: texto de la respuesta (str), o None si hubo error.
# Ejemplo: consultar_ollama([{"role": "user", "content": "hola"}]) -> "¡Hola!..."
def consultar_ollama(mensajes):
    datos = {
        "model": MODELO,
        "messages": mensajes,
        "stream": False,
        "options" : {"temperature":0.0}
    }
    try:
        respuesta = requests.post(URL_OLLAMA, json=datos, timeout=300)
        respuesta.raise_for_status()
        return respuesta.json()["message"]["content"]
    except requests.exceptions.RequestException as error:
        print("Error al consultar Ollama:", error)
        return None

# Descripción de la función: comprueba si el servidor de Ollama responde.
# Parámetros: ninguno.
# Resultado: True si está activo, False si no.
# Ejemplo: ollama_activo() -> True
def ollama_activo():
    try:
        requests.get("http://localhost:11434", timeout=3)
        return True
    except requests.exceptions.RequestException:
        return False

# Descripción de la función: detecta en la consulta una arista escrita como
#   "D-F" (o "D–F") y comprueba si pertenece a la ruta guardada.
# Parámetros:
#   consulta   -> pregunta del usuario (str).
#   ruta_texto -> ruta en formato "P -> B -> D" (str).
# Resultado: tupla (u, v, esta_en_ruta), o None si la consulta no menciona arista.
# Ejemplo: arista_en_ruta("si aumento D-F", "P -> B -> D -> F -> V") -> ("D", "F", True)
def arista_en_ruta(consulta, ruta_texto):
    texto = consulta.replace("–", "-").replace("—", "-").replace(" - ", "-")
    for palabra in texto.split():
        palabra = palabra.strip("¿?¡!.,;:()")
        if len(palabra) == 3 and palabra[1] == "-":
            u, v = palabra[0], palabra[2]
            nodos = ruta_texto.split(" -> ")
            for a, b in zip(nodos, nodos[1:]):
                if {a, b} == {u, v}:
                    return u, v, True
            return u, v, False
    return None

# Descripción de la función: responde una consulta usando la última ruta
#   guardada. Arma el mensaje del sistema con los datos de Python y tiene tres
#   casos: (1) si la consulta cambia el peso de una arista (por ejemplo D-F),
#   Python devuelve directamente la frase sin usar el modelo; (2) si pregunta
#   por tiempos, el modelo explica el concepto y Python agrega al final los
#   valores medidos; (3) en los demás casos el modelo redacta con los datos
#   entregados por Python, sin alterarlos.
# Parámetros:
#   consulta -> pregunta del usuario (str).
#   resumen  -> diccionario creado por resumen_para_modelo, o None si aún no
#               se ha calculado ninguna ruta.
# Resultado: texto de la respuesta (str), o None si Ollama falló.
# Ejemplo: responder_consulta("¿Cuál es el costo total?", resumen)
#          -> "La ruta de menor costo de P a V es P -> B -> D -> F -> V con
#              costo total de 1310."
def responder_consulta(consulta, resumen):
    valores = None
    if resumen is None:
        datos = "Aún no se ha calculado ninguna ruta en esta sesión."
    else:
        frase = (f"La ruta de menor costo de {resumen['origen']} a {resumen['destino']} "
                 f"es {resumen['ruta_texto']} con costo total de {resumen['costo']}.")

        datos = (
            "DATOS DE LA ÚLTIMA RUTA (calculados por Python):\n"
            f"Frase para copiar: {frase}\n"
            f"Origen: {resumen['origen']}\n"
            f"Destino: {resumen['destino']}\n"
            f"Ruta: {resumen['ruta_texto']}\n"
            f"Costo total: {resumen['costo']}\n"
            f"Nodos seleccionados (en orden): {', '.join(resumen['orden_extraccion'])}\n"
        )
        info = arista_en_ruta(consulta, resumen["ruta_texto"])
        if info and any(p in consulta.lower() for p in PALABRAS_CAMBIO):
            baja = any(p in consulta.lower() for p in ("reduc", "reduz", "disminu", "baj"))
            if info[2]:
                return (f"La arista {info[0]}-{info[1]} está en la ruta actual: " +
                        ("al disminuir su peso, esa ruta se abarata y sigue siendo la mejor." if baja
                         else "al aumentar su peso, esa ruta se encarece y el costo mínimo no baja."))
            return (f"La arista {info[0]}-{info[1]} no está en la ruta actual: " +
                    ("al disminuir su peso, el costo mínimo no sube y podría bajar." if baja
                     else "al aumentar su peso, ni la ruta ni el costo cambian."))
        if "tiempo" in consulta.lower():
            t_total = resumen["t_total_s"]
            total_txt = "aún no disponible" if t_total is None else f"{t_total:.2f} s"
            valores = (f"[Valores medidos: Dijkstra {resumen['t_dijkstra_ms']:.3f} ms / "
                       f"agente completo {total_txt}]")
    respuesta = consultar_ollama([
        {"role": "system", "content": PROMPT_SISTEMA + CONTEXTO_ALGORITMOS + datos},
        {"role": "user", "content": consulta},
    ])
    if respuesta is not None and valores:
        respuesta += "\n" + valores
    return respuesta

# Descripción de la función: envía al modelo el código fuente de un archivo
#   junto con el resultado de las pruebas automatizadas, y pide observaciones
#   sobre estructura, lógica, condiciones de funcionamiento y posibles errores.
# Parámetros:
#   ruta_archivo -> ruta del archivo a analizar (str), ej. "src/dijkstra.py".
# Resultado: texto con las observaciones (str), o None si Ollama falló.
# Ejemplo: analizar_codigo("src/dijkstra.py") -> "El código define..."
def analizar_codigo(ruta_archivo):
    with open(ruta_archivo, encoding="utf-8") as archivo:
        codigo = archivo.read()

    pruebas = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "pruebas"],
        capture_output=True, text=True)
    salida_pruebas = pruebas.stderr or pruebas.stdout

    mensaje = (
        "Analiza este código Python de Dijkstra. Da observaciones breves "
        "sobre su estructura, su lógica, sus condiciones de funcionamiento "
        "y posibles errores. Ten en cuenta el resultado de las pruebas.\n\n"
        f"CÓDIGO:\n{codigo}\n\n"
        f"RESULTADO DE LAS PRUEBAS:\n{salida_pruebas}"
    )
    return consultar_ollama([{"role": "user", "content": mensaje}])

# Descripción de la función: ciclo principal del agente por consola. Muestra
#   un menú con cinco opciones: consultar una ruta, cambiar el peso de una
#   arista, restaurar el grafo original, analizar el código de Dijkstra y
#   salir. El grafo se crea una sola vez antes del ciclo, de modo que los
#   cambios de peso se conservan entre consultas hasta que se restaura.
# Parámetros: ninguno.
# Resultado: no retorna nada; interactúa con el usuario por consola.
# Ejemplo: opción 1 -> "ruta de menor costo entre P y V" -> explicación
#   del modelo con P -> B -> D -> F -> V y costo 1310.
def main():
    g = crear_grafo_original()
    ultimo_resumen = None
    while(True):
        print("\n=== Agente de rutas ===")
        print("1. Consultar ruta")
        print("2. Cambiar peso de una arista")
        print("3. Restaurar grafo original")
        print("4. Analizar código")
        print("5. Salir")
        opcion = input("Seleccione una opción (1-5): ").strip()

        if opcion == "1":
            consulta = input("Escriba su consulta: ")
            ultimo_resumen = consultar_ruta(g, consulta, ultimo_resumen)
        elif opcion == "2":
            vertice_origen = input("Ingrese el vértice de origen de la arista: ")
            vertice_destino = input("Ingrese el vértice de destino de la arista: ")
            if (vertice_origen not in g or
                    not any(w == vertice_destino for w, _ in g[vertice_origen])):
                print(f"No existe la arista {vertice_origen}-{vertice_destino}.")
                continue
            try:
                nuevo_peso = int(input(f"Ingrese el nuevo peso para la arista {vertice_origen} -> {vertice_destino}: "))
            except ValueError:
                print("El peso debe ser un número entero.")
                continue
            try:
                cambiar_peso(g, vertice_origen, vertice_destino, nuevo_peso)
                print(f"Peso de la arista {vertice_origen} -> {vertice_destino} cambiado a {nuevo_peso}.")
                ultimo_resumen = None
            except ValueError as error:
                print("Error: ", error)
        elif opcion == "3":
            g = crear_grafo_original()
            ultimo_resumen = None
            print("Grafo restaurado a su estado original.")
        elif opcion == "4":
            ruta = input("Archivo a analizar (ej. src/grafo.py): ").strip()
            try:
                observaciones = analizar_codigo(ruta)
            except OSError:
                print("No se pudo abrir el archivo:", ruta)
                continue
            if observaciones is not None:
                print("Observaciones del modelo:")
                print(observaciones)
            else:
                print("No se pudo obtener observaciones del modelo.")
        elif opcion == "5":
            print("Saliendo del agente.")
            break
        else:
            print("Opción no válida. Intente de nuevo.")

if __name__ == "__main__":
    main()