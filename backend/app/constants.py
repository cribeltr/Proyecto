"""Catálogos y códigos válidos del dominio."""

EJECUTORES = [
    "Carlos Bahamondes Seguel",
    "Cristián Beltrán Oviedo",
    "Cristina Rozas Urrutia",
    "Daniel Díaz Neira",
    "Ignacio Berner Bergara",
    "Macarena Toledo",
    "Marco Ulloa",
    "Matías Soazo Garrido",
    "Personal externo",
    "Ricardo Matus Aroca",
    "Tito Millapán Riquelme",
]

CAUSALES = {
    "C1": "Imposibilidad de desocupar el equipo del paciente por indicación clínica",
    "C2": "Equipo en servicio técnico",
    "C3": "Equipo no operativo, a la espera de repuestos o accesorios",
    "C4": "Equipo en préstamo a otro hospital o institución",
    "C5": "No disponibilidad de horas hombre del funcionario SEC por alta carga laboral",
    "C6": "No disponibilidad de horas hombre del servicio técnico externo",
    "C7": "Ausencia justificada del funcionario SEC superior a 15 días",
    "C8": "Contingencia hospitalaria",
}

# Causales que reprograman dentro de 30 días y dejan marca R en mes destino
CAUSALES_REPROGRAMA_30D = {"C1", "C5", "C6", "C7", "C8"}
# Causales que no fijan fecha destino (se registrará en el mes real)
CAUSALES_SIN_FECHA = {"C2", "C3", "C4"}

# Códigos válidos para la columna mensual / sub-columna P
CODIGOS_P_VALIDOS = {"X", "R", "RA", "PM", ""}

# Códigos válidos para sub-columna R (resultado)
CODIGOS_R_BASE = {"Si", "Si-RA", "No", "FS", "Baja", "NU", ""}
CODIGOS_R_VALIDOS = CODIGOS_R_BASE | set(CAUSALES.keys())

# Resultados aceptados en el formulario MP (incluye causales)
RESULTADOS_MP_VALIDOS = {"Si", "Si-RA", "FS", "Baja", "NU"} | set(CAUSALES.keys())

MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
MESES_LARGO = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
]

# Familias de equipos para filtrado en dashboard
FAMILIAS = [
    "Monitores",
    "Ventiladores",
    "Desfibriladores",
    "M Anestesia",
    "Incubadoras",
    "M Diálisis",
]

TIPOS_EVENTO = {"MP", "EnvioST", "SolicitudTrabajo", "Recepcion", "Reparacion"}

ESTADOS_EQUIPO = {"operativo", "no operativo"}

ESTADOS_PENDIENTE = {"abierto", "cerrado"}
