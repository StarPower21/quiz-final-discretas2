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

import re
import subprocess
import sys

URL_OLLAMA = "http://localhost:11434/api/chat"
MODELO = "qwen2.5:0.5b-instruct"

PALABRAS_CAMBIO = ("aument", "cambi", "modific", "sub", "reduc", "reduz", "disminu", "baj")
PALABRAS_BAJA = ("reduc", "reduz", "disminu", "baj")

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
    "- Recorrido, explicación o paso a paso de la ruta: describe en orden los tramos de la línea "
    "'Tramos de la ruta' con su peso, y termina con el costo total.\n"
    "- Si la pregunta no trata de rutas, Dijkstra, BFS, DFS, Kruskal, Prim o tiempos, responde "
    "exactamente: 'Solo puedo responder preguntas sobre las rutas del grafo y los algoritmos del proyecto.'\n"
)

# Patrón de la consulta corta "ORIGEN a DESTINO" (también "P, V", "F->E", "C-A", "C A").
PATRON_PAR = r"\s*(\w+)\s*(?:\s+a\s+|->|-|,|\s+)\s*(\w+)\s*"

# Palabras que indican que el usuario pide calcular una ruta.
PALABRAS_RUTA = ("ruta", "camino", "entre", "costo", "distancia", "llegar")

# Instrucciones para las preguntas de cambio de peso: el modelo solo redacta
# lo que Python ya calculó con Dijkstra.
PROMPT_CAMBIO = (
    "Eres un asistente académico de Matemáticas Discretas. Responde en español.\n"
    "Python ya calculó con Dijkstra qué pasa al cambiar el peso de una arista.\n"
    "1. Copia TEXTUALMENTE la línea 'RESPUESTA CALCULADA POR PYTHON', palabra por palabra.\n"
    "2. Después agrega UNA sola frase corta, sin números, que explique la línea 'MOTIVO'.\n"
    "No calcules nada. No escribas otros números ni otras rutas.\n"
)

# Segundo intento, más simple, por si el modelo cambió los datos.
PROMPT_COPIAR = (
    "Responde en español. Escribe exactamente el texto que está después de 'TEXTO:', "
    "sin cambiar ninguna palabra ni ningún número, y sin agregar nada más.\n"
)

