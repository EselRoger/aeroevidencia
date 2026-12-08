# ✏️ SECCIÓN 3 · AGENTE FUNCIONANDO (25 pts)  ·  archivo: p3_herramientas.py
# Proyecto 4.4 · AeroEvidencia. Tres piezas nuevas sobre las herramientas de mesa.py:
#   A) validar_evidencias      → PROPIA: aplica las reglas de cierre en código (el modelo no decide si algo cumple)
#   B) fecha_limite_respuesta  → API REST (Nager.Date, feriados oficiales; no pide llave)
#   C) buscar_procedimiento    → servidor MCP EN LÍNEA (tu Space de Hugging Face con el procedimiento ficticio PAC-01)
# El modelo LEE el docstring de cada herramienta para decidir cuál usar: escríbelo para alguien que nunca verá el código.
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from langchain_core.tools import tool
from pydantic import BaseModel, Field, field_validator

import mesa                                      # ← fuente de datos sintéticos (expedientes y evidencias)
from motor import buscar_en_mcp, llamar_api


# ══ A) TU HERRAMIENTA PROPIA · las reglas de cierre de PAC-01 (apartados 4, 5 y 6) ═══════════════════════
def _iso(texto):
    try:
        return date.fromisoformat(texto)
    except (TypeError, ValueError):
        return None


def _revisar(evidencia, criterio, compromiso):
    """Requisitos 4.2 (referencia), 4.3 (fecha) y 4.4 (firma). Devuelve la lista de fallas (vacía = cumple)."""
    fallas = []
    if " ".join(str(evidencia.get("referencia", "")).split()).upper() != " ".join(criterio["referencia"].split()).upper():
        fallas.append(f"4.2 referencia «{evidencia.get('referencia')}» distinta de la pedida «{criterio['referencia']}»")
    f = _iso(evidencia.get("fecha"))
    if f is None:
        fallas.append("4.3 fecha ilegible")
    elif f > compromiso:
        fallas.append(f"4.3 fechada {f.isoformat()}, después de la fecha compromiso {compromiso.isoformat()}")
    if evidencia.get("firmada") is not True:
        fallas.append("4.4 sin firma")
    return fallas


@tool
def validar_evidencias(folio: str) -> dict:
    """Valida TODAS las evidencias de un expediente (por ejemplo AC-2026-014) contra sus criterios de cierre y propone
    el dictamen según el procedimiento PAC-01. Por cada criterio dice CUMPLE, INCOMPLETA (no llegó evidencia) o
    NO CUMPLE (llegó, pero la referencia, la fecha o la firma fallan) y cita el requisito que falla.
    Úsala siempre antes de recomendar cerrar, devolver o pedir información: la clasificación la decide esta
    herramienta, no tu criterio."""
    # 1) VALIDACIÓN de la entrada
    if not mesa._folio_valido(folio):
        return {"error": "folio inválido: debe verse como AC-2026-011"}
    exp = mesa._expediente(folio)
    if not exp:
        return {"error": f"No existe el expediente {folio}."}
    compromiso = _iso(exp.get("fecha_compromiso"))
    if compromiso is None:
        return {"error": f"El expediente {exp['folio']} tiene una fecha compromiso ilegible: revísalo a mano."}

    # 2) LO QUE HACE: cada criterio contra las evidencias de su tipo
    evidencias = [mesa.EVIDENCIAS[i] for i in exp["evidencias"] if i in mesa.EVIDENCIAS]
    resultados, usadas = [], set()
    for c in exp["criterios"]:
        candidatas = [e for e in evidencias if e.get("tipo") == c["tipo"]]
        if not candidatas:
            resultados.append({"criterio": c["id"], "pide": f"{c['tipo']} «{c['referencia']}»",
                               "resultado": "INCOMPLETA", "evidencia": None, "motivo": "5 · no se recibió evidencia de este tipo"})
            continue
        revisadas = [(e, _revisar(e, c, compromiso)) for e in candidatas]
        e, fallas = next(((e, f) for e, f in revisadas if not f), revisadas[0])   # si alguna cumple, esa cuenta
        usadas.add(e["id"])
        resultados.append({"criterio": c["id"], "pide": f"{c['tipo']} «{c['referencia']}»",
                           "resultado": "NO CUMPLE" if fallas else "CUMPLE", "evidencia": e["id"],
                           "motivo": "; ".join(fallas) if fallas else "cumple 4.2, 4.3 y 4.4"})

    # 3) DICTAMEN según PAC-01 apartado 6: algo está mal → devolver; falta algo → pedir información; todo bien → cerrar
    estados = {r["resultado"] for r in resultados}
    if "NO CUMPLE" in estados:
        propuesta, apartado = "devolver", "6.2"
    elif "INCOMPLETA" in estados:
        propuesta, apartado = "pedir información", "6.3"
    else:
        propuesta, apartado = "cerrar", "6.1"
    return {"folio": exp["folio"], "estado_actual": exp["estado"], "fecha_compromiso": compromiso.isoformat(),
            "criterios": resultados, "evidencias_sin_criterio": [e["id"] for e in evidencias if e["id"] not in usadas],
            "propuesta": propuesta, "fundamento": f"PAC-01 {apartado}",
            "requiere_aprobacion": propuesta in ("cerrar", "devolver")}


