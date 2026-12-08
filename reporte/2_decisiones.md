| Decisión | Opción elegida | Alternativa | Razón |
|---|---|---|---|
| Framework | LangGraph | LangChain create_agent con middleware de aprobación | La política, la aprobación y la bitácora quedan en un nodo visible que se prueba con los mismos casos. |
| Quién clasifica la evidencia | Código (validar_evidencias) | El modelo, como en la Unidad 3 | El mismo expediente da el mismo resultado en cada corrida; el modelo orquesta y explica. |
| Aprobación humana | interrupt en el nodo de herramientas (nivel 3) | Una instrucción en el prompt | Una evidencia con órdenes puede influir en un prompt, pero no saltarse un nodo del grafo. |
| Memoria de corto plazo | Checkpointer SQLite (PERSISTENTE=True) | Checkpointer en RAM | Retomar una aprobación pendiente tras un reinicio, como pide la ficha. |
| Memoria de largo plazo | Store por usuario, solo preferencias del revisor | Guardar datos de los expedientes | Los expedientes ya tienen su fuente; copiarlos en memoria duplicaría y expondría datos. |
| Ventana de contexto | Últimos 24 mensajes | Todo el historial | Un dictamen completo ocupa unos 10 mensajes; el costo por vuelta no crece sin límite. |
| Destinatario de los avisos | Fijo, tomado del expediente | Un parámetro que elige el modelo | Sin ese parámetro, el agente no tiene cómo escribir a un correo externo. |
| Modelo | Gemini 3.5 Flash Lite (nivel gratuito) | Un modelo de pago | Costo cero con datos sintéticos. Este modelo ignora la temperatura (muestreo fijo): la estabilidad se mide repitiendo cada caso en la sección 4, y la clasificación no depende del modelo. |