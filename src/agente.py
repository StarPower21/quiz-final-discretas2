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
#
# TODO (las 4 funciones exigidas):
# 1. Recibir consulta: leer una pregunta sencilla en lenguaje natural e
#    identificar el nodo de origen y el nodo de destino.
# 2. Ejecutar Dijkstra: invocar la implementación propia de src/dijkstra.py
#    y obtener ruta, costo, nodos seleccionados, etc.
# 3. Explicar resultados: enviar al modelo (requests -> /api/generate o
#    /api/chat) los resultados de Python y pedirle que los explique en
#    lenguaje natural SIN modificarlos.
# 4. Analizar código: enviarle al modelo el código fuente del grupo para que
#    genere observaciones (estructura, lógica, posibles errores) y
#    contrastarlas con los resultados de las pruebas de Python.
#
# TODO adicional:
# - Manejar el caso en que Ollama no esté disponible (mensaje claro).
# - Permitir cambiar el peso de una arista y volver a consultar.
# - (Opcional) medir el tiempo de Dijkstra vs. el tiempo total del agente.