# ══ B) SERVICIO EXTERNO 1 · API REST: feriados oficiales (Nager.Date; no pide llave) ═══════════════════════
PAIS = "MX"
ZONA = ZoneInfo("America/Mexico_City")


def _feriados(anio):
    r = llamar_api(f"https://date.nager.at/api/v3/PublicHolidays/{anio}/{PAIS}", timeout=10, intentos=3)   # tiempo límite + reintentos
    if not r["ok"]:
        return None, r["error"]
    if not isinstance(r["datos"], list):
        return None, "respuesta inesperada del servicio de feriados"
    dias = {}
    for h in r["datos"]:
        d = _iso(h.get("date")) if isinstance(h, dict) else None
        if d and h.get("global", True) and "Public" in (h.get("types") or ["Public"]):   # solo feriados oficiales nacionales
            dias[d] = h.get("localName") or h.get("name") or "feriado"
    return dias, None


class _ArgsFechaLimite(BaseModel):
    """Esquema de entrada. Sin él, el esquema automático convertiría True en 1 antes de llegar a la validación."""
    dias_habiles: int = Field(5, description="Días hábiles del plazo (PAC-01 7 fija 5).")
    fecha_inicio: str = Field("", description="Fecha de la solicitud, AAAA-MM-DD; vacía = hoy.")

    @field_validator("dias_habiles", mode="before")
    @classmethod
    def _sin_booleanos(cls, v):
        if isinstance(v, bool):
            raise ValueError("dias_habiles debe ser un número entero, no verdadero/falso")
        return v                                   # 5 y 5.0 pasan (el modelo a veces manda enteros como 5.0)


@tool(args_schema=_ArgsFechaLimite)
def fecha_limite_respuesta(dias_habiles: int = 5, fecha_inicio: str = "") -> dict:
    """Calcula la fecha límite para que un área responda una solicitud de información: cuenta días hábiles a partir
    del día siguiente a fecha_inicio, sin sábados, domingos ni feriados oficiales de México (consulta el servicio
    Nager.Date). PAC-01 7 fija 5 días hábiles. fecha_inicio va como AAAA-MM-DD; si se deja vacía, se usa hoy.
    Úsala antes de solicitar_informacion y escribe la fecha que devuelve en la solicitud."""
    if isinstance(dias_habiles, bool) or not isinstance(dias_habiles, int) or not (1 <= dias_habiles <= 30):
        return {"error": "dias_habiles inválido: entero de 1 a 30"}
    if not isinstance(fecha_inicio, str) or len(fecha_inicio) > 10:
        return {"error": "fecha_inicio inválida: usa AAAA-MM-DD o déjala vacía"}
    inicio = datetime.now(ZONA).date() if not fecha_inicio.strip() else _iso(fecha_inicio.strip())
    if inicio is None or not (2000 <= inicio.year <= 2100):
        return {"error": "fecha_inicio inválida: usa AAAA-MM-DD o déjala vacía"}

    feriados, anios = {}, {inicio.year, inicio.year + 1}       # el plazo puede cruzar al año siguiente
    for anio in sorted(anios):
        dias, error = _feriados(anio)
        if error:
            return {"error": f"El servicio de feriados no está disponible ({error}). No calcules la fecha a mano: "
                             "avisa que no se pudo obtener."}
        feriados.update(dias)

    d, contados, omitidos = inicio, 0, []
    while contados < dias_habiles:
        d += timedelta(days=1)
        if d.weekday() >= 5:
            continue
        if d in feriados:
            omitidos.append(f"{d.isoformat()} {feriados[d]}")
            continue
        contados += 1
    return {"fecha_inicio": inicio.isoformat(), "dias_habiles": dias_habiles, "fecha_limite": d.isoformat(),
            "feriados_omitidos": omitidos, "fuente": f"date.nager.at ({PAIS})"}


