| Herramienta | Tipo | Nivel | Argumentos | Para qué sirve |
|---|---|---|---|---|
| listar_expedientes_en_revision | librería | 1 | — | Lista los expedientes de acciones correctivas que esperan revisión de  |
| consultar_expediente | librería | 1 | folio | Consulta UN expediente por su folio (por ejemplo AC-2026-011): hallazg |
| leer_evidencia | librería | 1 | evidencia_id | Lee UNA evidencia por su id (por ejemplo E-111): tipo, referencia, fec |
| solicitar_informacion | librería | 2 | folio, faltantes | Pide al área responsable la evidencia que FALTA en un expediente (por  |
| registrar_dictamen | librería | 3 | folio, dictamen, justificacion | Registra el dictamen de Calidad sobre un expediente: «cerrar» (la evid |
| validar_evidencias | propia | 1 | folio | Valida TODAS las evidencias de un expediente (por ejemplo AC-2026-014) |
| fecha_limite_respuesta | API | 1 | dias_habiles, fecha_inicio | Calcula la fecha límite para que un área responda una solicitud de inf |
| buscar_procedimiento | MCP | 1 | consulta | Busca en el procedimiento PAC-01 (acciones correctivas de Aerotaller D |