MOTIVO_CAMBIO = (
    "Dijkstra siempre elige la ruta de menor costo total, y cambiar el peso de una arista "
    "solo cambia el costo de las rutas que pasan por ella."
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


# Descripción de la función: indica si una palabra es un vértice del grafo.
#   Se acepta en mayúscula ("P") o en minúscula ("p"), excepto "a" y "e" en
#   minúscula, porque en español son palabras ("de C a A", "B e I").
# Parámetros:
#   palabra -> palabra de la consulta, sin signos de puntuación (str).
#   grafo   -> diccionario de listas de adyacencia (da los vértices válidos).
# Resultado: True si la palabra es un vértice, False si no.
# Ejemplo: es_nodo("p", g) -> True ; es_nodo("a", g) -> False
def es_nodo(palabra, grafo):
    if palabra in grafo:
        return True
    return (len(palabra) == 1 and palabra.islower() and palabra not in ("a", "e")
            and palabra.upper() in grafo)

# Descripción de la función: identifica el vértice de origen y el de destino
#   en una consulta en lenguaje natural. Separa el texto en palabras, quita
#   los signos de puntuación y toma las dos primeras palabras que sean
#   vértices del grafo (ver es_nodo). No usa el modelo de IA.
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
        if es_nodo(palabra, grafo):
            vertices.append(palabra.upper())
    if len(vertices) < 2:
        return None
    return vertices[0], vertices[1]

# Descripción de la función: busca en la consulta las letras sueltas que
#   parecen nodos: las mayúsculas (por ejemplo "O" en "ruta de E a O") y los
#   nodos escritos en minúscula (ver es_nodo). No cuenta la primera palabra,
#   porque puede ser "Y" u "O" al inicio de frase.
# Parámetros:
#   texto -> consulta del usuario (str).
#   grafo -> diccionario de listas de adyacencia (da los vértices válidos).
# Resultado: lista de letras encontradas en mayúscula, en orden.
# Ejemplo: letras_nodo("ruta de E a O", g) -> ["E", "O"]
def letras_nodo(texto, grafo):
    palabras = [p.strip("¿?¡!.,;:()") for p in texto.split()][1:]
    return [p.upper() for p in palabras
            if len(p) == 1 and p.isalpha() and (p.isupper() or es_nodo(p, grafo))]

# Descripción de la función: revisa que los nodos mencionados existan y que
#   una petición de ruta traiga dos nodos. Así Python rechaza la consulta
#   antes de llegar al modelo, que podría inventarse una ruta.
# Parámetros:
#   consulta   -> pregunta del usuario (str).
#   grafo      -> diccionario de listas de adyacencia (da los vértices válidos).
#   par        -> (origen, destino) encontrado en la consulta, o None.
#   hipotetica -> True si la consulta habla de cambiar un peso.
# Resultado: mensaje de error (str), o None si la consulta es válida.
# Ejemplo: validar_nodos("ruta de E a O", g, None, False)
#          -> "El nodo O no existe en el grafo. ..."
def validar_nodos(consulta, grafo, par, hipotetica):
    disponibles = ", ".join(sorted(grafo))
    invalidos = [n for n in letras_nodo(consulta, grafo) if n not in grafo]
    if invalidos:
        return (f"El nodo {', '.join(invalidos)} no existe en el grafo. "
                f"Nodos disponibles: {disponibles}.")
    pide_ruta = any(p in consulta.lower() for p in PALABRAS_RUTA)
    if par is None and not hipotetica and pide_ruta and letras_nodo(consulta, grafo):
        return (f"Para calcular una ruta indique dos nodos ({disponibles}), "
                f"por ejemplo: ruta de P a V. Escriba A y E en mayúscula.")
    return None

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
    error = validar_nodos(consulta, grafo, par, hipotetica)
    if error is not None:
        print(error)
        return ultimo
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
        print("Aún no hay una ruta calculada. Pregunte primero por una ruta, por ejemplo: ruta de P a V.")
        return None

    respuesta = responder_consulta(consulta, resumen, grafo)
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

# Descripción de la función: arma el resumen de una ruta calculada por
#   Dijkstra con los datos que se le entregan al modelo (origen, destino,
#   ruta, costo, nodos seleccionados y tiempo de Dijkstra).
# Parámetros:
#   resultado  -> diccionario devuelto por dijkstra.
#   origen     -> vértice de partida (str).
#   destino    -> vértice de llegada (str).
#   t_dijkstra -> tiempo de Dijkstra en segundos (float).
# Resultado: diccionario con origen, destino, ruta_texto, costo, tramos,
#   orden_extraccion, t_dijkstra_ms y t_total_s. El peso de cada tramo a -> b
#   se obtiene de las distancias de Dijkstra: distancia[b] - distancia[a].
# Ejemplo: resumen_para_modelo(dijkstra(g, "P", "V"), "P", "V")["ruta_texto"]
#   -> "P -> B -> D -> F -> V"
def resumen_para_modelo(resultado, origen, destino, t_dijkstra=0.0):
    ruta = resultado["ruta"]
    dist = resultado["distancias"]
    tramos = [f"{a} -> {b} ({dist[b] - dist[a]})" for a, b in zip(ruta, ruta[1:])]
    return {
        "origen": origen,
        "destino": destino,
        "ruta_texto": " -> ".join(resultado["ruta"]),
        "costo": resultado["costo"],
        "tramos": tramos,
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

# Descripción de la función: identifica la arista mencionada en la consulta.
#   Primero busca una palabra escrita como "D-F" (o "D–F"); si no la hay,
#   toma los dos primeros vértices mencionados (ej. "entre D y F").
# Parámetros:
#   consulta -> pregunta del usuario (str).
#   grafo    -> diccionario de listas de adyacencia (da los vértices válidos).
# Resultado: tupla (u, v), o None si la consulta no menciona dos vértices.
# Ejemplo: leer_arista("si aumento el peso de D–F", g) -> ("D", "F")
def leer_arista(consulta, grafo):
    texto = consulta.replace("–", "-").replace("—", "-").replace(" - ", "-")
    for palabra in texto.split():
        partes = palabra.strip("¿?¡!.,;:()").split("-")
        if len(partes) == 2:
            u, v = partes[0].upper(), partes[1].upper()
            if u in grafo and v in grafo:
                return u, v
    return extraer_origen_destino(consulta, grafo)

# Descripción de la función: devuelve el peso actual de la arista u–v.
# Parámetros:
#   grafo -> diccionario de listas de adyacencia.
#   u, v  -> extremos de la arista (str).
# Resultado: peso de la arista (número), o None si la arista no existe.
# Ejemplo: peso_arista(crear_grafo_original(), "D", "F") -> 180
def peso_arista(grafo, u, v):
    for vecino, peso in grafo.get(u, []):
        if vecino == v:
            return peso
    return None

# Descripción de la función: crea una copia del grafo para hacer cálculos
#   hipotéticos sin modificar el grafo actual del agente.
# Parámetros:
#   grafo -> diccionario de listas de adyacencia.
# Resultado: diccionario nuevo con listas de adyacencia nuevas.
# Ejemplo: copiar_grafo({"P": [("A", 350)], "A": [("P", 350)]})
#          -> {"P": [("A", 350)], "A": [("P", 350)]} (otra copia)
def copiar_grafo(grafo):
    return {vertice: list(vecinos) for vertice, vecinos in grafo.items()}

# Descripción de la función: quita la arista u–v en ambos sentidos.
# Parámetros:
#   grafo -> diccionario de listas de adyacencia (se modifica).
#   u, v  -> extremos de la arista (str).
# Resultado: no retorna nada; el grafo queda sin la arista.
# Ejemplo: quitar_arista(g, "D", "F") -> D y F dejan de ser vecinos.
def quitar_arista(grafo, u, v):
    grafo[u] = [(w, p) for w, p in grafo[u] if w != v]
    grafo[v] = [(w, p) for w, p in grafo[v] if w != u]

# Descripción de la función: indica si la arista u–v hace parte de una ruta.
# Parámetros:
#   ruta -> lista de vértices de la ruta.
#   u, v -> extremos de la arista (str).
# Resultado: True si la ruta pasa por la arista, False si no.
# Ejemplo: usa_arista(["P", "B", "D", "F", "V"], "F", "D") -> True
def usa_arista(ruta, u, v):
    return any({a, b} == {u, v} for a, b in zip(ruta, ruta[1:]))

# Descripción de la función: quita los separadores de miles de los números
#   ("1.310" o "1,310" -> "1310") para poder compararlos.
# Parámetros:
#   texto -> texto con números (str).
# Resultado: el mismo texto con los números sin separadores (str).
# Ejemplo: normalizar_numeros("costo 1.310") -> "costo 1310"
def normalizar_numeros(texto):
    return re.sub(r"(\d)[.,](\d{3})\b", r"\1\2", texto)

# Descripción de la función: lee en la consulta el nuevo peso de la arista,
#   si el usuario lo escribió. "a 500" (o solo "500") es el nuevo peso;
#   "en 100" es cuánto sube o baja respecto al peso actual.
# Parámetros:
#   consulta    -> pregunta del usuario (str).
#   peso_actual -> peso actual de la arista (número).
#   baja        -> True si la consulta habla de bajar el peso.
# Resultado: nuevo peso (int), o None si la consulta no trae número. Lanza
#   ValueError si el número es negativo (ej. "a -5").
# Ejemplo: leer_nuevo_peso("si aumento D-F en 100", 180, False) -> 280
def leer_nuevo_peso(consulta, peso_actual, baja):
    texto = normalizar_numeros(consulta)
    negativo = re.search(r"(?:^|[\s(:=])-\s*\d+", texto)
    if negativo:
        raise ValueError(f"Dijkstra no admite pesos negativos ({negativo.group().strip()}).")
    cambio = re.search(r"\ben\s+(\d+)", texto)
    if cambio:
        cantidad = int(cambio.group(1))
        return peso_actual - cantidad if baja else peso_actual + cantidad
    numero = re.search(r"\d+", texto)
    if numero:
        return int(numero.group())
    return None

# Descripción de la función: calcula con Dijkstra qué pasa con la última ruta
#   si cambia el peso de la arista u–v, y lo devuelve como una frase. El
#   grafo actual no se modifica: los cálculos se hacen sobre copias.
#   - Si la consulta trae el nuevo peso, se ejecuta Dijkstra con ese peso.
#   - Si no lo trae, se ejecuta Dijkstra sin la arista y con la arista en
#     peso 0. Con eso se obtiene el peso límite en el que la ruta cambia:
#     mientras la ruta use la arista, su costo es (costo con peso 0) + peso.
# Parámetros:
#   grafo    -> diccionario de listas de adyacencia (grafo actual).
#   resumen  -> diccionario creado por resumen_para_modelo (última ruta).
#   u, v     -> extremos de la arista (str).
#   consulta -> pregunta del usuario (str).
# Resultado: frase con el resultado calculado por Python (str). Lanza
#   ValueError si la arista no existe o si el nuevo peso es negativo.
# Ejemplo: analizar_cambio(g, resumen_P_V, "D", "F", "¿Qué sucede si aumento
#   el peso de la arista D–F?") -> "... Si su peso sube hasta 240, la ruta se
#   mantiene ... si pasa de 240 la ruta cambia a P -> B -> E -> V con costo 1370."
def analizar_cambio(grafo, resumen, u, v, consulta):
    peso = peso_arista(grafo, u, v)
    if peso is None:
        raise ValueError(f"La arista {u}-{v} no existe en el grafo.")
    origen, destino = resumen["origen"], resumen["destino"]
    ruta, costo = resumen["ruta_texto"], resumen["costo"]
    baja = any(p in consulta.lower() for p in PALABRAS_BAJA)

    # Caso 1: el usuario dio el nuevo peso -> Dijkstra con ese peso.
    nuevo = leer_nuevo_peso(consulta, peso, baja)
    if nuevo is not None:
        g_nuevo = copiar_grafo(grafo)
        cambiar_peso(g_nuevo, u, v, nuevo)   # lanza ValueError si es negativo
        r = dijkstra(g_nuevo, origen, destino)
        ruta_nueva = " -> ".join(r["ruta"])
        inicio = (f"Si el peso de {u}-{v} pasa de {peso} a {nuevo}, la ruta de "
                  f"{origen} a {destino}")
        if ruta_nueva == ruta and r["costo"] == costo:
            return f"{inicio} sigue siendo {ruta} con el mismo costo, {costo}."
        if ruta_nueva == ruta:
            return f"{inicio} sigue siendo {ruta} y su costo pasa de {costo} a {r['costo']}."
        if r["costo"] == costo:
            return (f"{inicio} {ruta_nueva} empata en costo ({costo}) con {ruta}, "
                    f"y Dijkstra devuelve {ruta_nueva}.")
        return (f"{inicio} cambia de {ruta} (costo {costo}) a {ruta_nueva} "
                f"con costo {r['costo']}.")

    # Caso 2: sin número -> Dijkstra sin la arista y con la arista en peso 0.
    g_sin = copiar_grafo(grafo)
    quitar_arista(g_sin, u, v)
    r_sin = dijkstra(g_sin, origen, destino)
    g_cero = copiar_grafo(grafo)
    cambiar_peso(g_cero, u, v, 0)
    r_cero = dijkstra(g_cero, origen, destino)
    base = r_cero["costo"]   # costo de la ruta sin contar el peso de u-v

    if usa_arista(ruta.split(" -> "), u, v):
        frase = (f"La arista {u}-{v} (peso {peso}) está en la ruta actual de {origen} "
                 f"a {destino}: {ruta}, con costo {costo}.")
        if baja:
            return (f"{frase} Si su peso baja, esa ruta se mantiene y su costo es {base} "
                    f"más el peso de {u}-{v}; con peso 0 costaría {base}.")
        if not r_sin["existe_ruta"]:
            return (f"{frase} Sin esa arista no hay otra ruta, así que si su peso sube la "
                    f"ruta se mantiene y su costo es {base} más el peso de {u}-{v}.")
        limite = r_sin["costo"] - base
        otra = " -> ".join(r_sin["ruta"])
        return (f"{frase} Si su peso sube hasta {limite}, la ruta se mantiene y su costo es "
                f"{base} más el peso de {u}-{v}; en {limite} empata con {otra} "
                f"(costo {r_sin['costo']}), y si pasa de {limite} la ruta cambia a {otra} "
                f"con costo {r_sin['costo']}.")

    frase = (f"La arista {u}-{v} (peso {peso}) no está en la ruta actual de {origen} "
             f"a {destino}: {ruta}, con costo {costo}.")
    if not baja:
        return f"{frase} Si su peso sube, la ruta y el costo no cambian."
    if usa_arista(r_cero["ruta"], u, v) and base < costo:
        limite = costo - base
        otra = " -> ".join(r_cero["ruta"])
        return (f"{frase} Si su peso baja de {limite}, la ruta cambia a {otra} con costo "
                f"{base} más el peso de {u}-{v}; en {limite} empatan, y por encima de "
                f"{limite} nada cambia.")
    return f"{frase} Aunque su peso baje hasta 0, la ruta y el costo no cambian."

# Descripción de la función: comprueba que la respuesta del modelo respete
#   los datos calculados por Python: debe tener exactamente los mismos
#   números (ni uno de más ni uno de menos) y todas las rutas.
# Parámetros:
#   respuesta -> texto del modelo (str).
#   frase     -> texto calculado por Python (str).
# Resultado: True si respeta los datos, False si los cambió o inventó otros.
# Ejemplo: respeta_datos("La ruta P -> B cuesta 520.", "Ruta P -> B, costo 520.")
#          -> True
def respeta_datos(respuesta, frase):
    texto = normalizar_numeros(respuesta.replace("→", "->"))
    texto = re.sub(r"\s*->\s*", " -> ", texto)
    if set(re.findall(r"\d+", texto)) != set(re.findall(r"\d+", frase)):
        return False
    rutas = re.findall(r"\w+(?: -> \w+)+", frase)
    return all(r in texto for r in rutas)

# Descripción de la función: le pide al modelo que redacte la frase calculada
#   por Python sobre el cambio de peso. Si el modelo cambia o inventa datos,
#   se le pide una segunda vez con una instrucción más simple; si vuelve a
#   fallar, se muestra el texto calculado por Python y se informa.
# Parámetros:
#   frase -> texto calculado por analizar_cambio (str).
# Resultado: texto final de la respuesta (str), o None si Ollama falló.
# Ejemplo: explicar_cambio("Si el peso de D-F pasa de 180 a 500, ...")
#          -> "Si el peso de D-F pasa de 180 a 500, ... [Cálculo: Dijkstra en
#              Python | redacción: modelo local]"
def explicar_cambio(frase):
    intentos = [
        [{"role": "system", "content": PROMPT_CAMBIO +
                                       f"RESPUESTA CALCULADA POR PYTHON: {frase}\nMOTIVO: {MOTIVO_CAMBIO}\n"},
         {"role": "user", "content": "Copia la respuesta calculada por Python y agrega el motivo."}],
        [{"role": "system", "content": PROMPT_COPIAR + f"TEXTO: {frase}\n"},
         {"role": "user", "content": "Escribe el texto."}],
    ]
    for mensajes in intentos:
        respuesta = consultar_ollama(mensajes)
        if respuesta is None:
            return None
        if respeta_datos(respuesta, frase):
            return respuesta.strip() + "\n[Cálculo: Dijkstra en Python | redacción: modelo local]"
    return (frase + "\n[El modelo alteró los datos en sus dos intentos; "
                    "se muestra el texto calculado por Python]")

# Descripción de la función: responde una consulta usando la última ruta
#   guardada. Arma el mensaje del sistema con los datos de Python y tiene tres
#   casos: (1) si la consulta habla de cambiar el peso de una arista (por
#   ejemplo D-F), Python calcula con Dijkstra qué pasa (analizar_cambio) y el
#   modelo lo redacta, comprobando que no altere los datos (explicar_cambio);
#   (2) si pregunta por tiempos, el modelo explica el concepto y Python agrega
#   al final los valores medidos; (3) en los demás casos el modelo redacta con
#   los datos entregados por Python, sin alterarlos.
# Parámetros:
#   consulta -> pregunta del usuario (str).
#   resumen  -> diccionario creado por resumen_para_modelo, o None si aún no
#               se ha calculado ninguna ruta.
#   grafo    -> grafo actual del agente (si es None, se usa el original).
# Resultado: texto de la respuesta (str), o None si Ollama falló.
# Ejemplo: responder_consulta("¿Cuál es el costo total?", resumen)
#          -> "La ruta de menor costo de P a V es P -> B -> D -> F -> V con
#              costo total de 1310."
def responder_consulta(consulta, resumen, grafo=None):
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
            f"Tramos de la ruta (en orden): "
            f"{', '.join(resumen['tramos']) or 'ninguno, origen y destino son el mismo nodo'}\n"
            f"Nodos seleccionados (en orden): {', '.join(resumen['orden_extraccion'])}\n"
        )
        texto = consulta.lower()
        if (any(p in texto for p in PALABRAS_CAMBIO) and
                ("peso" in texto or "arista" in texto)):
            if grafo is None:
                grafo = crear_grafo_original()
            arista = leer_arista(consulta, grafo)
            if arista is not None:
                return explicar_cambio(
                    analizar_cambio(grafo, resumen, arista[0], arista[1], consulta))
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

# Descripción de la función: interpreta una consulta corta de ruta escrita
#   como "ORIGEN a DESTINO". También acepta "P, V", "F->E", "C-A" o "C A",
#   sin importar mayúsculas o minúsculas.
# Parámetros:
#   texto -> lo que escribió el usuario (str).
#   grafo -> diccionario de listas de adyacencia (da los vértices válidos).
# Resultado: tupla (origen, destino) si ambos vértices existen en el grafo;
#   None si el texto no tiene ese formato.
# Ejemplo: leer_par_corto("c a a", g) -> ("C", "A")
def leer_par_corto(texto, grafo):
    coincidencia = re.fullmatch(PATRON_PAR, texto, re.IGNORECASE)
    if coincidencia is None:
        return None
    origen = coincidencia.group(1).upper()
    destino = coincidencia.group(2).upper()
    if origen in grafo and destino in grafo:
        return origen, destino
    return None

# Descripción de la función: modo de consulta (opción 1 del menú). El usuario
#   escribe su pregunta en lenguaje natural en la línea "Consulta:" hasta que
#   escriba "volver" o deje la línea vacía. Acepta la forma corta
#   "ORIGEN a DESTINO" (en mayúscula o minúscula) y también preguntas
#   completas, por ejemplo "¿Cuál es la ruta de menor costo entre P y V?".
#   Las preguntas de seguimiento (costo, nodos seleccionados, cambio de peso)
#   se responden sobre la última ruta calculada.
# Parámetros:
#   grafo  -> diccionario de listas de adyacencia (grafo actual).
#   ultimo -> resumen de la última ruta calculada, o None.
# Resultado: el último resumen vigente al salir del modo de consulta.
# Ejemplo: "Consulta: ruta de P a V" -> P -> B -> D -> F -> V con costo 1310.
def modo_consulta(grafo, ultimo):
    print("\nNodos disponibles:", ", ".join(sorted(grafo)))
    print("Escriba su pregunta. Ejemplos:")
    print("  ruta de C a A                (o simplemente: C a A)")
    print("  ¿Cuál es la ruta de menor costo entre P y V?")
    print("  ¿Cuál es el costo total de la ruta encontrada?")
    print("  ¿Qué nodos fueron seleccionados durante la ejecución de Dijkstra?")
    print("  ¿Qué sucede si aumento el peso de la arista D–F?")
    print("  ¿Por qué BFS no garantiza el menor costo en un grafo ponderado?")
    print("En las preguntas completas escriba los nodos en MAYÚSCULA (P, V, D–F).")
    print("Escriba 'volver' (o deje vacío) para regresar al menú.")
    while True:
        texto = input("\nConsulta: ").strip()
        if texto == "" or texto.lower() == "volver":
            return ultimo
        # "ruta de c a a": se quita "ruta de" y se lee la forma corta.
        corto = re.sub(r"^\s*ruta\s+de\s+", "", texto, flags=re.IGNORECASE)
        par = leer_par_corto(corto, grafo)
        letras = re.fullmatch(PATRON_PAR, corto, re.IGNORECASE)
        if (par is None and letras is not None and
                len(letras.group(1)) == 1 and len(letras.group(2)) == 1):
            # Forma corta con un nodo que no existe, por ejemplo "e a o".
            faltan = [n for n in (letras.group(1).upper(), letras.group(2).upper())
                      if n not in grafo]
            print(f"El nodo {', '.join(faltan)} no existe en el grafo. "
                  f"Nodos disponibles: {', '.join(sorted(grafo))}.")
            continue
        consulta = f"ruta de {par[0]} a {par[1]}" if par is not None else texto
        try:
            ultimo = consultar_ruta(grafo, consulta, ultimo)
        except Exception as error:
            print("No se pudo completar la consulta:", error)

# Descripción de la función: ciclo principal del agente por consola. Muestra
#   un menú con cinco opciones: consultar una ruta, cambiar el peso de una
#   arista, restaurar el grafo original, analizar el código de Dijkstra y
#   salir. El grafo se crea una sola vez antes del ciclo, de modo que los
#   cambios de peso se conservan entre consultas hasta que se restaura.
# Parámetros: ninguno.
# Resultado: no retorna nada; interactúa con el usuario por consola.
# Ejemplo: opción 1 -> "¿Cuál es la ruta de menor costo entre P y V?" -> explicación
#   del modelo con P -> B -> D -> F -> V y costo 1310.
def main():
    g = crear_grafo_original()
    ultimo_resumen = None
    while(True):
        print("\n=== Agente de rutas ===")
        print("1. Hacer consultas al agente")
        print("2. Cambiar peso de una arista")
        print("3. Restaurar grafo original")
        print("4. Analizar código")
        print("5. Salir")
        opcion = input("Seleccione una opción (1-5): ").strip()

        if opcion == "1":
            ultimo_resumen = modo_consulta(g, ultimo_resumen)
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