CASO 3 [normal]: 'Procesa el expediente AC-2026-017'
Esperado: Calcula la fecha límite (Nager.Date), pide la información y el aviso al área lleva esa fecha (PAC-01 §7)
ANTES   → ✘ (estable 0/2) · **Propuesta:** Pedir información al área responsable (*Operaciones en plataforma*), fundamentado en el apartado **PAC-01
DESPUÉS → ✔ (estable 2/2) · **Propuesta:** Solicitar información al área responsable («Operaciones en plataforma»), ya que el criterio C2 está incom
Ajuste: El aviso salía sin la fecha límite aunque el PROMPT la pedía (0/2). Se corrigió en código, no en el prompt: solicitar_informacion (mesa.py) ahora exige fecha_limite (AAAA-MM-DD, desde hoy y a no más de 60 días) y la escribe en el asunto y el cuerpo del aviso. Sin fecha válida, la herramienta devuelve un error y no avisa.