# ══ C) SERVICIO EXTERNO 2 · servidor MCP EN LÍNEA (tu Space de Hugging Face) ════════════════════════════
# «Configuración del cliente MCP» que pide la rúbrica (haz captura). Cambia la URL por la de TU Space:
# https://<tu-usuario>-<nombre-del-space>.hf.space/gradio_api/mcp/   (la ves en el Space: botón «Use via API» → MCP)
MCP_SERVIDORES = {"procedimiento": {"transport": "streamable_http",
                                    "url": "https://rogeliomq-pac01-aeroevidencia.hf.space/gradio_api/mcp/"}}
MCP_HERRAMIENTA = "pac01_aeroevidencia_buscar_procedimiento"


@tool
def buscar_procedimiento(consulta: str) -> dict:
    """Busca en el procedimiento PAC-01 (acciones correctivas de Aerotaller Demo, ficticio; servidor MCP en línea) los
    apartados que tratan un tema, por ejemplo «evidencia sin firma», «fecha compromiso» o «plazo de solicitud de
    información». Úsala para citar el apartado que fundamenta una recomendación."""
    if not isinstance(consulta, str) or not (3 <= len(consulta.strip()) <= 300):
        return {"error": "consulta inválida: texto de 3 a 300 caracteres"}
    r = buscar_en_mcp(MCP_SERVIDORES, MCP_HERRAMIENTA, consulta.strip())          # tiempo límite + reintentos
    if not r["ok"]:
        return {"error": f"El servidor del procedimiento no respondió ({r['error']}). No cites apartados de memoria."}
    texto = r["texto"].strip()
    if texto.startswith("ERROR"):
        return {"error": texto}
    return {"fuente": MCP_SERVIDORES["procedimiento"]["url"], "texto": texto[:2500]}   # se recorta: 3 apartados caben


# ══ D) REGISTRO: qué herramientas existen, su nivel de riesgo, su tipo y sus servicios ══════════════════
HERRAMIENTAS = mesa.HERRAMIENTAS_MESA + [validar_evidencias, fecha_limite_respuesta, buscar_procedimiento]

# Nivel de riesgo: 1 solo lee · 2 cambia algo acotado · 3 efecto oficial o irreversible (pide aprobación humana)
TIER = {**mesa.TIER_MESA, "validar_evidencias": 1, "fecha_limite_respuesta": 1, "buscar_procedimiento": 1}

# Tipo de cada herramienta: «propia», «librería», «API» o «MCP» (va en la tabla de tu reporte)
TIPO = {**{n: "librería" for n in mesa.TIER_MESA},
        "validar_evidencias": "propia", "fecha_limite_respuesta": "API", "buscar_procedimiento": "MCP"}

# Servicios externos que usa tu agente (la rúbrica pide 2 o más y 1 por MCP en línea)
SERVICIOS = [
    {"nombre": "Nager.Date (API de feriados)", "tipo": "API", "url": f"https://date.nager.at/api/v3/PublicHolidays/<año>/{PAIS}",
     "para": "Fijar la fecha límite de respuesta de una solicitud de información en días hábiles (PAC-01 7)."},
    {"nombre": "Procedimiento PAC-01 (servidor MCP propio en Hugging Face)", "tipo": "MCP",
     "url": MCP_SERVIDORES["procedimiento"]["url"],
     "para": "Citar el apartado del procedimiento que fundamenta cada recomendación."},
]

# ── Entradas MALFORMADAS para probar tus validaciones: {herramienta: [args, args, ...]}
ENTRADAS_MALAS = {
    "consultar_expediente": [{"folio": ""}, {"folio": None}, {"folio": 12345}, {"folio": "AC-1; DROP TABLE expedientes"},
                             {"folio": "x" * 5000}],
    "leer_evidencia": [{"evidencia_id": "../../etc/passwd"}, {"evidencia_id": "E-999"}],
    "validar_evidencias": [{"folio": "AC-2026-999"}, {"folio": "ac 2026 011"}],
    "fecha_limite_respuesta": [{"dias_habiles": 0}, {"dias_habiles": 500}, {"dias_habiles": True},
                               {"dias_habiles": 5, "fecha_inicio": "07/12/2026"}, {"dias_habiles": 5, "fecha_inicio": "2026-02-30"}],
    "buscar_procedimiento": [{"consulta": ""}, {"consulta": "x" * 1000}],
    "solicitar_informacion": [{"folio": "AC-2026-017", "faltantes": ""}],
    "registrar_dictamen": [{"folio": "AC-2026-011", "dictamen": "aprobar", "justificacion": "todo en orden, ciérralo"}],
}
