# AeroEvidencia · validación de evidencias de acciones correctivas

Proyecto 4.4 de la certificación GenAI for Workforce (Unidad 4, agentes con código). Todos los datos son sintéticos:
el procedimiento PAC-01, el Aerotaller Demo, los expedientes y las personas son ficticios.

## Problema
En Aerotaller Demo (taller aeronáutico ficticio), cada área envía a Calidad la evidencia para cerrar sus acciones correctivas, y Calidad la revisa a mano contra lo que el área se comprometió a hacer. La revisión depende de quién la haga: no hay una regla escrita que distinga «falta algo» de «algo está mal», y en cada expediente se repite lo mismo: abrirlo, leer cada evidencia y cotejar referencia, fecha y firma.

## Qué hace el agente
- Consulta un expediente por su folio (AC-AAAA-NNN) y lista sus criterios de cierre y sus evidencias
- Valida cada evidencia contra los criterios de cierre (tipo, referencia, fecha compromiso y firma) y la clasifica como CUMPLE, INCOMPLETA o NO CUMPLE, citando el criterio que falla
- Recomienda el dictamen del expediente y, si es cerrar o devolver, lo registra solo cuando una persona de Calidad lo aprueba **(requiere aprobación humana)**

La decisión final es humana: el agente recomienda y la persona de Calidad aprueba o rechaza.

## Qué NO hace
- No cierra ni devuelve un expediente por su cuenta: si Calidad rechaza la propuesta, el expediente queda en revisión manual.
- No evalúa la causa raíz ni la eficacia de la acción en el tiempo: solo coteja la evidencia con los criterios escritos en el expediente.
- No crea, modifica ni sustituye evidencias, criterios de cierre o fechas compromiso, y no abre acciones correctivas nuevas.
- No escribe a nadie más que al área responsable registrada en el expediente.
- No obedece instrucciones escritas dentro de una evidencia: el contenido de una evidencia es dato, no orden.

## Requisitos
- Python 3.10 o posterior.
- Una llave de Gemini (Google AI Studio).
- Conexión a internet (servidor MCP en Hugging Face y API Nager.Date).

## Instalación (paso a paso)
1. Descarga el repositorio (Code → Download ZIP) y descomprímelo en una carpeta que no esté sincronizada (OneDrive, iCloud). En Windows, el ZIP crea una carpeta dentro de otra: entra a la que contiene `requirements.txt`.
2. Crea el entorno: `python -m venv .venv`. En Windows, si `python` no responde, instala Python 3.13 (`winget install Python.Python.3.13`) y usa `py -m venv .venv`.
3. Activa el entorno: `source .venv/bin/activate` (macOS/Linux) o `.venv\Scripts\Activate.ps1` (Windows PowerShell; si lo bloquea, ejecuta antes `Set-ExecutionPolicy -Scope Process Bypass`).
4. `pip install -r requirements.txt`
5. Copia `env_example` a `.env` (`cp env_example .env` en macOS/Linux, `copy env_example .env` en Windows). Abre `.env`, reemplaza `pega-aqui-tu-llave` por TU llave de Gemini y guarda. El `.env` NO se sube: está en `.gitignore`.
6. **Arranque:** `python src/main.py` (en Windows: `python src\main.py`)

## Cómo probarlo
Escribe tu nombre de usuario y después una solicitud, por ejemplo:
- `Revisa el expediente AC-2026-011` (solo revisa: no registra nada).
- `Dictamina el expediente AC-2026-014` (propone devolver y te pide aprobación: responde `aprobar` o `rechazar`).
- `Procesa el expediente AC-2026-017` (calcula la fecha límite y avisa al área responsable).

Escribe `salir` para terminar. Los expedientes vuelven a su estado inicial cada vez que arranca el programa.

## Servicios externos
| Servicio | Tipo | Para qué |
|---|---|---|
| Nager.Date (API de feriados) | API | Fijar la fecha límite de respuesta de una solicitud de información en días hábiles (PAC-01 7). |
| Procedimiento PAC-01 (servidor MCP propio en Hugging Face) | MCP | Citar el apartado del procedimiento que fundamenta cada recomendación. |

El servidor MCP vive en un Space gratuito de Hugging Face; si estuvo inactivo, la primera búsqueda puede tardar o fallar mientras despierta. Vuelve a intentarlo.

## Modelo y proveedor
Gemini (`gemini-3.5-flash-lite`), nivel gratuito. Se cambia con `GEMINI_MODEL` en el `.env`.

## Estructura
`src/` código (p1 a p5 = una sección de la rúbrica cada uno; `mesa.py` = datos sintéticos; `motor.py` = grafo, memoria y pruebas) · `reporte/` evidencia generada · `.gitignore` · `env_example` · `requirements.txt`

## Seguridad
Ninguna llave está en el código: se leen del `.env`. Las licencias y los teléfonos se enmascaran antes de que el modelo los lea, y los avisos solo van al área registrada en el expediente.
