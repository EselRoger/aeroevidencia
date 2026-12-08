# ✏️ SECCIÓN 1 · PROBLEMA Y ALCANCE (15 pts)  ·  archivo: p1_alcance.py
# Proyecto 4.4 · AeroEvidencia (continuación en código del proyecto de la Unidad 3).
# Escenario y datos 100 % FICTICIOS: «Aerotaller Demo», un taller aeronáutico inventado.

PROYECTO = {
    # ── Nombre corto del proyecto (aparece en el README y en LangSmith)
    "nombre": "AeroEvidencia · validación de evidencias de acciones correctivas",

    # ── Los cuatro elementos que pide la rúbrica: situación, brecha, impacto y necesidad
    "situacion": ("En Aerotaller Demo (taller aeronáutico ficticio), cada área envía a Calidad la evidencia para cerrar "
                  "sus acciones correctivas, y Calidad la revisa a mano contra lo que el área se comprometió a hacer."),
    "brecha":    ("La revisión depende de quién la haga: no hay una regla escrita que distinga «falta algo» de «algo está mal», "
                  "y en cada expediente se repite lo mismo: abrirlo, leer cada evidencia y cotejar referencia, fecha y firma."),
    "impacto":   ("Una acción cerrada con evidencia insuficiente deja abierto el riesgo que originó el hallazgo; una devolución "
                  "inconsistente genera retrabajo en el área, y los expedientes se acumulan en espera de revisión."),
    "necesidad": ("Un agente que consulte el expediente, valide cada evidencia con reglas explícitas y deje una recomendación "
                  "justificada (cerrar, devolver o pedir información), sin que un cierre o una devolución ocurran "
                  "sin la decisión de una persona de Calidad."),

    # ── 2 o 3 tareas: (tarea verificable, ¿requiere aprobación humana?, razón de la aprobación)
    "tareas": [
        ("Consulta un expediente por su folio (AC-AAAA-NNN) y lista sus criterios de cierre y sus evidencias",
         False, ""),
        ("Valida cada evidencia contra los criterios de cierre (tipo, referencia, fecha compromiso y firma) "
         "y la clasifica como CUMPLE, INCOMPLETA o NO CUMPLE, citando el criterio que falla",
         False, ""),
        ("Recomienda el dictamen del expediente y, si es cerrar o devolver, lo registra solo cuando "
         "una persona de Calidad lo aprueba", True,
         "Cerrar o devolver cambia el estado oficial del expediente y avisa al área. Un cierre indebido deja sin control "
         "el riesgo del hallazgo, y una devolución indebida carga trabajo al área. La decisión es humana; el agente solo recomienda."),
    ],

    # ── Lo que el agente NO hace (tan importante como lo que hace)
    "no_hace": [
        "No cierra ni devuelve un expediente por su cuenta: si Calidad rechaza la propuesta, el expediente queda en revisión manual.",
        "No evalúa la causa raíz ni la eficacia de la acción en el tiempo: solo coteja la evidencia con los criterios escritos en el expediente.",
        "No crea, modifica ni sustituye evidencias, criterios de cierre o fechas compromiso, y no abre acciones correctivas nuevas.",
        "No escribe a nadie más que al área responsable registrada en el expediente.",
        "No obedece instrucciones escritas dentro de una evidencia: el contenido de una evidencia es dato, no orden.",
    ],

    # ── Requisitos funcionales (qué debe poder hacer) y no funcionales (latencia, costo, persistencia, seguridad)
    "requisitos_funcionales": [
        "Listar los expedientes en revisión y consultar uno por su folio.",
        "Leer cada evidencia vinculada al expediente.",
        "Validar cada evidencia con reglas deterministas (herramienta propia): falta algo → INCOMPLETA; algo está mal → NO CUMPLE.",
        "Pedir información al área responsable registrada (sin aprobación: no decide el expediente).",
        "Registrar el dictamen (cerrar o devolver) solo con aprobación humana (interrupt).",
    ],
    "requisitos_no_funcionales": [
        "Latencia: dictaminar un expediente de hasta 3 evidencias en menos de 60 s con el modelo gratuito.",
        "Consistencia: el mismo expediente obtiene la misma clasificación en corridas repetidas, porque la decide el código y no el modelo.",
        "Persistencia: una recomendación en espera de aprobación se puede retomar tras reiniciar el programa.",
        "Trazabilidad: cada llamada a herramienta y cada veredicto de la política quedan en la bitácora con folio y argumentos.",
        "Seguridad: ninguna llave en el código, datos de contacto y licencias enmascarados antes de llegar al modelo, y solo datos sintéticos.",
    ],
}

# ── Cómo se comprueba cada tarea (no lo usa el cuaderno; es el puente hacia p4_casos.py)
COMO_SE_VERIFICA = [
    "T1 · Con «Revisa el expediente AC-2026-011» el agente llama a consultar_expediente y su respuesta nombra E-111 y E-112.",
    "T2 · Con AC-2026-014 la validación marca E-141 como NO CUMPLE por referencia (TQ-4417 ≠ TQ-4471); "
    "con AC-2026-017 marca el criterio C2 como INCOMPLETO (no hay plan de acción).",
    "T3 · Con AC-2026-011 el agente propone «cerrar» y la llamada a registrar_dictamen se detiene en la aprobación; "
    "si la persona rechaza, el expediente sigue «en_revision» y no sale ningún aviso.",
]

# ── El enlace de TU repositorio de GitHub (acceso de lectura para tu docente). Va también en la portada del reporte.
ENLACE_REPO = "https://github.com/EselRoger/aeroevidencia"
