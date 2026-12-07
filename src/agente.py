# Integrante1: Dayan Stefany Marulanda Pulido – 202477427
# Integrante2: Schneider Álvarez Gil – 202569328
# Integrante3: Juan Alejandro Marquez – 202559853
#
# Docente: Luis Germán Toro Pareja
# Número de grupo:
# Laboratorio 5 (Quiz final)

# Propósito: agente de IA local por consola usando Ollama
# (http://localhost:11434) con el modelo qwen2.5:0.5b-instruct.
# La IA NO calcula la ruta ni modifica los resultados: Python ejecuta
# Dijkstra y le entrega al modelo los resultados estructurados.

from dijkstra import dijkstra
from grafo import crear_grafo_original, cambiar_peso
from time import perf_counter

import json
import requests

import subprocess
import sys

URL_OLLAMA = "http://localhost:11434/api/chat"
MODELO = "qwen2.5:1.5b-instruct"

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

# Descripción de la función: ejecuta una consulta completa: identifica los
#   vértices, corre Dijkstra, pide la explicación al modelo y muestra los
#   tiempos de Dijkstra y del agente completo.
# Parámetros:
#   grafo    -> diccionario de listas de adyacencia (grafo actual).
#   consulta -> pregunta del usuario (str).
# Resultado: no retorna nada; imprime la explicación y los tiempos.
# Ejemplo: consultar_ruta(g, "ruta de P a V")
def consultar_ruta(grafo, consulta):

    par = extraer_origen_destino(consulta, grafo)
    if par is None:
        print("No se identificaron dos vértices. Vértices:", ", ".join(grafo))
        return
    
    origen, destino = par

    inicio_total = perf_counter()

    inicio = perf_counter()
    resultado = ejecutar_dijkstra(grafo, origen, destino)
    t_dijkstra = perf_counter() - inicio

    if not resultado["existe_ruta"]:
        print(f"No existe ruta entre {origen} y {destino}.")
        return
    resumen = resumen_para_modelo(resultado, origen, destino)

    explicacion = explicar_resultado(consulta, resumen)
    if explicacion is None:
        return
    print(explicacion)

    t_total = perf_counter() - inicio_total
    print(f"[Dijkstra: {t_dijkstra * 1000:.3f} ms | "
          f"total del agente: {t_total:.2f} s]")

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

# Descripción de la función: arma un diccionario sencillo con los resultados
#   de Dijkstra que se le entregan al modelo de IA para que los explique.
# Parámetros:
#   resultado -> diccionario devuelto por dijkstra.
#   origen, destino -> vértices de la consulta (str).
# Resultado: diccionario con origen, destino, existe_ruta, ruta, costo,
#   orden_extraccion, nodos_extraidos y relajaciones_exitosas.
# Ejemplo: resumen_para_modelo(r, "P", "V")["costo"] -> 1310
def resumen_para_modelo(resultado, origen, destino):
    return {
        "origen": origen,
        "destino": destino,
        "existe_ruta": resultado["existe_ruta"],
        "ruta": resultado["ruta"],
        "costo": resultado["costo"] if resultado["existe_ruta"] else None,
        "orden_extraccion": resultado["orden_extraccion"],
        "nodos_extraidos": resultado["nodos_extraidos"],
        "relajaciones_exitosas": resultado["relajaciones_exitosas"],
        "ruta_texto": " -> ".join(resultado["ruta"]) if resultado["existe_ruta"] else None,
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
    except requests.exceptions.RequestException:
        print("Ollama no está disponible. Ejecute Ollama serve y verifique el modelo")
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
    
# Descripción de la función: pide al modelo que explique en lenguaje natural
#   los resultados calculados por Dijkstra, usando solo los datos entregados.
# Parámetros:
#   consulta -> pregunta del usuario (str).
#   resumen  -> diccionario devuelto por resumen_para_modelo.
# Resultado: texto con la explicación (str), o None si Ollama falló.
# Ejemplo: explicar_resultado("ruta de P a V", resumen) -> "La ruta es P -> B..."
def explicar_resultado(consulta, resumen):
    sistema = (
        "Eres un asistente que explica resultados del algoritmo de Dijkstra. "
        "Usa SOLO los datos entregados. No calcules rutas ni cambies ningún "
        "número. Escribe la ruta con el formato P -> B -> D. "
        "Si existe_ruta es false, di que no existe ruta. "
        "Responde en español, en pocas frases."
        "La ruta de menor costo de ORIGEN a DESTINO es RUTA con costo COSTO."
        "Reemplaza ORIGEN, DESTINO, RUTA (usa ruta_texto) y COSTO (usa costo). "
        "Si existe_ruta es false, di que no existe ruta."
    )
    usuario = (
        f"Pregunta: {consulta}\n"
        f"Datos calculados por Python: {json.dumps(resumen)}"
    )
    return consultar_ollama([
        {"role": "system", "content": sistema},
        {"role": "user", "content": usuario},
    ])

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
    if not ollama_activo():
        print("Aviso: Ollama no está activo. Ejecute 'ollama serve'. "
        "Las consultas no tendrán explicación.")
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
            consultar_ruta(g, consulta)
        elif opcion == "2":
            vertice_origen = input("Ingrese el vértice de origen de la arista: ")
            vertice_destino = input("Ingrese el vértice de destino de la arista: ")
            if vertice_origen not in g or vertice_destino not in g:
                print(f"No existe la arista {vertice_origen} -> {vertice_destino}.")
                continue
            try:
                nuevo_peso = int(input(f"Ingrese el nuevo peso para la arista {vertice_origen} -> {vertice_destino}: "))
            except ValueError:
                print("El peso debe ser un número entero no negativo.")
                continue
            try:
                cambiar_peso(g, vertice_origen, vertice_destino, nuevo_peso)
                print(f"Peso de la arista {vertice_origen} -> {vertice_destino} cambiado a {nuevo_peso}.")
            except ValueError as error:
                print("Error: ", error)
        elif opcion == "3":
            g = crear_grafo_original()
            print("Grafo restaurado a su estado original.")
        elif opcion == "4":
            observaciones = analizar_codigo("src/dijkstra.py")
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