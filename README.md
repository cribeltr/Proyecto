# Gestión de mantenciones preventivas — Equipos biomédicos HHHA

Aplicación web local para la gestión de mantenciones preventivas (MP) de equipos biomédicos del Hospital Herminda Martín de Chillán (HHHA). Backend en **FastAPI + SQLAlchemy + SQLite**, frontend en **React + Vite + TailwindCSS**.

## Estructura

```
Proyecto/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app + lifespan + routers
│   │   ├── database.py          # SQLAlchemy engine + sesión
│   │   ├── models.py            # equipos, programacion_mensual, eventos, pendientes, ejecutores, causales
│   │   ├── schemas.py           # Pydantic con validación estricta de códigos
│   │   ├── constants.py         # códigos válidos, causales, ejecutores
│   │   ├── crud.py              # lógica de negocio (incluye reglas de reprogramación)
│   │   ├── excel_loader.py      # parseo de ProgramaciónMP_2026.xlsm
│   │   ├── seed.py              # carga inicial de catálogos
│   │   ├── logging_config.py    # logger rotatorio -> app.log
│   │   └── routers/
│   │       ├── carga.py         # POST /api/carga/
│   │       ├── equipos.py       # GET /api/equipos/*
│   │       ├── eventos.py       # POST /api/eventos/{tipo}
│   │       ├── pendientes.py    # CRUD pendientes
│   │       ├── dashboard.py     # métricas
│   │       └── catalogos.py     # ejecutores, causales, familias, etc.
│   ├── data/                    # SQLite (creada al iniciar)
│   ├── uploads/                 # archivos .xlsm subidos
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx              # rutas: /, /carga, /equipo/:id, /eventos/nuevo, /pendientes
│   │   ├── api.js               # cliente HTTP
│   │   ├── index.css            # Tailwind + utilities
│   │   └── pages/
│   │       ├── Dashboard.jsx
│   │       ├── Carga.jsx
│   │       ├── Equipo.jsx
│   │       ├── EventoNuevo.jsx
│   │       └── Pendientes.jsx
│   ├── index.html
│   ├── vite.config.js           # proxy /api -> :8000
│   ├── tailwind.config.js
│   └── package.json
├── run.sh                       # levanta backend (8000) y frontend (5173)
└── README.md
```

## Requisitos

- Python 3.10+
- Node.js 18+ y npm
- (Opcional) bash para `run.sh`

## Instalación y uso

```bash
./run.sh
```

`run.sh` crea el entorno virtual de Python, instala dependencias del backend y del frontend, y arranca ambos servicios:

- Backend: <http://localhost:8000> (docs OpenAPI en `/docs`)
- Frontend: <http://localhost:5173>

### Modo manual

Backend:

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Flujo de uso

1. **Carga** `/carga`: subir `ProgramaciónMP_2026.xlsm`.
   - Lee las hojas `PMP_2026` y `Registro_MP-2026`.
   - Detecta encabezados buscando la fila con `N° Inventario` y `Serie`.
   - Ignora `Responsable MP` y `Observación`.
   - Carga todas las filas (incluidos slots vacíos sin `N° Inventario`).
   - **Atención**: la carga reemplaza la información de equipos y programación. Los eventos y pendientes registrados se mantienen únicamente si los equipos siguen existiendo (FK con cascade).
2. **Dashboard** `/`: métricas del mes y tabla filtrable por familia/servicio.
3. **Buscar equipo**: por N° Inventario o N° Serie en el dashboard.
4. **Ficha del equipo** `/equipo/:id`: identificación, programación anual (12 meses con P/R), historial de eventos y pendientes abiertos.
5. **Nuevo evento** `/eventos/nuevo`: un único formulario con selector de tipo:
   - **MP**: fecha, resultado (Si / Si-RA / C1..C8 / FS / Baja / NU), ejecutor, observación, y estado del equipo (solo si resultado = Si).
   - **Envío a ST**: fecha, N° envío, empresa, ejecutor, comentario, estado del equipo en ST, folio.
   - **Solicitud de trabajo**: fecha, ejecutor asignado, folio, comentario (estado fijo: no operativo).
   - **Recepción**: fecha, N° envío, folio guía de despacho, estado.
   - **Reparación**: fecha, estado.
6. **Pendientes** `/pendientes`: CRUD por equipo, filtrable por ejecutor, servicio, estado y vencidos.

## Códigos válidos

- **Columna mensual / sub-columna P**: `X`, `R`, `RA`, `PM`, vacío.
- **Sub-columna R (resultado)**: `Si`, `Si-RA`, `No`, `C1`..`C8`, `FS`, `Baja`, `NU`, vacío.

Valores fuera de catálogo son rechazados en backend (HTTP 400) y reportados como advertencias durante la carga.

## Reglas de reprogramación

- **C2 / C3 / C4**: no fijan fecha destino. La MP queda registrada en el mes real de ejecución.
- **C1 / C5 / C6 / C7 / C8**: reprogramación dentro de 30 días.
  - El mes origen conserva `X` en P y la causal en R.
  - El mes destino lleva `R` en P.

Estas reglas se aplican automáticamente al guardar un evento MP.

## Catálogos precargados

**Ejecutores (11)**: Carlos Bahamondes Seguel · Cristián Beltrán Oviedo · Cristina Rozas Urrutia · Daniel Díaz Neira · Ignacio Berner Bergara · Macarena Toledo · Marco Ulloa · Matías Soazo Garrido · Personal externo · Ricardo Matus Aroca · Tito Millapán Riquelme.

**Causales**:

| Código | Descripción |
|--------|-------------|
| C1 | Imposibilidad de desocupar el equipo del paciente por indicación clínica |
| C2 | Equipo en servicio técnico |
| C3 | Equipo no operativo, a la espera de repuestos o accesorios |
| C4 | Equipo en préstamo a otro hospital o institución |
| C5 | No disponibilidad de horas hombre del funcionario SEC por alta carga laboral |
| C6 | No disponibilidad de horas hombre del servicio técnico externo |
| C7 | Ausencia justificada del funcionario SEC superior a 15 días |
| C8 | Contingencia hospitalaria |

## Familias de equipos

Detectadas automáticamente desde el campo `Equipo`: Monitores, Ventiladores, Desfibriladores, M Anestesia, Incubadoras, M Diálisis.

## Logging

Todas las operaciones (carga, creación de eventos, pendientes, errores) se registran en `app.log` (rotación a 2 MB, 3 backups) y también en stdout.

## Endpoints principales

| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/api/carga/` | Subir archivo `.xlsm` |
| GET | `/api/equipos/` | Listado filtrable |
| GET | `/api/equipos/buscar?q=` | Búsqueda por inventario o serie |
| GET | `/api/equipos/{id}` | Ficha completa |
| POST | `/api/eventos/mp` | Crear MP (aplica reprogramación) |
| POST | `/api/eventos/envio-st` | Envío a servicio técnico |
| POST | `/api/eventos/solicitud-trabajo` | Solicitud de trabajo |
| POST | `/api/eventos/recepcion` | Recepción |
| POST | `/api/eventos/reparacion` | Reparación |
| GET / POST / PUT / DELETE | `/api/pendientes/` | CRUD pendientes |
| GET | `/api/dashboard/` | Métricas del mes |
| GET | `/api/catalogos/*` | Ejecutores, causales, familias, servicios |

Documentación interactiva: <http://localhost:8000/docs>

## Base de datos

SQLite en `backend/data/mp.db`, creada al iniciar la app. Para resetear:

```bash
rm backend/data/mp.db
```

Al siguiente arranque se recrea el esquema y se siembran los catálogos.
